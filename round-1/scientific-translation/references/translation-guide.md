# Translation conventions and example — v1.1.0 candidate

## Evidence and terminology

Source fidelity takes precedence over style smoothing. Match the actual requested range. Use stable segment IDs (such as S0001 or a supplied ID) and source file/page/section/table locators; IDs assigned during extraction are not claimed to be original printed paragraph numbers. If a paragraph continues across pages, retain both page locators in one unit. Preserve source sentence order unless a grammatical restructuring retains explicit correspondence.

Suggested scratch ledger, adapted to the case (not a replacement for its output contract):

```json
{
  "units": [
    {"id": "S0001", "source": "Original text", "locator": "paper.pdf, PDF page 2, abstract paragraph 1", "protected": ["[7]", "10 mM"]}
  ],
  "translations": [
    {"id": "S0001", "target": "Actual translated text", "status": "complete"}
  ],
  "terms": [
    {"source": "source term", "target": "approved target", "unit_ids": ["S0001"], "allowed_variants": []}
  ]
}
```

The source inventory must come from inspected material, not from already translated paragraphs; otherwise a missing paragraph could disappear from both sides of the check. Track title, headings, table cells and captions as units with useful locators. For a table, preserve row/column IDs so moving a value to a neighboring row cannot look like complete coverage. Preserve required bibliography/citation labels and scientific notation.

Glossary record: source term | target | sense/context | source locator | abbreviation | allowed variants | decision basis. Prefer author-defined usage and supplied glossary, then inspected domain context. A provided glossary conflict needs an explicit recorded decision. A word can have multiple senses; scope each decision to relevant units. Do not blindly replace substrings in translated text. Track a changed term across all prior units, then recheck the whole requested range.

Explicit protected tokens in the optional helper are exact strings expected in both source and target: numbers with units, formula strings, labels or citation markers. For legitimately translated or typographically normalized tokens, verify the value and meaning directly, retain a mapping in notes, and do not demand byte identity. If a formula is retained as an image, its locator/artifact supplies evidence; a text-token check cannot certify its pixels. Automatic omission warnings are not proof of scientific error, and their absence is not proof of correctness.

## Optional audit helper

Run the installed `scripts/check_alignment.py` with `--input PATH --out PATH`. Only Python 3.9+ standard library is required; no installation or external service. Paths may be absolute and the script is independent of current working directory. It reads one JSON object with arrays `units`, `translations` and optional `terms` as above. `units` and `translations` are ordered; IDs must be unique. Each unit needs nonempty `id`, `source` and `locator`; each translation needs `id`, `target` and a status (`complete`, `partial`, `unreadable`, `retained`). A `retained` unit must contain the original text exactly. The optional `protected` list contains exact source tokens; `unit_ids` on terms specifies where to check a chosen sense. Without `unit_ids`, checks apply to units containing the source term literally. Term detection is literal and case-sensitive; scope it explicitly for inflections, ambiguous senses or case variants.

Exit 0: no ledger errors or open review flags. Exit 1: missing/duplicate/out-of-order/empty units or review flags (including declared partial units, protected-token or term differences). Exit 2: unreadable or malformed input. Output JSON contains `errors`, `review_flags` and counts; a pass is only a ledger check, never a semantic certification. If a required file cannot be read or an output cannot be written, stderr reports the error and exit is 2. Never hide unresolved partial units to make this report pass. Review warnings and correct the translation or document a verified exception, following the original contract.

## Minimal invocation example (fully synthetic)

Invented source `sample.txt`, paragraph 1:

> The gel did not swell at 10 mM unless heated above 40 °C [7]. This observation may reflect a reversible transition.

Task: translate this paragraph into Chinese with bilingual correspondence; keep the unit conventions and citation marker, use “凝胶” for gel, and identify a consequential ambiguity if the source has one.

Invocation: “Use scientific-translation on sample.txt paragraph 1; produce editable bilingual text and a glossary. This is synthetic input, not a formal evaluation case.”

Illustrative output (synthetic):

**S0001 — sample.txt, paragraph 1**

Source: The gel did not swell at 10 mM unless heated above 40 °C [7]. This observation may reflect a reversible transition.

译文：在 10 mM 条件下，凝胶只有在加热至高于 40 °C 时才会膨胀 [7]。这一观察结果可能反映了一种可逆转变。

Verification note: the first sentence makes heating above 40 °C a necessary exception to non-swelling; it does not establish that heating alone guarantees swelling. The illustrative “才会” construction can suggest sufficiency to some readers; a safer final rendering is “在 10 mM 条件下，凝胶不会膨胀，除非将其加热至高于 40 °C [7]。” Preserve “可能” in the second sentence. This shows why fluent wording must be checked separately for logical scope.

Final example translation after review:

> 在 10 mM 条件下，凝胶不会膨胀，除非将其加热至高于 40 °C [7]。这一观察结果可能反映了一种可逆转变。

Glossary: gel → 凝胶 (material in sample.txt paragraph 1); reversible transition → 可逆转变 (possible interpretation, not a proven mechanism). Values, units, strict “above”, citation [7], negation/exception and “may” remain aligned. Reference [7] is a marker in this invented excerpt; do not invent its bibliographic entry.

For a real paper return the complete requested range and actual contract, not this example. A translation-only request can be complete without an available bibliography entry if no bibliographic verification was requested; identify the reference limitation where relevant instead of inventing the entry.

## Final source-to-target checklist

- Coverage: every in-scope source ID occurs exactly once, in order, with actual target content; all exclusions and unreadable spans are visible and justified. Check source pages themselves for inventory omissions.
- Structure: headings, paragraphs, cross-page continuity, captions, table axes/notes, equations and citation markers remain connected correctly. No repeated context overlap is emitted.
- Meaning: who did what to what; antecedent; negation, quantifier, conditional and exception; causal versus associational wording; uncertainty; comparison direction and baseline; limits of the conclusion.
- Scientific invariants: exact reported numbers, sign, range, exponent, uncertainty, unit, variable/case, formulas, figure/table/equation IDs and reference labels. Do not use a number-count match as evidence that units or table placements are correct.
- Terminology: approved target per sense in title, abstract, body, figures/tables and conclusion; justified variants recorded; no accidental acronym expansion or translated identifier.
- Deliverable: actual editable bilingual artifact in requested format, real preview if required, original JSON contract and ID, concise glossary/source map, localized uncertainty and meaningful revisions. No claimed official score, unseen source inspection or invented tool execution.

## Candidate v1.1: automatic link inventory

The helper now compares HTTP(S) URLs and DOI strings found in each aligned source/target pair, including counts, without requiring a protected list. It flags missing, changed, added or repeated links. Trailing prose punctuation and unmatched closing brackets are excluded for comparison only; source and target bytes are never rewritten. Scheme/path/query/fragment and DOI casing remain exact. Balanced parentheses within a DOI are retained. Markdown label destinations are compared as links.

This is conservative text matching, not DOI resolution or a semantic check. A URL wrapped across source lines, unconventional DOI punctuation, OCR damage, or an authorized DOI-to-resolver-URL conversion needs direct review. Correct translation can trigger review flags for an authorized notation conversion. Never silently remove flags by editing the original source.
