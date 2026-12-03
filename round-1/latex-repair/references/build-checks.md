# Build verification and synthetic example

For a synthetic `main.tex` containing a small article, `\label{sec:a}` and `\ref{sec:a}`, invoke the helper on its real directory. A real TeX engine must be installed. Successful exit0 with a newly generated main.pdf, captured log and no unresolved references demonstrates compilation only; inspect a rendered page separately. If the input has an unmatched brace, preserve the failing log, fix the brace in source, and rebuild; a stale PDF is not evidence that the broken source compiled.

Helper invocation:

```text
python3 SKILL_ROOT/scripts/build_project.py --project ACTUAL_PROJECT --main main.tex --engine pdflatex --out BUILD_EVIDENCE_DIRECTORY
```

`--engine` may be pdflatex, xelatex or lualatex. Paths are resolved explicitly; a main file must stay inside its named project and exist. Each compiler call has a timeout. If latexmk is available, it manages passes; otherwise the helper invokes engine twice, with BibTeX or Biber between when the actual auxiliary files request it, then an additional engine pass. A missing required bibliography tool is a failure, not ignored. Shell escape is disabled.

Exit0 means compiler calls succeeded, a fresh output PDF exists, and no detected unresolved-reference/citation or fatal-log messages remain. Exit1 means build/check failure. Exit2 means invalid input or unavailable required engine. Output JSON records exact invoked commands, return codes, versions and PDF/source hashes. This is not a complete TeX parser, visual QA, package provenance detector or proof of scientific fidelity; review the real log and PDF independently. Overfull/underfull warnings are reported for layout inspection rather than deleted from the manuscript.
