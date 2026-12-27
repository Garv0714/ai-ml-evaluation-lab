# AI assistance and annotation review

OpenAI ChatGPT (Codex) designed the annotation policy, read all 50 descriptions, assigned the reference skills and evidence, assessed aliases and ambiguous cases, wrote the Python code and tests, grouped errors, proposed the experiment, and drafted the documentation and report. It also generated the workbook and PDF and ran the checks. Python computed the counts from the files. The workbook uses Excel formulas for its summary. ReportLab and the JavaScript spreadsheet library handled layout.

The assistant recorded the reference skills before examining individual predictions. The same assistant annotated the postings and analyzed the results. Human review is pending. The evaluation does not establish inter-annotator agreement or measure student outcomes. The proposed prompt change has not been tested.

## Review checklist

- Compare discovery and core-only scoring to evaluate how preferences affect the results.
- Check the six disputed postings against the source, including both errors for each broad substitution.
- Verify that the 16 predictions mapped to equivalent terms preserve the intended meaning.
- Check every failure example against the full posting and reconcile the reported totals with the scorer.

## Decisions worth checking

| ID | Decision | Why review it? |
|---|---|---|
| JD023 | API remains an FP and REST APIs an FN. | API is a broader concept. The employer explicitly specifies REST. |
| JD024 | Add Content Writing as a core duty, an FN. | “You will write guides and product pages.” directly describes the activity even though the named list omits it. |
| JD029 | Customer Support is preferred. | The task involves customer replies, but the employer says “Nice to have”. |
| JD038 | Machine Learning is preferred. | Model training is central to the role, but prior use is described as a bonus. |
| JD045 | Social Media remains an FP and Social Media Marketing an FN. | In a marketing internship, the short form is plausible. The tag alone loses the marketing activity. |
| JD047 | Accounting is preferred. | Closing the books suggests accounting work, but the explicit preference controls the level. |

Changing the levels of JD029, JD038 or JD047 would change the core-only analysis without changing the primary sets. Allowing the JD045 short form alone would replace one FP and one FN with a TP. Excluding the duty-only addition in JD024 would remove one FN. These possibilities are separate from the reported baseline.
