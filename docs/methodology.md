# Methodology and error analysis

## What the score measures

A skill can help a student find a role even when the employer only prefers it. The primary measure gives each distinct (posting, skill) pair equal weight. Micro-averaging pools the decisions before division, so a posting with six skills contributes more opportunities for error than one with three. Exact set match measures whether a student sees a completely correct set for a posting. Neither measure estimates actual application outcomes.

## Input audit

The original uploads are the source of record. Copies fetched from the two [source links](../README.md#reproduce-the-evaluation) matched the uploads byte for byte. The download script pins both SHA-256 digests.

| Check | Observation |
|---|---|
| Jobs | Comma-separated UTF-8, with quoted text fields. Headers are `jd_id`, `title`, `company`, `description`, `model_tags`. |
| Coverage | All 50 rows evaluated. JD001 through JD050 are distinct, with 50 distinct descriptions, 10 titles and 10 synthetic company names. No blank fields or duplicate IDs. |
| Skills | One column, `skill`. All 54 entries are nonempty and distinct even after case folding. |
| Formatting | No outer field padding, empty list elements, case-only mismatches or inconsistent delimiters. A semicolon and space separates tags. Preserve punctuation in names such as Node.js and C++. |
| Predictions | 200 entries, 1 to 7 per posting. Zero duplicate predictions within a posting, before and after normalization. |
| Noncanonical text | 34 predictions across 26 postings differ from the approved spellings. Of these, 16 are equivalents and 18 remain invalid across 17 postings. |
| Overlap | User Research is more specific than Research. Copywriting, Copy Editing and Content Writing are distinct activities. Generic communication falls outside the vocabulary. |

## Reference construction and normalization

The initial audit exposed headers and aggregate counts. The assistant then read all descriptions with titles and vocabulary, with individual prediction lists hidden. It wrote the [rules](annotation_guidelines.md), assigned skills and levels by posting, and recorded the exact supporting clauses in [reference.csv](../data/evaluated/reference.csv) before inspecting those lists. A script attached and checked quotations against the source. The semantic choices were AI-assisted and have no independent human sign-off.

The reference has 177 explicit core entries, one duty-only entry and 50 preferences. Each posting contains one preference. A repeated title or duty cannot add a second copy. The [alias register](synonym_mapping.csv) was applied to prediction spellings after fixing this reference. It changes the spelling of equivalent predictions, never the reference.

| Accepted forms | Occurrences |
|---|---:|
| Excel → Microsoft Excel | 5 |
| Financial Modeling → Financial Modelling | 4 |
| Node → Node.js | 4 |
| JS → JavaScript, ML → Machine Learning, Postgres → PostgreSQL | 1 each |

For Node, JS and ML the scorer requires the full target name in the description. This conservative context check fits these postings and would need review on unfamiliar wording. Other unmatched predictions remain visible. The 18 invalid entries include Leadership (7), Teamwork (3), Problem Solving (3), Communication (2), Time Management (1), API (1) and Social Media (1). Communication occurs in the text, but no general communication skill is approved.

## Scoring and checks

Let P be the unique normalized predictions and G the expected skills for a posting. Intersect for correct tags, subtract G from P for wrong tags, and subtract P from G for misses. Sum these counts over all postings. A substituted broad term may generate two decisions, one extra term and one missing specific skill. There is no partial credit.

| Primary measure | Calculation | Result |
|---|---|---:|
| Precision | TP / (TP + FP) | 170/200 = 85.00% |
| Recall | TP / (TP + FN) | 170/228 = 74.56% |
| Incorrect-tag rate | FP / (TP + FP) | 30/200 = 15.00% |
| Missed-skill rate | FN / (TP + FN) | 58/228 = 25.44% |
| F1 | 2TP / (2TP + FP + FN) | 340/428 = 79.44% |
| Exact match | Identical sets / all postings | 4/50 = 8.00% |

F1 is the harmonic mean of precision and recall, calculated from counts before rounding. A blank prediction set misses every reference skill. With an empty reference, every prediction is wrong. Two empty sets match exactly. A zero denominator gives an undefined rate (JSON null, CSV n/a). F1 is zero if only one set is empty. The supplied reference requires at least one entry per ID because all 50 postings have skills. Empty-set behavior is tested separately.

Across 50 jobs, 46 had errors, 39 had misses, 26 had wrong tags and 19 had both. The four exact matches were JD034, JD038, JD048 and JD050. Counting all unused skills as true negatives would reward silence on irrelevant skills and make conventional accuracy misleading. Some invalid tags are even outside that decision space.

The label table keeps the original prediction string and separate canonical sets. The audit has exactly 258 rows, one per skill in each union. For an FP, the excerpt gives context for checking the original posting. Absence is a judgment about the entire posting. No negative examples outside the union enter the audit.

The scorer validates unique keys, expected vocabulary, source substrings, disjoint partitions and both count identities per job and in aggregate. Complementary rates sum to one when defined. A separate pass through prediction and reference membership flags reconstructs the decisions and totals from the saved audit. The error file contains every FP and FN exactly once.

## Sensitivity to the scoring policy

| View | TP / FP / FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Discovery, primary | 170 / 30 / 58 | 170/200 = 85.00% | 170/228 = 74.56% | 340/428 = 79.44% |
| Core only | 150 / 50 / 28 | 150/200 = 75.00% | 150/178 = 84.27% | 300/378 = 79.37% |
| Literal labels only | 154 / 46 / 74 | 154/200 = 77.00% | 154/228 = 67.54% | 308/428 = 71.96% |

The core view keeps all predictions and excludes preferences from the target. Its 50 extra predictions include 20 genuine preferences, so the lower precision reflects the narrower task. The raw output has no level field. The literal view retains the primary target but skips alias credit. It shows the cost of evaluating by spelling alone.

## Three recurring patterns

Each error has one primary category. Assign every FP to invalid or unsupported tags first. Split FNs by reference level into preferred or core. Multiple errors can share an ID, so add error counts, never affected-posting counts. These are observable behaviors. The predictions alone cannot establish the model's internal cause.

### 1. Missed preferences

The model omitted 30 preferences in 30 postings. It missed 11 of 15 “plus” clauses, 11 of 20 “bonus” clauses and 8 of 15 “nice to have” clauses. The issue spans all three phrasings. Students searching by an additional skill may miss an opening where that skill would help.

| ID | Source wording | Expected behavior |
|---|---|---|
| JD001 | “Data Cleaning is a plus, not a must.” | Include Data Cleaning as preferred. |
| JD006 | “Nice to have: Prototyping.” | Include Prototyping as preferred. |
| JD017 | “Bonus if you have used GST.” | Include GST as preferred. |

### 2. Missed core skills

The model omitted 28 core skills across 22 postings. Of these, 27 were named and one was supported by a duty. A partially extracted list can hide a good match or leave a student unaware of work the role requires.

| ID | Source wording | Expected behavior |
|---|---|---|
| JD002 | “You will use React, TypeScript, CSS and JavaScript every day.” | Retain React alongside the other three. |
| JD010 | “You will use Recruiting, Interviewing and HR Operations every day.” | Keep Recruiting and add Interviewing and HR Operations. |
| JD043 | “Required: REST APIs, PostgreSQL and Node.js.” | Add REST APIs and PostgreSQL alongside the normalized Node.js tag. |

### 3. Invalid or unsupported tags

There were 30 extra tags across 26 postings. Eighteen have no approved equivalent. The other 12 are valid vocabulary items unsupported by the posting, comprising SAP (4), Kubernetes (3), Blockchain (3) and Machine Learning (2). These tags can route students toward roles where their matched skill has no stated use.

| ID | Source wording | Expected behavior |
|---|---|---|
| JD007 | “We need someone who knows Financial Modelling, Microsoft Excel, Accounting and GST.” | Remove Kubernetes. No duty mentions container orchestration. |
| JD011 | “You must be comfortable with Data Cleaning, SQL, Tableau, Microsoft Excel and Power BI.” | Remove Leadership. It is unlisted and unsupported. |
| JD031 | “Good communication matters in this team.” | Omit Communication. Do not substitute Written English. |

## One proposed change

**Add a dedicated preference field to the extraction prompt.** Ask the model to return every explicitly preferred approved skill alongside its exact supporting phrase. Keep the field separate from core requirements. Use its contents for discovery without treating them as prerequisites. A positive “plus, not a must” belongs here. An unrelated mention or a statement that a skill is unnecessary does not.

This category ties for the largest count and alone explains 30 of 58 misses. Preferred recall is 20/50 = 40.00%, compared with core recall of 150/178 = 84.27%. The target is narrow and directly measurable. A risk is overreading polite suggestions or negated mentions. Extra output may also increase latency. A correctly tagged preference can still harm students if the matching system treats it as a hard filter.

### Proposed validation, no experiment run

1. Keep these 50 postings and outputs fixed for diagnosis. Develop the prompt on separate examples. Lock it before seeing the new test labels.
2. Prepare 120 fresh synthetic jobs across the ten roles with new wording, including 100 with one preference each and 20 with only negative or background mentions of potential preferences. Have reviewers label them without seeing either output and resolve disagreements before scoring.
3. Run the original and changed prompts on identical jobs with the same model version and decoding settings. Compare micro precision, recall, F1, missed and incorrect rates, core and preferred recall, and all three error counts. Check preference-level assignments separately so moving a preference into a required field earns no level credit.
4. Aim to recover at least 10 additional preferred skills per 100 compared with the paired baseline, with higher overall recall and F1, no fall in precision or core recall, and no increase in extra tags or core misses. Check the 20 controls for newly invented preferences. Inspect paired changes by role and report uncertainty by resampling postings, keeping each pair together. Treat small or unstable differences as inconclusive.

These are proposed thresholds. No access to the generating model or evidence of an improvement is claimed.
