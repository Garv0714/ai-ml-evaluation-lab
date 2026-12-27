"""Score a fixed reference against synthetic job tags. Python 3.10+, standard library."""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
LABELS = ROOT / "data/evaluated"
OUT = ROOT / "outputs"
PREF = "Missed preferences"
CORE = "Missed core skills"
EXTRA = "Invalid or unsupported tags"
LEVELS = {"required", "responsibility", "preferred"}
BROADER = {"api": "REST APIs", "social media": "Social Media Marketing"}
COUNTS = ("true_positives", "false_positives", "false_negatives")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(reader.fieldnames == fields.split(), f"{path.name}: unexpected headers")
        rows = list(reader)
    for i, row in enumerate(rows, 2):
        require(None not in row and None not in row.values(), f"{path.name}: malformed row {i}")
    return rows


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def key(tag):
    return " ".join(tag.split()).casefold()


def split(value):
    if not value.strip():
        return []
    tags = [tag.strip() for tag in value.split(";")]
    require(all(tags), f"Empty tag inside {value!r}")
    return tags


def join(tags):
    return "; ".join(sorted(tags, key=key))


def normalize(raw, vocab, aliases, description):
    """Retain invalid predictions. Keep original spellings behind each unique skill."""
    lookup = {key(v): v for v in vocab}
    groups = defaultdict(list)
    for token in split(raw):
        k = key(token)
        mapped = aliases.get(k)
        if k in {"node", "js", "ml"} and mapped and key(mapped) not in key(description):
            mapped = None
        label = lookup.get(k) or mapped or lookup.setdefault(k, " ".join(token.split()))
        groups[label].append(token)
    return dict(groups)


def score(pred, gold):
    pred, gold = set(pred), set(gold)
    tp, fp, fn = pred & gold, pred - gold, gold - pred
    require(not (tp & fp or tp & fn or fp & fn), "Overlapping decisions")
    require(tp | fp == pred and tp | fn == gold, "Partition error")
    return tp, fp, fn


def totals(tp, fp, fn, predicted, expected):
    require(tp + fp == predicted and tp + fn == expected, "Tag counts do not reconcile")
    counts = dict(zip(COUNTS, (tp, fp, fn)))
    counts.update(predicted_tags=predicted, expected_tags=expected)
    fractions = dict(precision=(tp, predicted), recall=(tp, expected),
                     missed_skill_rate=(fn, expected), incorrect_tag_rate=(fp, predicted),
                     f1=(2 * tp, predicted + expected))
    rates = {name: n / d if d else None for name, (n, d) in fractions.items()}
    for a, b in [("precision", "incorrect_tag_rate"), ("recall", "missed_skill_rate")]:
        if rates[a] is not None:
            require(math.isclose(rates[a] + rates[b], 1), f"{a}: complement error")
    return counts, fractions, rates


def load_inputs():
    jobs = read(RAW / "job-descriptions-tagged.csv", "jd_id title company description model_tags")
    ids = [r["jd_id"] for r in jobs]
    require(len(ids) == len(set(ids)) == 50 and all(i.strip() for i in ids),
            "Expected 50 unique, nonempty source IDs")
    by_id = {j["jd_id"]: j for j in jobs}
    require(all(j["description"].strip() for j in jobs), "Empty job description")
    names = [r["skill"] for r in read(RAW / "skill-list.csv", "skill")]
    require(len(names) == len(set(map(key, names))) and all(map(key, names)), "Invalid vocabulary")
    vocab = set(names)
    rules = read(ROOT / "docs/synonym_mapping.csv", "raw_tag canonical_skill policy reason")
    aliases, rejected = {}, {}
    for r in rules:
        k, target = key(r["raw_tag"]), r["canonical_skill"]
        require(k and k not in aliases and k not in rejected and k not in set(map(key, names)),
                f"Conflicting alias {k}")
        if r["policy"] == "accept":
            require(target in vocab, f"Bad alias target {target}")
            aliases[k] = target
        else:
            require(r["policy"] == "reject" and not target, f"Bad mapping {k}")
            rejected[k] = r["reason"]
    reference = defaultdict(dict)
    for r in read(LABELS / "reference.csv",
                  "jd_id skill requirement_level supporting_evidence decision_reason review_required"):
        i, s, quote = r["jd_id"], r["skill"], r["supporting_evidence"]
        require(i in by_id and s in vocab and s not in reference[i], f"Invalid reference {i} {s}")
        require(quote.strip() and quote in by_id[i]["description"], f"Unsupported excerpt {i} {s}")
        require(r["requirement_level"] in LEVELS and r["decision_reason"].strip()
                and r["review_required"] in {"yes", "no"}, f"Incomplete annotation {i} {s}")
        reference[i][s] = r
    require(set(reference) == set(ids), "Reference must cover each of these 50 postings")
    return jobs, vocab, aliases, rejected, reference


def extra_decision(skill, job, ref, vocab, rejected):
    """An FP quote provides context for review, never positive evidence for the prediction."""
    description = job["description"]
    k = key(skill)
    if skill in vocab:
        reason = f"The posting gives no requirement or duty supporting {skill}."
    else:
        reason = "Outside the vocabulary. " + rejected.get(k, "No equivalent registered.")
    quote = next(iter(ref.values()))["supporting_evidence"]
    if k == "communication" and "Good communication matters in this team." in description:
        quote = "Good communication matters in this team."
    for generic, specific in BROADER.items():
        if k == generic and specific in ref:
            quote = ref[specific]["supporting_evidence"]
    return quote, reason, "yes" if k in BROADER else "no"


def classify(job, ref, vocab, aliases, rejected):
    i = job["jd_id"]
    raw = normalize(job["model_tags"], vocab, aliases, job["description"])
    tp, fp, fn = score(raw, ref)
    counts, _, _ = totals(len(tp), len(fp), len(fn), len(raw), len(ref))
    details, notes = [], []
    for s in sorted(set(raw) | set(ref), key=key):
        category = ""
        if s in ref:
            r = ref[s]
            level, quote = r["requirement_level"], r["supporting_evidence"]
            reason, review = r["decision_reason"], r["review_required"]
            status = "TP" if s in tp else "FN"
            if s in fn:
                category = PREF if level == "preferred" else CORE
                if any(BROADER.get(key(t)) == s for t in raw):
                    review = "yes"
                    reason += " The broader prediction lacks this specificity."
        else:
            level, status, category = "none", "FP", EXTRA
            quote, reason, review = extra_decision(s, job, ref, vocab, rejected)
        require(quote in job["description"], f"{i} {s}: evidence mismatch")
        if review == "yes":
            notes.append(f"{s} — {reason}")
        if s in raw and raw[s][0] != s:
            notes.append(f"Mapped {raw[s][0]} to {s}.")
        details.append(dict(jd_id=i, skill=s, predicted_by_model=int(s in raw),
                            expected_in_gold_standard=int(s in ref), classification=status,
                            requirement_level=level, supporting_evidence=quote, decision_reason=reason,
                            review_required=review, raw_prediction="; ".join(raw.get(s, [])),
                            in_vocabulary=int(s in vocab), error_category=category))
    categories = {d["error_category"] for d in details} - {""}
    levels = {l: join(s for s in ref if ref[s]["requirement_level"] == l) for l in LEVELS}
    label = dict(jd_id=i, job_title=job["title"], model_tags=job["model_tags"],
                 normalized_tags=join(raw), expected_tags=join(ref), correct_tags=join(tp),
                 wrong_tags=join(fp), missing_tags=join(fn), predicted_count=len(raw),
                 expected_count=len(ref), **{k: counts[k] for k in COUNTS},
                 required_skills=levels["required"], responsibility_skills=levels["responsibility"],
                 preferred_skills=levels["preferred"], error_categories=join(categories),
                 review_required="yes" if any(r["review_required"] == "yes" for r in details) else "no",
                 annotation_notes=" ".join(notes) or "Explicit skills and preference. See audit for excerpts.")
    return label, details


def aggregate(pairs):
    sums = Counter()
    for pred, gold in pairs:
        tp, fp, fn = score(pred, gold)
        counts, _, _ = totals(len(tp), len(fp), len(fn), len(pred), len(gold))
        sums.update(counts)
        sums.update(jobs=1, exact_matches=int(not fp and not fn), jobs_with_errors=int(bool(fp or fn)),
                    jobs_with_wrong_tags=int(bool(fp)), jobs_with_missing_skills=int(bool(fn)),
                    jobs_with_both=int(bool(fp and fn)))
    require(sums["jobs"] == sums["exact_matches"] + sums["jobs_with_errors"], "JD counts disagree")
    _, fractions, rates = totals(*(sums[k] for k in COUNTS), sums["predicted_tags"], sums["expected_tags"])
    fractions["exact_match_rate"] = sums["exact_matches"], sums["jobs"]
    rates["exact_match_rate"] = sums["exact_matches"] / sums["jobs"] if sums["jobs"] else None
    return dict(counts=dict(sums), fractions=fractions, rates=rates)


def cross_check(labels, audit, jobs, vocab, aliases, reference, result):
    """Recount membership pairs without using the scoring or aggregation functions."""
    ids = [j["jd_id"] for j in jobs]
    require([r["jd_id"] for r in labels] == ids, "Summary ID order or coverage changed")
    pairs = {(d["jd_id"], d["skill"]): d for d in audit}
    require(len(pairs) == len(audit), "Duplicate audit decision")
    actual = Counter()
    for j, r in zip(jobs, labels):
        i = j["jd_id"]
        predicted = normalize(j["model_tags"], vocab, aliases, j["description"])
        gold = reference[i]
        require(set(split(r["expected_tags"])) == set(gold) <= vocab, f"Gold mismatch {i}")
        require(set(split(r["normalized_tags"])) == set(predicted), f"Prediction mismatch {i}")
        require(int(r["predicted_count"]) == len(predicted) and
                int(r["expected_count"]) == len(gold), f"Counts disagree for {i}")
        groups = {"TP": set(), "FP": set(), "FN": set()}
        for s in dict.fromkeys([*predicted, *gold]):
            d = pairs.pop((i, s))
            flags = (int(s in predicted), int(s in gold))
            status = {(1, 1): "TP", (1, 0): "FP", (0, 1): "FN"}[flags]
            require(flags == (int(d["predicted_by_model"]), int(d["expected_in_gold_standard"]))
                    and d["classification"] == status, f"Bad audit {i} {s}")
            require(d["supporting_evidence"] in j["description"], f"Missing evidence {i} {s}")
            groups[status].add(s)
        for code, field, num in zip(groups, ("correct_tags", "wrong_tags", "missing_tags"), COUNTS):
            require(set(split(r[field])) == groups[code] and int(r[num]) == len(groups[code]),
                    f"Label count mismatch {i} {code}")
            actual[num] += len(groups[code])
    require(not pairs and all(result["counts"][k] == actual[k] for k in COUNTS),
            "Independent audit count failed")


def percent(n, d):
    return f"{n / d:.2%}" if d else "n/a"


def metric_rows(views):
    for view, result in views.items():
        for name, count in result["counts"].items():
            yield dict(view=view, metric=name, numerator="", denominator="", value=count)
        for name, (n, d) in result["fractions"].items():
            yield dict(view=view, metric=name, numerator=n, denominator=d, value=percent(n, d))


def main(check=False):
    jobs, vocab, aliases, rejected, ref = load_inputs()
    summaries, items = [], []
    for job in jobs:
        r, detail = classify(job, ref[job["jd_id"]], vocab, aliases, rejected)
        summaries.append(r)
        items.extend(detail)
    tables = [(LABELS / "evaluation_labels.csv", summaries), (LABELS / "skill_level_audit.csv", items)]
    for path, rows in tables:
        if not check:
            write(path, rows)
        stored = read(path, " ".join(rows[0]))
        require(stored == [{k: str(v) for k, v in row.items()} for row in rows],
                f"{path.name} disagrees with source and reference")
    labels = read(tables[0][0], " ".join(summaries[0]))
    audit = read(tables[1][0], " ".join(items[0]))
    inputs = [(set(split(r["normalized_tags"])), set(split(r["expected_tags"])),
               set(split(r["preferred_skills"]))) for r in labels]
    primary = aggregate((p, g) for p, g, _ in inputs)
    cross_check(labels, audit, jobs, vocab, aliases, ref, primary)
    views = {"primary": primary, "core_only": aggregate((p, g - pref) for p, g, pref in inputs),
             "literal_only": aggregate((set(split(r["model_tags"])), set(split(r["expected_tags"])))
                                       for r in labels)}
    errors = [d for d in audit if d["classification"] != "TP"]
    patterns = Counter(d["error_category"] for d in errors)
    require(set(patterns) == {PREF, CORE, EXTRA} and sum(patterns.values()) ==
            primary["counts"]["false_positives"] + primary["counts"]["false_negatives"],
            "Unassigned errors")
    failures = []
    for d in errors:
        action = ("Remove " if d["classification"] == "FP" else "Include ") + d["skill"]
        failures.append(dict(pattern=d["error_category"], jd_id=d["jd_id"], skill=d["skill"],
                             classification=d["classification"], level=d["requirement_level"],
                             excerpt=d["supporting_evidence"], action=action, reason=d["decision_reason"]))
    tokens = [s for j in jobs for s in split(j["model_tags"])]
    preferred = [d for d in audit if d["requirement_level"] == "preferred"]
    data_audit = dict(vocabulary_size=len(vocab), raw_tokens=len(tokens),
                      normalized_duplicates=len(tokens) - primary["counts"]["predicted_tags"],
                      noncanonical_tokens=dict(Counter(t for t in tokens if t not in vocab)),
                      invalid_after_mapping=sum(d["in_vocabulary"] == "0" for d in audit),
                      review_ids=[r["jd_id"] for r in labels if r["review_required"] == "yes"])
    metrics = dict(**views, patterns=dict(patterns), input_audit=data_audit,
                   preferred_hits=sum(d["classification"] == "TP" for d in preferred),
                   preferred_total=len(preferred))
    OUT.mkdir(exist_ok=True)
    for dest, rows in [("metrics_summary.csv", list(metric_rows(views))), ("failure_analysis.csv", failures)]:
        path = OUT / dest
        if check:
            require(read(path, " ".join(rows[0])) ==
                    [{k: str(v) for k, v in row.items()} for row in rows], f"Stale {dest}")
        else:
            write(path, rows)
    path = OUT / "metrics.json"
    payload = json.dumps(metrics, indent=2, sort_keys=True) + "\n"
    if check:
        require(path.read_text(encoding="utf-8") == payload, "Stale metrics.json")
    else:
        path.write_text(payload, encoding="utf-8")
    for k, v in primary["counts"].items():
        print(f"{k:28} {v}")
    for k, (n, d) in primary["fractions"].items():
        print(f"{k:28} {percent(n, d):>7} ({n}/{d})")
    print("Patterns", dict(patterns))
    print("Input audit", data_audit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify saved tables and metrics without writing")
    try:
        main(parser.parse_args().check)
    except (OSError, ValueError, csv.Error, KeyError) as exc:
        sys.exit(f"Evaluation failed: {exc}")
