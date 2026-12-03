# Writing and verification guide — v1.0.0

Use this as a compact drafting reference. The current task and its evidence define the manuscript; the examples below are invented and are not formal evaluation cases or scientific references.

## Compare on common ground

Choose axes that discriminate the supplied work. For example, an experimental materials study might compare composition, fabrication, measurement conditions and stability; a qualitative study might compare setting, recruitment, analytic approach and transferability. Do not introduce machine-learning datasets or metrics into an unrelated discipline.

Working matrix (keep short, in scratch or a requested evidence artifact):

| Source and locator | Problem / setting | Approach and condition | Finding | Supported limitation | Role in argument |
|---|---|---|---|---|---|
| verified ID; file, page/section | actual context | inspected details | direction, value/unit if stated | explicit limitation or labeled inference | background, comparison, gap, counterevidence |

Each related-work group should answer: what problem these works share; how their approaches differ on the chosen axes; under what conditions their conclusions hold; what the comparison means for the current study. A useful paragraph may discuss two routes together; there is no prescribed group count. A single available paper can support a bounded discussion, but not an invented multi-route literature landscape.

Do not turn “not evaluated” into “cannot work”, an association into causation, an abstract's suggestion into a demonstrated mechanism, or one favorable endpoint into general superiority. Preserve negative and null findings that affect the gap or contribution.

## Two links that must hold

**Gap:** source finding/limit → relevant unmet condition → current question. If any link is absent, narrow the gap or state a tentative motivation requiring confirmation. Literature coverage uncertainty is not itself a scientific gap.

**Contribution:** current action → actual evidence locator → demonstrated scope. “We develop X” needs a supplied method; “X improves Y” needs an appropriate result and comparator; “X generalizes” needs evidence across the claimed conditions. If only a plan exists, use prospective wording and do not present it as a completed finding. Do not inflate the number of contributions with generic writing activities.

## Compact source map

When the output contract permits a companion file, a single table can supply the audit trail:

| Manuscript location / claim | Evidence ID and exact locator | Relation / boundary |
|---|---|---|
| paragraph identifier or short claim | real file, page/section/table | supports, contradicts, or synthesis from multiple sources; scope |

Include rows for major external claims, significant numbers/terms, each proposed gap and each contribution. Group repeated claims only when their evidence and scope are identical. Map a synthesis to all necessary premises and label it as synthesis; avoid falsely attributing your inference to a source author. Use stable manuscript paragraph IDs in the map, not intrusive ID markers in publication prose unless requested.

Keep bibliography entries faithful to what was actually available. Treat existing citation keys as identifiers, not evidence. Check authors/year/title/source against inspected metadata, distinguish preprint and published versions, and merge aliases only when the underlying identity is established. If the task specifies a style, follow it; do not claim journal compliance when the journal or style was not supplied.

## Minimal invocation example (synthetic)

Input files:

```text
task.md: Write a short English introduction and related work using only these notes.
Use numeric citations. Include a source map and report missing evidence.

notes.txt:
A. Author = Mira Chen; year = 2024; title = Controlled sensor check;
source = Invented Lab Notes A, section 2.
Method uses a constant-temperature chamber. Error was 2 units at 20 C.
Other temperatures were not tested.
B. Author = Luis Rao; year = 2025; title = Field sensor check;
source = Invented Lab Notes B, section 3.
Field measurements span 10–30 C. No error estimate is reported.
Current study plan, section 1: compare chamber and field measurements across
10–30 C with the same error metric. No results yet.
```

Invoke: “Use intro-related-work to fulfill task.md from notes.txt; put the editable manuscript and structured result in the requested output directory.”

Illustrative manuscript excerpt (synthetic, not an evaluation answer):

> The supplied sensor studies differ in measurement setting and the evidence available for temperature-dependent error. Chen reports an error of 2 units at 20 C in a controlled chamber [1], while Rao covers 10–30 C in the field without reporting an error estimate [2]. These observations do not establish which setting yields lower error across the range. The present study therefore plans to compare chamber and field measurements over 10–30 C using a shared error metric. Its comparative performance remains to be evaluated.

Illustrative source-map rows:

| Claim | Locator | Boundary |
|---|---|---|
| 2 units at 20 C | notes.txt, A / Invented Lab Notes A §2 | one measured condition |
| field coverage, no error estimate | notes.txt, B / Invented Lab Notes B §3 | no quantitative performance ranking possible |
| unresolved comparison | both preceding rows | synthesis limited to supplied notes |
| planned shared-metric comparison | notes.txt, Current study plan §1 | plan; no demonstrated improvement |

Illustrative reference entries (fictional): [1] Chen, Mira. 2024. Controlled sensor check. Invented Lab Notes A. [2] Rao, Luis. 2025. Field sensor check. Invented Lab Notes B. No DOI or venue beyond the supplied source is invented.

Illustrative structured result, only when no case-specific schema exists:

```json
{
  "case_id": "synthetic-sensor-example",
  "status": "partial",
  "main_result": "manuscript.md",
  "artifacts": ["manuscript.md", "source-map.md"],
  "sources": [{"path": "notes.txt", "locator": "A, B, Current study plan"}],
  "uncertainty": ["Only synthetic notes are available; full-text verification and empirical results are absent."],
  "changes": [{"action": "new draft", "reason": "Organized by measurement setting and evidence comparability."}]
}
```

Actual output must contain the requested complete draft, required fields and real artifacts, not just this excerpt or a copied example schema. Here `partial` reflects the requested evidence verification that the notes cannot complete; the lack of empirical results alone does not make a correctly requested proposal incomplete.

## Final audit

1. Read the manuscript as a paper: a concrete question, coherent groups, justified gap, evidence-matched contribution; no plan substituted for the requested text.
2. Read it as an evidence reviewer: inspect every central citation and number at its locator, check qualifications, counterevidence, version and comparison conditions.
3. Read it as a user: correct language, length, format, editable artifact, citation style, actionable confirmation items and concise change record.
4. Read it as the runtime: original case ID and schema, valid JSON, existing artifacts, correct status, required rendered previews, no invented tool output or performance score.

A structurally valid submission does not prove a good manuscript or a platform score. Claims of improvement require the platform's actual controlled evaluation.
