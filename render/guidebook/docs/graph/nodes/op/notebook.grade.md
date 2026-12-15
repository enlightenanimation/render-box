# notebook.grade

Render Box operation · `op:notebook.grade`

Runs lab submissions and grades them: the notebook runner and autograder of a course lab.

- Source: ops.py (OPS['notebook.grade'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: notebook.grade, 笔记本作业评分

## Guidance

Runs lab submissions and grades them: the notebook runner and autograder of a course lab. submissions lists 1 to 16 Jupyter notebooks (.ipynb) or Python files; each runs top to bottom in a fresh graphics Python (numpy, scipy and the image's simulation packages) with a time limit of timeout seconds (default 120); IPython magics and shell lines are dropped and counted. tests is a Python file of test_ functions that read what the submission defined as sub (sub.solve(3)); each is reported pass or fail with its assertion message, so a wrong answer is named. must_pass names the submissions that must pass every test (the solution), must_fail those that must fail one (the starter, known wrong answers); verdict is pass when each did, graded when neither is given. lab_page true also writes out/lab.html: the first submission and the tests on one page that runs them in the reader's browser with Pyodide (numpy cells; cells that need a native simulator run only here). out/grade.json gives, per submission, cells, whether it ran, its error, every test, the score and the wrong tests. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for running and grading lab notebooks. Not for running one script: use sandbox.run.

## Choice

- Best for: running and grading lab notebooks
- Not for: running one script
- Instead: `sandbox.run`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: submissions lists 1 to 16 Jupyter notebooks (; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['notebook.grade'] guidance
- Evidence (costs, estimate): design estimate, not a live call: each submission runs once in its own Python
- Evidence (limits, row): ops.py OPS['notebook.grade'] params and guidance
- Evidence (instead, row): ops.py OPS['sandbox.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [HTML](../format/html.md) (`format:html`): ops.py row notebook.grade: writes out/lab.html
- uses [JSON](../format/json.md) (`format:json`): ops.py row notebook.grade: writes out/grade.json
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row notebook.grade: its guidance names numpy
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row notebook.grade: its guidance names scipy

## Linked from

- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [The Jupyter Notebook Format (nbformat 4)](https://nbformat.readthedocs.io/en/latest/format_description.html) · Reviewed 2026-12-14 · notebook.grade reads a notebook's cells list and runs the source of each code cell in order.
  **Limit** · Only code cells are run, top to bottom; outputs saved in the notebook are not compared, and IPython magics are dropped.
- [Pyodide: getting started](https://pyodide.org/en/stable/usage/quickstart.html) · Reviewed 2026-12-14 · notebook.grade's lab page loads Pyodide from its CDN and runs the starter and the tests in the reader's browser.
  **Limit** · Pyodide runs pure Python and its packaged libraries such as numpy; native simulators like MuJoCo do not load in the browser page.
