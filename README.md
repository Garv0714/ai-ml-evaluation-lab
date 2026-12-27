# AI skill tagging evaluation

[One-page PDF report](report/evaluation_report.pdf) · [Excel workbook](outputs/skill_tagging_evaluation.xlsx) · [Evaluation labels](data/evaluated/evaluation_labels.csv) · [Python evaluator](src/evaluate.py)

A student searching by a useful skill can miss a suitable internship when its tag is absent. An unsupported tag can send the same student to an unrelated job. This evaluation checks both risks across the complete set of 50 synthetic postings and 54 approved skills.

## Results

The model returned **200** distinct predictions across the postings. The reference contains **228** skills. There were **170 correct tags, 30 wrong tags and 58 missing skills**.

| Measure | Fraction | Result |
|---|---:|---:|
| Precision | 170/200 | 85.00% |
| Recall | 170/228 | 74.56% |
| Missed-skill rate | 58/228 | 25.44% |
| Incorrect-tag rate | 30/200 | 15.00% |
| F1 | 340/428 | 79.44% |
| Exact posting match | 4/50 | 8.00% |

The first five measures pool decisions across postings. F1 uses twice the correct count divided by the sum of predictions and expected skills. Exact match requires the entire set to agree. Of 50 postings, 46 had an error, 39 had omissions, 26 had extra tags and 19 had both.

## Evaluation methodology

An AI assistant reviewed every description with the approved vocabulary and saved [the reference](data/evaluated/reference.csv) before inspecting individual prediction lists. Named requirements, daily tools and duties that directly establish a skill count as core. Explicit preferences count for discovery and retain their own level. Company context, unsupported associations and skills explicitly ruled out are excluded.

The scorer counts each skill once per posting and treats equivalent names such as Postgres and PostgreSQL as the same skill. A prediction in the reference is a true positive (TP). An extra or invalid prediction is a false positive (FP). An expected skill the model missed is a false negative (FN). For example, a generic API tag does not earn credit for REST APIs. The [rules](docs/annotation_guidelines.md) and [mapping](docs/synonym_mapping.csv) explain the boundaries. The [methodology](docs/methodology.md) includes the data audit, formulas, alternative scoring policies and examples.

## Three failure patterns

| Pattern | Errors | Examples and effect |
|---|---:|---|
| Missed preferences | 30 FN | JD001 omitted Data Cleaning and JD017 omitted GST. Both employers value these skills, so the omissions weaken discovery. |
| Missed core skills | 28 FN | JD002 skipped React and JD043 skipped REST APIs and PostgreSQL. Students lose important signals about daily work. |
| Invalid or unsupported tags | 30 FP | JD007 added Kubernetes without evidence. JD031 added Communication outside the approved list. Both can create irrelevant matches. |

Each of the 88 errors belongs to exactly one group. A posting can have multiple errors. The [error log](outputs/failure_analysis.csv) gives every affected skill and excerpt.

## Recommended improvement

Add a dedicated field for preferred skills to the extraction prompt, with an exact supporting phrase for each approved skill. Keep these matches separate from mandatory filters. The model captured only 20/50 preferred skills (40.00%) compared with 150/178 core skills (84.27%).

Compare the original and changed prompts on 120 fresh synthetic jobs, including 100 preferences and 20 controls. Aim for at least 10 additional preferences recovered per 100, higher recall and F1, and no drop in precision or core recall. The [test plan](docs/methodology.md#proposed-validation-no-experiment-run) covers false positives and regressions. These targets have not been tested.

## Reproduce the evaluation

Use Python 3.10 or later from the project root. The evaluator and tests use only the standard library. No dependency installation or API key is needed.

```sh
python3 src/fetch_data.py
python3 src/evaluate.py --check
python3 -m unittest discover -s tests -v
python3 src/evaluate.py
```

The [job CSV](https://www.insiderone.in/work-samples/ai-ml/job-descriptions-tagged.csv) and [vocabulary CSV](https://www.insiderone.in/work-samples/ai-ml/skill-list.csv) matched the supplied files byte for byte. Redistribution permission was unclear, so the package omits the raw copies. The first command uses `curl` to restore the two files to `data/raw/` and verifies both hashes. For offline use or if `curl` is unavailable, copy the two original files there under their original names first. The fetcher checks existing files without overwriting them.

The check command reads the saved labels, audit, metrics and error log and fails on discrepancies. The final command regenerates these outputs from the fixed reference and raw predictions. Review the reference and alias register before changing them. The PDF, Markdown and workbook are presentation snapshots. Update and reconcile them separately after any scoring change.

## Files

| Location | Contents |
|---|---|
| [report/](report/) | A4 PDF and [editable Markdown](report/evaluation_report.md) |
| [data/evaluated/](data/evaluated/) | Fixed reference, one row per posting in the label file, and a [258-row skill audit](data/evaluated/skill_level_audit.csv) with exact excerpts |
| [outputs/](outputs/) | Workbook, full error log, [JSON metrics](outputs/metrics.json) and [CSV summary](outputs/metrics_summary.csv) for primary, core-only and literal scoring |
| [src/](src/) and [tests/](tests/) | Input verification, scorer and unit tests |
| [docs/](docs/) | Annotation policy, aliases, methodology, AI disclosure and flagged decisions |

## Limitations and AI usage

These 50 synthetic postings reuse ten role templates. Tag quality cannot establish downstream matching outcomes or explain internal model behavior. The generating model was unavailable for intervention testing. ChatGPT assisted with the policy, reference decisions, code, analysis, writing and formatting. Python computed the results. Human review is pending, including [six flagged postings](docs/ai_usage_disclosure.md).
