# AI skill tagging — Model evaluation and error analysis

The model missed 30 of 50 preferred skills and 28 of 178 core skills. That gap can hide relevant openings from students searching by a bonus skill.

## Evaluation method

The review covers all 50 synthetic job descriptions and the 54 approved skills. An AI assistant recorded reference skills and excerpts before seeing each posting’s predictions. The reference includes named requirements, daily tools, direct duties and explicit preferences. Preferences help discovery and stay separate from prerequisites. Equivalent names such as Excel and Microsoft Excel count once. A generic API tag cannot stand in for REST APIs.

## Results

| Count | Total | Measure | Fraction | Rate |
|---|---:|---|---:|---:|
| Job descriptions | 50 | Exact match | 4/50 | 8.00% |
| Predicted tags | 200 | Precision | 170/200 | 85.00% |
| Expected tags | 228 | Recall | 170/228 | 74.56% |
| Correct tags | 170 | F1 | 340/428 | 79.44% |
| Wrong tags | 30 | Incorrect-tag rate | 30/200 | 15.00% |
| Missing skills | 58 | Missed-skill rate | 58/228 | 25.44% |

Micro-averaged rates pool skill decisions across postings. F1 uses twice the correct count divided by predicted plus expected tags. Of 50 postings, 39 had misses, 26 had wrong tags and 19 had both.

## Three failure patterns

### Missed preferences | 30 misses

JD001 says “Data Cleaning is a plus, not a must.” JD017 says “Bonus if you have used GST.” Both skills should appear as optional matches so students can find roles that value them.

### Missed core skills | 28 misses

The model missed 27 named skills and one direct duty. In JD002 it skipped React in “React, TypeScript, CSS and JavaScript every day.” In JD043 it kept only Node.js from “REST APIs, PostgreSQL and Node.js.” The missing skills can hide jobs from qualified students.

### Invalid or unsupported tags | 30 wrong tags

Of the 30 extra tags, 18 fall outside the vocabulary and 12 lack evidence. In JD007 the model added Kubernetes to a finance role that asks for “Financial Modelling, Microsoft Excel, Accounting and GST.” JD031 says “Good communication matters” but Communication is outside the vocabulary. Both tags can send students to irrelevant results and should be removed.

## Recommended fix and validation

Add a preferred-skills field to the prompt. Require a supporting phrase for each approved preference and keep it out of eligibility filters. Preferences account for 30 of 58 misses. The main risk is treating incidental mentions as preferences.

Compare both prompts on 120 new, independently labeled jobs, with one preference in each of 100 jobs and none in 20 controls. Target at least 10 additional preferences recovered per 100, higher recall and F1, and no drop in precision or core recall. This experiment has not run.

## Tool disclosure

ChatGPT assisted with policy, annotations, code, analysis and writing. Python calculated the metrics. Human review is pending. These synthetic postings do not establish real-world matching outcomes.
