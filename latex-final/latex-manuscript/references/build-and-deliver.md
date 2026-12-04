# Build and deliver guide — v1.2.0

## Minimal invocation example (fully synthetic)

Task: “Create a complete short LaTeX methods section from notes.txt using the supplied template. Keep the measurement and equation, reference it in the prose, and deliver editable source, compiled PDF and source map.”

Invented notes: “The instrument measures voltage V and current I. Resistance is defined as R=V/I. A single synthetic measurement has V=3.0 V and I=0.50 A. No population result or performance comparison is supplied.”

Invoke this Skill on the actual synthetic notes/template. The resulting full section may say: “Voltage and current were measured with the instrument. Resistance was computed using Eq. (1). For the supplied measurement, V=3.0 V and I=0.50 A.” Equation(1) contains R=V/I. It must not invent repeated trials, uncertainty, an instrument model or a claim of improved performance. If the task asks for a computed resistance, calculate and label its derivation separately; otherwise preserve the supplied measurements without adding new results.

Expected behavior: actually create the full source section/project with the supplied class, compile it, render/inspect its page, map the values/equation to notes.txt, and fill the task's result contract with the actual requested content. Merely compiling “Hello world” or an unchanged template fails this request even though the compiler exits0. This example is illustrative, not a platform case or formal output.

## Optional build helper interface

```text
python3 SKILL_ROOT/scripts/build_project.py --project ACTUAL_PROJECT --main main.tex --engine tectonic --out BUILD_EVIDENCE --timeout 120
```

The main file must exist within the project; choose the correct engine from task/configuration. The helper creates a fresh build directory, runs the engine/version probe, manages latexmk or engine/bibliography passes, and retains actual command logs. Tectonic uses its own convergence loop with --untrusted, --keep-logs and --keep-intermediates. It is not an interchangeable substitute for a specifically required TeX Live engine. No shell escape, custom downloader or implicit software installation is added by the helper. Runtime permissions govern dependency access of the selected tool.

`--timeout` is a total wall-time allowance for compiler/bibliography subprocesses in this build. Invalid input or absent required engine returns2. A nonzero tool result, absent fresh PDF/log, unresolved references/citations, missing-character warnings or fatal messages returns1. A completed fresh build with no detected blocking issue returns0 and status compiled_pending_visual_review. Layout warnings remain visible for inspection rather than being erased from source. JSON evidence contains exact calls, engine output, source/PDF hashes and paths; it is a build report, not the original task's result.json.

A PDF header or log scan alone cannot establish full content/semantic/visual correctness. Review real logs and rendered pages separately, and keep actual evidence for required template/version/font/bibliography claims. Custom workflows can use direct actual commands instead; no obligatory script chain.

## Final product checks

| Dimension | Evidence needed |
|---|---|
| Requested content | Actual complete paragraphs/equations/tables/edits present in the saved source, acceptance map reconciled |
| Scientific fidelity | Numbers, units, signs, conditions and citations mapped to actual inputs; no invented results |
| Build | Fresh successful PDF, final logs, resolved references/citations, actual engine/commands |
| Visual quality | Real page renders inspected; no missing glyphs, clipping or overlapping content |
| Portability | Required class/style/assets/bibliography retained with valid relative paths |
| Structured result | Exact original fields/types/case ID, actual requested content and existing artifact paths |

Missing materials: identify exact source/section/figure and preserve usable supported text. Missing template or required dependency: name the failing file/log message, use an authorized compatible alternative only when it meets the task, otherwise partial. Unknown metadata stays an explicit author confirmation item. A comparison of before/after build success is not a fair Base/Skill model evaluation, so do not invent improvement percentages or benchmark scores.
