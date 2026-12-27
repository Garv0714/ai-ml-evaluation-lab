# Annotation policy v1

The unit is one distinct skill in one posting. Read the description with the approved vocabulary, without the posting's predictions. Record the skill, level, an exact excerpt and the reason. Resolve the following rules before comparison. An AI assistant made these judgments. Flags mark specific decisions for the candidate to check.

## What counts for matching?

1. **Required.** Include named requirements ("Required", "must", "need someone who knows") and named daily tools ("will use ... every day"). Daily use establishes an operational need even if the employer does not say applicants must have prior experience.
2. **Responsibility.** Include a duty when performing it directly constitutes the approved skill, even without its literal name. Writing guides and product pages qualifies as Content Writing. Count a duty-only skill as core in the secondary analysis, with its own label so the distinction is visible.
3. **Preferred.** Include explicit bonuses, nice-to-haves and "a plus, not a must". These can help a student discover an opportunity. Keep them separate from eligibility requirements. An explicit preference for a skill takes precedence over an implication from the title or duties. An explicit requirement outranks a preference if both occur. Count each skill once.
4. **Excluded.** Reject background mentions, skills explicitly ruled out without a positive preference, unsupported associations and ambiguous abbreviations. Titles and company names alone are insufficient. Good communication does not establish Written English. Setting up interviews does not establish Interviewing. Running unspecified campaigns does not identify a channel. APIs need not use REST. A skill absent from the list cannot be a miss.
5. **Alternatives and overlap.** Credit both named options in an explicit alternative for discovery. Mark them as alternatives, never as two mandatory requirements. Exclude these options from a strict individual core list unless independently required. No such choice appears here. Never expand a child skill into its parent by default. Separate User Research from Research, Copy Editing from Copywriting and Content Writing, and PostgreSQL from SQL. Each needs its own evidence.

## Canonical names

Split on semicolons. Trim and collapse whitespace, compare whole labels without regard to case and restore approved casing. Preserve punctuation unless an explicit mapping covers it. Accept only a genuine equivalent of the same skill in context, such as Excel for Microsoft Excel or JS for JavaScript. Use the [alias register](synonym_mapping.csv) for the complete operational mapping. Require contextual support for ambiguous shorthand. Never match substrings, infer Python from Machine Learning, or credit a different product just because it has a similar use.

Keep raw predictions for inspection. Count identical normalized predictions once per posting and report duplicates separately. A nonempty prediction without an approved equivalent remains a false positive even if it seems plausible. An empty field is an empty set. Reject malformed lists with empty elements. Reject noncanonical or duplicate reference rows.

## Decisions and changes

For predicted set P and reference G, a **TP** belongs to both, an **FP** belongs only to P and an **FN** belongs only to G. Score all three positive levels for discovery. The secondary view keeps the same predictions and restricts G to required and duty-only skills. An explicitly preferred match is then outside that narrower target. This does not imply the model called it mandatory.

Retain disputed decisions under the same policy until reviewed. Record any change, its rationale and affected IDs, and rerun the whole evaluation. The primary reference was fixed before row-level comparison. No score-driven rule changes were made.
