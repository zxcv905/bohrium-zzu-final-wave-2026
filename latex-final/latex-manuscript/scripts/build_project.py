#!/usr/bin/env python3
"""Run a declared LaTeX build and retain real compiler evidence; no fake PDF."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def build(project, main, engine, out, timeout=120):
    project, out = Path(project).resolve(), Path(out).resolve()
    candidate = (project / main).resolve()
    if not project.is_dir() or not candidate.is_file() or not candidate.is_relative_to(project) or candidate.suffix.lower() != '.tex':
        raise ValueError('main must be an existing .tex file inside the project')
    if engine not in ('pdflatex', 'xelatex', 'lualatex', 'tectonic'):
        raise ValueError('unsupported engine')
    compiler = shutil.which(engine)
    if not compiler:
        raise ValueError('required engine unavailable: ' + engine)
    out.mkdir(parents=True, exist_ok=True)
    # A fresh directory makes it impossible to mistake an older PDF for this run.
    import tempfile
    build_dir = Path(tempfile.mkdtemp(prefix='tex-build-', dir=out))
    calls = []
    deadline = time.monotonic() + timeout
    env = os.environ.copy()
    env['BIBINPUTS'] = str(project) + '//' + os.pathsep + env.get('BIBINPUTS', '')
    env['BSTINPUTS'] = str(project) + '//' + os.pathsep + env.get('BSTINPUTS', '')

    def invoke(argv, cwd=project):
        started = time.monotonic()
        remaining = deadline - started
        if remaining <= 0:
            calls.append({'argv': [str(a) for a in argv], 'cwd': str(cwd), 'return_code': 124,
                          'elapsed_seconds': 0, 'log': None, 'not_executed': 'total build deadline exhausted'})
            return 124, 'Total build deadline exhausted; command not executed.'
        try:
            result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True,
                                    encoding='utf-8', errors='replace', timeout=remaining)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as exc:
            code = 124
            stdout = exc.stdout.decode('utf-8', 'replace') if isinstance(exc.stdout, bytes) else (exc.stdout or '')
            stderr = 'Compiler exceeded remaining total build allowance.\n'
        log = build_dir / ('call-' + str(len(calls) + 1) + '.log')
        log.write_text(stdout + '\n' + stderr, encoding='utf-8')
        calls.append({'argv': [str(a) for a in argv], 'cwd': str(cwd), 'return_code': code,
                      'elapsed_seconds': round(time.monotonic() - started, 3), 'log': str(log)})
        return code, stdout + '\n' + stderr

    version_code, version_text = invoke([compiler, '--version'])
    main_rel = candidate.relative_to(project).as_posix()
    latexmk = shutil.which('latexmk')
    problem = None
    if version_code != 0:
        problem = 'engine version probe failed'
    elif engine == 'tectonic':
        code, _ = invoke([compiler, '-X', 'compile', '--untrusted', '--keep-logs', '--keep-intermediates',
                          '--outdir', str(build_dir), main_rel])
        if code:
            problem = 'tectonic returned nonzero'
    elif latexmk:
        flag = {'pdflatex': '-pdf', 'xelatex': '-xelatex', 'lualatex': '-lualatex'}[engine]
        code, _ = invoke([latexmk, flag, '-interaction=nonstopmode', '-halt-on-error', '-file-line-error',
                          '-no-shell-escape', '-outdir=' + str(build_dir), main_rel])
        if code != 0:
            problem = 'latexmk returned nonzero'
    else:
        engine_args = [compiler, '-interaction=nonstopmode', '-halt-on-error', '-file-line-error',
                       '-no-shell-escape', '-output-directory=' + str(build_dir), main_rel]
        code, _ = invoke(engine_args)
        if code != 0:
            problem = 'first engine pass failed'
        job = candidate.stem
        if not problem:
            bcf, aux = build_dir / (job + '.bcf'), build_dir / (job + '.aux')
            if bcf.exists():
                tool = shutil.which('biber')
                if not tool:
                    problem = 'biber requested by .bcf but unavailable'
                else:
                    code, _ = invoke([tool, '--input-directory', str(build_dir), '--output-directory', str(build_dir), job])
                    if code:
                        problem = 'biber failed'
            elif aux.exists() and '\\bibdata' in aux.read_text('utf-8', errors='replace'):
                tool = shutil.which('bibtex')
                if not tool:
                    problem = 'bibtex requested by .aux but unavailable'
                else:
                    code, _ = invoke([tool, job], cwd=build_dir)
                    if code:
                        problem = 'bibtex failed'
        if not problem:
            for _ in range(2):
                code, _ = invoke(engine_args)
                if code:
                    problem = 'reference-convergence engine pass failed'
                    break
    pdf = build_dir / (candidate.stem + '.pdf')
    tex_log = build_dir / (candidate.stem + '.log')
    log_text = tex_log.read_text('utf-8', errors='replace') if tex_log.exists() else ''
    unresolved = re.findall(r'^.*(?:undefined references|undefined citations|(?:Reference|Citation) .+ undefined|Label\(s\) may have changed|Rerun to get cross-references right|Please.*(?:re.?run|rerun).*Biber|Missing character:|Fatal error occurred|Emergency stop).*$' , log_text, re.MULTILINE | re.IGNORECASE)
    warnings = re.findall(r'^.*(?:Overfull|Underfull|Warning:).*$' , log_text, re.MULTILINE)
    if not pdf.is_file() or pdf.stat().st_size == 0 or not pdf.read_bytes().startswith(b'%PDF-'):
        problem = problem or 'no fresh nonempty PDF produced'
    if unresolved:
        problem = problem or 'unresolved or fatal messages remain in final TeX log'
    if not tex_log.is_file() or not log_text.strip():
        problem = problem or 'final TeX log missing or empty; compilation cannot be verified'
    sources = [{'path': p.relative_to(project).as_posix(), 'sha256': digest(p)} for p in sorted(project.rglob('*'))
               if p.is_file() and p.suffix.lower() in ('.tex', '.bib', '.cls', '.sty') and not p.is_relative_to(out)]
    return {'status': 'build_failed' if problem else 'compiled_pending_visual_review', 'problem': problem,
            'project': str(project), 'main': main_rel, 'engine': engine, 'engine_version': version_text.splitlines()[:3],
            'calls': calls, 'build_directory': str(build_dir), 'pdf': str(pdf) if pdf.is_file() else None,
            'pdf_sha256': digest(pdf) if pdf.is_file() else None, 'sources': sources,
            'unresolved_messages': unresolved, 'layout_warnings': warnings,
            'visual_review': 'not performed by this helper', 'scientific_content_review': 'required separately'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project', required=True)
    p.add_argument('--main', required=True)
    p.add_argument('--engine', required=True, choices=['pdflatex', 'xelatex', 'lualatex', 'tectonic'])
    p.add_argument('--out', required=True)
    p.add_argument('--timeout', type=int, default=120)
    args = p.parse_args()
    try:
        if args.timeout <= 0:
            raise ValueError('timeout must be positive')
        result = build(args.project, args.main, args.engine, args.out, args.timeout)
        report = Path(args.out).resolve() / 'build-report.json'
        report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps({'status': result['status'], 'problem': result['problem'], 'report': str(report)}))
        return 1 if result['problem'] else 0
    except (OSError, ValueError, TypeError) as exc:
        print('build input/dependency failed: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
