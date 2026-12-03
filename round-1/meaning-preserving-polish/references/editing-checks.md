# Editing checks and example

## Minimal example (invented text, not a formal case)

Input: “These result suggests that the treatment may reduces error by 3.0% in this cohort [4].”

Request: minimally polish academic English; keep the scientific claim and provide a reason.

Revised: “These results suggest that the treatment may reduce error by 3.0% in this cohort [4].”

Change record: S1; grammar; plural demonstrative requires “results” and “suggest”; modal “may” takes base-form “reduce”. Preserve “may”, 3.0%, this cohort and [4]. Do not rewrite it as “The treatment reduces error by 3%” because that removes uncertainty, precision and scope. If the intended result was singular, flag this local number ambiguity rather than changing a scientific endpoint by assumption.

Example outputs: complete polished paragraph in `revised.md`, actual S1 before/after row with reason in `changes.md`, and original contract fields in `result.json`. This example illustrates behavior; do not copy its facts or citation into another manuscript.

## Operational checks

- Scope: requested passages only; all their sentences retained or explicitly mapped after splitting/merging.
- Hard errors: subject–verb agreement, countability, articles/prepositions, parallel structure, modifier attachment and punctuation addressed where present.
- Evidence: numerical values/units, statistical qualifiers, math, citation markers and figure references preserved.
- Meaning: subject, comparator, direction, modality, negation, cause/association and population checked in context.
- Terminology: per-sense mapping and abbreviation expansion grounded in manuscript; accepted replacements propagated globally.
- Explainability: final edited sentence matches the recorded after-text and the reason identifies a concrete change.
- Product: complete editable revision, appropriate actual preview, faithful contract fields, sources and specific author queries. No local test or checklist is claimed as a platform quality gain.
