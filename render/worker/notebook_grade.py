"""``notebook.grade``: runs lab submissions (Jupyter notebooks or Python files) and grades them with the call's tests.
Each submission's code cells run in order, top to bottom, in a fresh interpreter with a time limit; then every
``test_*`` function of the tests file runs against what the submission defined (the tests read it as ``sub``, for
example ``sub.solve(3)``). Every test is reported pass or fail with its assertion message, so a wrong answer is named.
``must_pass`` names the submissions that must pass (the solution), ``must_fail`` those that must fail (the starter,
known wrong answers);
the verdict is whether each did. With ``lab_page`` the first submission and the tests are also written as one HTML
page that runs them in the reader's browser with Pyodide (numpy-only cells; cells that need MuJoCo or another
native package run here, not there). Standard library only; the submissions run in this machine's graphics Python."""
from __future__ import annotations

import html
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
SUBMISSIONS_MAX, TIMEOUT_MAX = 16, 600
PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js"

RUNNER = r'''
import json, sys, time, traceback, types
code, tests, out = open(sys.argv[1]).read(), open(sys.argv[2]).read(), sys.argv[3]
result = {"ran": False, "error": None, "tests": []}
ns = {"__name__": "__submission__"}
try:
    exec(compile(code, "submission", "exec"), ns)
    result["ran"] = True
except BaseException as error:
    result["error"] = "".join(traceback.format_exception_only(type(error), error)).strip()[-500:]
sub = types.SimpleNamespace(**{k: v for k, v in ns.items() if not k.startswith("__")})
env = {"__name__": "__tests__", "sub": sub}
try:
    exec(compile(tests, "tests", "exec"), env)
except BaseException as error:
    result["tests_error"] = "".join(traceback.format_exception_only(type(error), error)).strip()[-500:]
for name in sorted(k for k, v in env.items() if k.startswith("test_") and callable(v)):
    start = time.perf_counter()
    try:
        env[name]()
        row = {"name": name, "ok": True}
    except AssertionError as error:
        row = {"name": name, "ok": False, "message": str(error)[:300] or "assertion failed"}
    except BaseException as error:
        row = {"name": name, "ok": False, "message": "".join(traceback.format_exception_only(type(error), error)).strip()[-300:]}
    row["seconds"] = round(time.perf_counter() - start, 4)
    result["tests"].append(row)
open(out, "w").write(json.dumps(result))
'''


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The submissions gave no result worth using."""


def code_of(path: str) -> tuple[str, dict[str, int]]:
    """The submission's code and counts: a notebook's code cells in order (IPython magics and shell lines dropped and
    counted), or a Python file as it is."""
    text = Path(path).read_text()
    if not path.lower().endswith(".ipynb"):
        return text, {"cells": 1, "magics_dropped": 0}
    try:
        book = json.loads(text)
    except ValueError as error:
        raise Refusal(f"{path} is not a notebook (JSON): {error}") from None
    cells = [c for c in book.get("cells", []) if c.get("cell_type") == "code"]
    lines, dropped = [], 0
    for cell in cells:
        source = cell.get("source", "")
        for line in (source if isinstance(source, list) else source.splitlines(keepends=True)):
            if line.lstrip().startswith(("%", "!")):
                dropped += 1
                continue
            lines.append(line if line.endswith("\n") else line + "\n")
        lines.append("\n")
    return "".join(lines), {"cells": len(cells), "magics_dropped": dropped}


def _lab_page(name: str, code: str, tests: str) -> str:
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{html.escape(name)}</title>
<script src="{PYODIDE}"></script>
<style>body{{font-family:system-ui,sans-serif;max-width:52rem;margin:2rem auto}}textarea{{width:100%;height:22rem;font-family:monospace}}pre{{background:#f4f4f4;padding:.6rem}}</style>
</head><body>
<h1>{html.escape(name)}</h1>
<p>Edit the code, then press Run tests. The tests run in your browser with Pyodide.</p>
<textarea id="code">{html.escape(code)}</textarea>
<p><button id="run">Run tests</button></p>
<pre id="out">Loading Python...</pre>
<script id="tests" type="text/plain">{html.escape(tests)}</script>
<script>
const runner = {json.dumps(RUNNER)};
let py = null;
loadPyodide().then(async p => {{ py = p; await py.loadPackage("numpy").catch(() => null); document.getElementById("out").textContent = "Ready."; }});
document.getElementById("run").onclick = async () => {{
  if (!py) return;
  py.FS.writeFile("sub.py", document.getElementById("code").value);
  py.FS.writeFile("tests.py", document.getElementById("tests").textContent.replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&quot;/g,'"').replace(/&#x27;/g,"'").replace(/&amp;/g,"&"));
  py.globals.set("argv", py.toPy(["runner", "sub.py", "tests.py", "result.json"]));
  await py.runPythonAsync("import sys; sys.argv = list(argv)\\n" + runner);
  const r = JSON.parse(py.FS.readFile("result.json", {{encoding: "utf8"}}));
  document.getElementById("out").textContent = (r.error ? "Code error: " + r.error + "\\n" : "") +
    r.tests.map(t => (t.ok ? "pass  " : "FAIL  ") + t.name + (t.message ? ": " + t.message : "")).join("\\n");
}};
</script></body></html>
"""


def grade(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"tests", "submissions", "must_pass", "must_fail", "timeout", "lab_page"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    submissions = [str(s) for s in params.get("submissions") or []]
    if not 1 <= len(submissions) <= SUBMISSIONS_MAX or len(set(submissions)) != len(submissions):
        raise Refusal(f"params.submissions lists 1 to {SUBMISSIONS_MAX} notebooks or Python files, each once")
    if any(not s.lower().endswith((".ipynb", ".py")) for s in submissions):
        raise Refusal("params.submissions are .ipynb or .py files")
    tests_path = str(params["tests"])
    if not tests_path.lower().endswith(".py"):
        raise Refusal("params.tests is a .py file of test_ functions")
    tests = Path(tests_path).read_text()
    if "def test_" not in tests:
        raise Refusal("the tests file defines no test_ function")
    expect = {**{s: "pass" for s in params.get("must_pass") or []}, **{s: "fail" for s in params.get("must_fail") or []}}
    if any(s not in submissions for s in expect) or set(params.get("must_pass") or []) & set(params.get("must_fail") or []):
        raise Refusal("params.must_pass and params.must_fail name submissions, none in both")
    timeout = int(params.get("timeout", 120))
    if not 1 <= timeout <= TIMEOUT_MAX:
        raise Refusal(f"params.timeout is 1 to {TIMEOUT_MAX} seconds a submission")
    rows = []
    with tempfile.TemporaryDirectory(prefix="grade-") as scratch:
        work = Path(scratch)
        (work / "runner.py").write_text(RUNNER)
        (work / "tests.py").write_text(tests)
        for index, name in enumerate(submissions):
            code, counts = code_of(name)
            (work / f"sub{index}.py").write_text(code)
            result_path = work / f"result{index}.json"
            try:
                done = subprocess.run([sys.executable, "-I", str(work / "runner.py"), str(work / f"sub{index}.py"),
                                       str(work / "tests.py"), str(result_path)], cwd=Path.cwd(), capture_output=True,
                                      text=True, timeout=timeout, check=False)
                result = json.loads(result_path.read_text()) if result_path.is_file() else \
                    {"ran": False, "error": f"the interpreter stopped: {(done.stderr or '')[-300:]}", "tests": []}
            except subprocess.TimeoutExpired:
                result = {"ran": False, "error": f"stopped at the {timeout} s limit", "tests": []}
            passed = sum(1 for t in result["tests"] if t["ok"])
            outcome = "pass" if result["ran"] and result["tests"] and passed == len(result["tests"]) else "fail"
            row = {"submission": name, **counts, **result, "passed": passed, "total": len(result["tests"]),
                   "outcome": outcome, "wrong": [t["name"] for t in result["tests"] if not t["ok"]]}
            if name in expect:
                row["expected"], row["as_expected"] = expect[name], expect[name] == outcome
            rows.append(row)
    if all(not r["tests"] for r in rows) and all(r.get("tests_error") for r in rows):
        raise Failure(f"the tests file did not load: {rows[0]['tests_error']}")
    OUT.mkdir(parents=True, exist_ok=True)
    held = [r["as_expected"] for r in rows if "as_expected" in r]
    report = {"op": "notebook.grade", "submissions": rows, "expectations": len(held),
              "verdict": ("pass" if all(held) else "fail") if held else "graded"}
    if params.get("lab_page"):
        code, _ = code_of(submissions[0])
        (OUT / "lab.html").write_text(_lab_page(Path(submissions[0]).stem, code, tests))
        report["lab_page"] = "out/lab.html"
    (OUT / "grade.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"verdict": report["verdict"], "submissions": len(rows),
            "scores": {r["submission"]: f"{r['passed']}/{r['total']}" for r in rows}}
