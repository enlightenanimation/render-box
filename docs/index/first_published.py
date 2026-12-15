"""Read the date each model, weights set, method, paper and toolkit was first published, from its primary source.

Writes ``graph-published.json`` beside this file: for every graph node of a dated type (model, method, paper, repo,
tool), every weights manifest (``weights:<name>``) and every weight the images bake in (``baked:<name>``), either
``{first_published, precision, basis, source}`` or ``{first_published: null, unknown: <reason>}``. Nothing is guessed:
the date is the first version of an arXiv paper, a GitHub repository's creation or release time, a Hugging Face
repository's first commit, a date the page itself declares, or the commit that first wrote one of our own method
pages. Tools are dated by the first release of their package (PyPI, npm), the creation of their source repository
(an apt package by its upstream's, named in ``published-read.json``), a file's own Last-Modified at its host (the
pinned copy's upload; an earlier copy may exist), a Zenodo or ModelScope record's own time, or a GitHub repository the
project page links to. Our own operations (``op:<name>``) take the commit that first named them in ``ops.py``; their
row of ``runs`` lists what each one runs, so a tool call shows those dates too. ``published-read.json`` holds what a
person read by hand: a corrected locator, a date read from a page (with its source), or an unknown with the sources
tried. Anything else stays unknown with its reason. ``--keep`` reuses dates already in the file (a re-run then asks
only for what is new or unknown). Network: arXiv, GitHub (the ``gh`` command's sign-in), Hugging Face, the pages.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime
import importlib
import importlib.util
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
OUT = HERE / "graph-published.json"
READ = HERE / "published-read.json"
DATED = ("model", "method", "paper", "repo", "tool", "op")
FILE_EXT = re.compile(r"\.(?:pth|pt|ckpt|task|zip|onnx|bin|tar|gz|tgz|xz|bz2|deb|whl|safetensors|npz|h5|tflite|sofa)(?:\?|$)", re.I)
PAGE_DATE = (r'property="article:published_time"\s+content="(\d{4}-\d\d-\d\d)',
             r'content="(\d{4}-\d\d-\d\d)[^"]*"\s+property="article:published_time"',
             r'"datePublished"\s*:\s*"(\d{4}-\d\d-\d\d)', r'itemprop="datePublished"[^>]*content="(\d{4}-\d\d-\d\d)',
             r'name="(?:citation_publication_date|citation_date|publish-date)"\s+content="(\d{4}[-/]\d\d[-/]\d\d)')


def unknown(reason: str) -> dict:
    return {"first_published": None, "unknown": reason}


def dated(day: str, basis: str, source: str, precision: str = "day") -> dict:
    return {"first_published": day, "precision": precision, "basis": basis, "source": source}


def get(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "render-box-first-published/1"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")


def key(loc: str) -> tuple[str, str]:
    """Which primary source answers for ``loc``."""
    loc = loc.strip().removeprefix("git+")
    if m := re.match(r"pypi:([A-Za-z0-9_.\-\[\]]+)", loc):
        return "pypi", re.sub(r"\[.*?\]", "", m[1])
    if m := re.match(r"npm:(@?[^@\s]+)", loc):
        return "npm", m[1]
    if m := re.match(r"gh:([^/\s]+/[^/\s]+)$", loc):
        return "gh", m[1]
    if m := re.match(r"https?://zenodo\.org/records?/(\d+)", loc):
        return "zenodo", m[1]
    if m := re.match(r"https?://(?:www\.)?modelscope\.(?:cn|ai)/models/([^/?#]+/[^/?#]+)", loc):
        return "modelscope", m[1]
    if m := re.match(r"(?i)^(?:https?://(?:www\.)?arxiv\.org/(?:abs|pdf|html)/|arxiv:|https?://huggingface\.co/papers/)"
                     r"(\d{4}\.\d{4,5})", loc):
        return "arxiv", m[1]
    if m := re.match(r"https?://github\.com/([^/?#]+)/([^/?#]+)/releases/download/([^/]+)/([^/?#\s]+)", loc):
        return "tag", f"{m[1]}/{m[2]}@{m[3]}/{urllib.parse.unquote(m[4])}"
    if m := re.match(r"https?://huggingface\.co/(?!papers/|datasets/|spaces/|docs/|blog/)([^/?#]+/[^/?#]+)", loc):
        return "hf", m[1]
    if m := re.match(r"https?://(?:github\.com|raw\.githubusercontent\.com)/([^/?#]+)/([^/?#]+)", loc):
        return "gh", f"{m[1]}/{re.sub(r'[.]git$', '', m[2])}"
    if re.match(r"docs/[\w./-]+\.md#", loc):
        return "own", loc
    if re.match(r"https?://", loc) and FILE_EXT.search(loc):
        return "file", loc
    if re.match(r"https?://", loc):
        return "page", loc
    return "none", loc


def subject_key(subject: str, loc: str) -> tuple[str, str]:
    """A weight's release file is dated by its own upload; a tool or repository by its repository's creation (a
    release file there is one version of the tool, not its first publication)."""
    if not loc:
        return "none", ""
    kind, value = key(loc)
    if kind == "tag" and subject.startswith(("tool:", "repo:")):
        return "gh", value.split("@", 1)[0]
    if kind == "gh" and "@" in value:
        return "gh", value.split("@", 1)[0]
    if kind == "page" and subject.startswith("tool:"):
        return "toolpage", f"{subject.split(':', 1)[1]} {value}"
    return kind, value


def from_hf(repo: str) -> dict:
    try:
        commits, page = [], 0
        while page < 40:
            got = json.loads(get(f"https://huggingface.co/api/models/{repo}/commits/main?p={page}"))
            commits += got
            if len(got) < 50:
                break
            page += 1
        if commits:
            return dated(min(c["date"] for c in commits)[:10], "first commit of the model repository",
                         f"https://huggingface.co/{repo}/commits/main")
        return unknown("the model repository shows no commit")
    except urllib.error.HTTPError:
        try:
            made = (json.loads(get(f"https://huggingface.co/api/models/{repo}")).get("createdAt") or "")[:10]
        except urllib.error.HTTPError as e:
            return unknown(f"the model repository answers HTTP {e.code} (not found or private at this locator)")
        if made and made != "2022-03-02":  # Hugging Face stamped every older repository with this day
            return dated(made, "model repository created (its commit history is gated)",
                         f"https://huggingface.co/api/models/{repo}")
        return unknown("commit history gated and no creation time stated")


def from_arxiv(ids: list[str]) -> dict[str, dict]:
    found = {}
    for i in range(0, len(ids), 50):
        text = get("https://export.arxiv.org/api/query?max_results=60&id_list=" + ",".join(ids[i:i + 50]), 60)
        for entry in text.split("<entry>")[1:]:
            ident, when = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", entry), re.search(r"<published>([^<]+)", entry)
            if ident and when:
                found[ident[1]] = dated(when[1][:10], "first version of the paper", f"https://arxiv.org/abs/{ident[1]}v1")
        time.sleep(3)
    return {i: found.get(i, unknown("arXiv returned no entry for this identifier")) for i in ids}


def from_github(repos: list[str]) -> dict[str, dict]:
    found = {}
    for i in range(0, len(repos), 80):
        part = repos[i:i + 80]
        query = "query{" + " ".join(f"r{j}: repository(owner:{json.dumps(r.split('/')[0])},name:{json.dumps(r.split('/')[1])})"
                                    "{nameWithOwner createdAt isFork}" for j, r in enumerate(part)) + "}"
        out = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query], capture_output=True, text=True).stdout
        data = (json.loads(out or "{}").get("data") or {})
        for j, repo in enumerate(part):
            row = data.get(f"r{j}")
            found[repo] = dated(row["createdAt"][:10], "repository created on GitHub" + (" (a fork)" if row["isFork"] else ""),
                                "https://api.github.com/repos/" + row["nameWithOwner"]) if row \
                else unknown("the repository is not found on GitHub")
    return found


def from_release(spec: str) -> dict:
    """The file's own upload time: an old release may gain a newer file later."""
    repo, rest = spec.split("@", 1)
    tag, name = rest.split("/", 1)
    out = subprocess.run(["gh", "api", f"repos/{repo}/releases/tags/{tag}"], capture_output=True, text=True).stdout
    try:
        row = json.loads(out)
        asset = next(a for a in row["assets"] if a["name"] == name)
        return dated(asset["created_at"][:10], f"file uploaded to release {tag}", row["html_url"])
    except (ValueError, KeyError, TypeError, StopIteration):
        return unknown(f"the file {name} of release {tag} of {repo} is not readable")


def from_page(url: str) -> dict:
    if m := re.match(r"https://www\.reddit\.com/r/\w+/comments/(\w+)", url):
        try:
            post = json.loads(get(f"https://www.reddit.com/comments/{m[1]}.json"))[0]["data"]["children"][0]["data"]
            day = datetime.datetime.fromtimestamp(post["created_utc"], datetime.timezone.utc).strftime("%Y-%m-%d")
            return dated(day, "post time", url)
        except Exception as e:  # noqa: BLE001 - any failure leaves the date unknown, with its kind
            return unknown(f"the post did not load ({type(e).__name__})")
    try:
        text = get(url)
    except Exception as e:  # noqa: BLE001
        return unknown(f"the page did not load ({type(e).__name__})")
    for pattern in PAGE_DATE:
        if m := re.search(pattern, text):
            return dated(m[1].replace("/", "-"), "publication date the page declares", url)
    return unknown("the page declares no machine-readable publication date")


def from_pypi(name: str) -> dict:
    """The package's first upload to PyPI (the earliest file of any release)."""
    try:
        data = json.loads(get(f"https://pypi.org/pypi/{name}/json"))
    except Exception as e:  # noqa: BLE001
        return unknown(f"PyPI does not answer for {name} ({type(e).__name__})")
    times = [f["upload_time_iso_8601"] for files in data.get("releases", {}).values() for f in files
             if f.get("upload_time_iso_8601")]
    return dated(min(times)[:10], "first file uploaded to PyPI", f"https://pypi.org/project/{name}/#history") if times \
        else unknown("PyPI lists no uploaded file for it")


def from_npm(name: str) -> dict:
    try:
        made = json.loads(get(f"https://registry.npmjs.org/{urllib.parse.quote(name, safe='@')}"))["time"]["created"]
        return dated(made[:10], "package created on npm", f"https://www.npmjs.com/package/{name}?activeTab=versions")
    except Exception as e:  # noqa: BLE001
        return unknown(f"npm does not answer for {name} ({type(e).__name__})")


def from_file(url: str) -> dict:
    """A pinned file's own Last-Modified at its host: when this copy was uploaded (an earlier copy may exist)."""
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "render-box-first-published/1"})
        stamp = urllib.request.urlopen(req, timeout=30).headers.get("Last-Modified")
    except Exception as e:  # noqa: BLE001
        return unknown(f"the file did not answer ({type(e).__name__})")
    if not stamp:
        return unknown("the file's host states no Last-Modified time")
    day = datetime.datetime.strptime(stamp, "%a, %d %b %Y %H:%M:%S %Z").strftime("%Y-%m-%d")
    return dated(day, "the pinned file's Last-Modified at its host (an earlier copy may exist)", url)


def from_zenodo(record: str) -> dict:
    try:
        meta = json.loads(get(f"https://zenodo.org/api/records/{record}"))["metadata"]
        return dated(meta["publication_date"][:10], "publication date of the Zenodo record",
                     f"https://zenodo.org/records/{record}")
    except Exception as e:  # noqa: BLE001
        return unknown(f"the Zenodo record did not answer ({type(e).__name__})")


def from_modelscope(repo: str) -> dict:
    try:
        made = json.loads(get(f"https://modelscope.ai/api/v1/models/{repo}"))["Data"]["CreatedTime"]
        day = datetime.datetime.fromtimestamp(int(made), datetime.timezone.utc).strftime("%Y-%m-%d")
        return dated(day, "model repository created on ModelScope", f"https://modelscope.ai/models/{repo}")
    except Exception as e:  # noqa: BLE001
        return unknown(f"the ModelScope record did not answer ({type(e).__name__})")


def from_toolpage(spec: str) -> dict:
    """A tool's project page: the date it declares, else the creation of the GitHub repository it links to whose
    name holds the tool's name."""
    name, url = spec.split(" ", 1)
    row = from_page(url)
    if row["first_published"] or "did not load" in row.get("unknown", ""):
        return row
    want = re.sub(r"[^a-z0-9]", "", name.lower())
    try:
        links = re.findall(r"github\.com/([\w.-]+)/([\w.-]+)", get(url))
    except Exception:  # noqa: BLE001
        links = []
    repo = next((f"{o}/{r.removesuffix('.git')}" for o, r in links
                 if want and want in re.sub(r"[^a-z0-9]", "", (o + r).lower())), None)
    if not repo:
        return unknown("the page declares no date and links no repository of this name")
    got = from_github([repo])[repo]
    if got["first_published"]:
        got["basis"] = f"repository the project page links to, created on GitHub ({url})"
    return got


#: The file whose history names our open operations (the film steps are the film side's, not dated here).
OP_FILES = (ENGINE / "ops.py",)


def op_dates(names: list[str]) -> dict[str, dict]:
    """Each of our operations by the first commit whose ``ops.py`` names it (one pass over its history)."""
    found: dict[str, dict] = {}
    wanted = set(names)
    for path in OP_FILES:
        log = subprocess.run(["git", "log", "--follow", "--format=%x00%as %h", "-p", "-U0", "--", path.name],
                             capture_output=True, text=True, cwd=path.parent).stdout
        for commit in reversed(log.split("\0")[1:]):  # --follow cannot run --reverse: walk the oldest commit first
            head, _, diff = commit.partition("\n")
            day, sha = head.split(" ", 1)
            added = "\n".join(ln for ln in diff.splitlines() if ln.startswith("+"))
            for name in set(re.findall(r'"([\w.]+)"', added)) & wanted:
                if name not in found or day < found[name]["first_published"]:
                    found[name] = dated(day, f"first commit of this line whose {path.name} names this operation",
                                        f"git commit {sha} (execution/video/render/{path.relative_to(ENGINE).as_posix()})")
    return {n: found.get(n) or unknown("no commit of ops.py names it") for n in names}


def op_runs(graph: dict) -> dict[str, list[str]]:
    """What each operation runs: the tools its row names (graph ``uses`` edges), the weights sets that declare it,
    and the models of each group that names it."""
    runs: dict[str, set[str]] = {}
    for e in graph["edges"]:
        if e["type"] == "uses" and e["from"].startswith("op:") and e["to"].split(":")[0] in ("tool", "model"):
            runs.setdefault(e["from"], set()).add(e["to"])
    for f in sorted((ENGINE / "images/weights").glob("*.json")):
        for op in json.loads(f.read_text(encoding="utf-8")).get("operations", []):
            runs.setdefault(f"op:{op}", set()).add(f"weights:{f.stem}")
    groups = json.loads((HERE / "model-groups.json").read_text(encoding="utf-8")).get("groups", [])
    for g in groups:
        for op in g.get("ops", []):
            runs.setdefault(f"op:{op}", set()).add(g["default"])
    return {k: sorted(v) for k, v in sorted(runs.items())}


def from_own(loc: str) -> dict:
    path, anchor = loc.split("#", 1)
    lines = (ENGINE / path).read_text(encoding="utf-8").splitlines() if (ENGINE / path).is_file() else []
    slug = lambda h: re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")  # noqa: E731
    heads = [ln for ln in lines if ln.startswith("#") and slug(ln.lstrip("#").strip()) == anchor]
    if not heads:
        return unknown("our own method page no longer has this section")
    days = subprocess.run(["git", "log", "--format=%as", "--reverse", "-S", heads[0], "--", path],
                          capture_output=True, text=True, cwd=ENGINE).stdout.split()
    return dated(days[0], "first written in this engine's method pages", loc) if days \
        else unknown("the section is not yet committed")


def read_by_hand() -> dict[str, dict]:
    """``published-read.json``: per subject, a corrected ``locator``, a date read from a page, or an unknown with
    the sources ``tried``."""
    return json.loads(READ.read_text(encoding="utf-8"))["subjects"] if READ.is_file() else {}


def subjects() -> dict[str, str]:
    """Every dated subject and its locator ('' when none is recorded); an operation's is ``op``."""
    graph = json.loads((ENGINE / "docs/graph/graph.json").read_text(encoding="utf-8"))
    out = {n["id"]: ("op" if n["type"] == "op" else n.get("locator") or "") for n in graph["nodes"] if n["type"] in DATED}
    for f in sorted((ENGINE / "images/weights").glob("*.json")):
        urls = [x.get("url", "") for x in json.loads(f.read_text(encoding="utf-8")).get("files", [])]
        out[f"weights:{f.stem}"] = next((u for u in urls if u), "")
    for row in json.loads((ENGINE / "images/MANIFEST.json").read_text(encoding="utf-8"))["weights"]:
        out[f"baked:{row['name']}"] = row.get("source") or ""
    # Every open row, also the join rows the graph omits: the engine as a private package rooted at its own folder,
    # as build_index.py loads it, the same in Studio and in the public export.
    import types
    if "_render_dates_engine" not in sys.modules:
        sys.modules["_render_dates_engine"] = types.ModuleType("_render_dates_engine")
        sys.modules["_render_dates_engine"].__path__ = [str(ENGINE)]
    ops = importlib.import_module("_render_dates_engine.ops")
    out.update({f"op:{name}": "op" for name in ops.OPS})
    for subject, row in read_by_hand().items():
        if subject in out and row.get("locator"):
            out[subject] = row["locator"]
    return out


PAGE = ENGINE / "docs/ml-models.md"
START, END = "<!-- newest-first: start (written by docs/index/first_published.py) -->", "<!-- newest-first: end -->"
RULE = ("Always try the newer model. Every model, weights set, method, paper and toolkit carries the date it was first "
        "published, read from its primary source; tool calls show it beside each choice, and alternatives are listed "
        "newest first. Take the newest that meets the licence rule (open licences only) and the size rule (a file of "
        "1 GB or less and a warm call under 30 s on the GPU, or weights pulled on demand for the larger lanes). Keep an "
        "older one only for an advantage its entry names in `older_wins_when`: a vertical task, a measured quality "
        "edge, size or speed. An unknown date stays unknown, with its reason.")


def page_block(dates: dict[str, dict]) -> str:
    """The section of ``docs/ml-models.md`` that lists the engine's models newest first, with the rule."""
    manifest = json.loads((ENGINE / "images/MANIFEST.json").read_text(encoding="utf-8"))["weights"]
    licence = {f"baked:{r['name']}": r.get("spdx", "") for r in manifest}
    for f in sorted((ENGINE / "images/weights").glob("*.json")):
        licence[f"weights:{f.stem}"] = json.loads(f.read_text(encoding="utf-8")).get("licence", "")
    rows = sorted(((dates.get(k) or {}).get("first_published") or "", k) for k in licence)
    spec = importlib.util.spec_from_file_location("render_published", ENGINE / "published.py")
    published = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(published)
    lines = [START, "", "## Models by first publication, newest first", "", RULE, "",
             "Baked models ride in the images; weights sets are pulled on demand from the store "
             "([weights on demand](weights-on-demand.md)). Groups of models that do the same job, with the newer "
             "candidates under trial, are in `docs/index/model-groups.json`; every newer model the index holds for a job, with its "
             "decision (trial, keep or reject) and reason, is in `docs/index/model-candidates.json`.", "",
             "Each line says what the model is best for, what it is not for and what to use instead, with evidence in "
             "`docs/index/model-boundaries.json` (left out where none was found).", "",
             "| Model | Where | Licence | First published | Source | Boundaries |", "| --- | --- | --- | --- | --- | --- |"]
    for day, k in sorted(rows, key=lambda r: (r[0] != "", r[0]), reverse=True):
        row = dates.get(k) or {}
        where = "baked into the image" if k.startswith("baked:") else "weights on demand"
        when = f"published {day}" if day else f"unknown: {row.get('unknown', 'not yet read')}"
        src = f"[source]({row['source']})" if row.get("source") else ""
        bounds = published.line(k).split(". ", 1)[1] if ". " in published.line(k) else ""
        lines.append(f"| {k.split(':', 1)[1]} | {where} | {licence[k]} | {when} | {src} | {bounds} |")
    return "\n".join([*lines, "", END])


def write_page(dates: dict[str, dict]) -> None:
    text = PAGE.read_text(encoding="utf-8")
    block = page_block(dates)
    if START in text:
        text = text[:text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        text = text.rstrip("\n") + "\n\n" + block + "\n"
    PAGE.write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--keep", action="store_true", help="reuse dates already in the file; ask only for the rest")
    ap.add_argument("--page", action="store_true", help="only rewrite the dated section of docs/ml-models.md")
    args = ap.parse_args(argv)
    if args.page:
        write_page(json.loads(OUT.read_text(encoding="utf-8"))["dates"])
        return 0
    old = json.loads(OUT.read_text(encoding="utf-8")).get("dates", {}) if args.keep and OUT.is_file() else {}
    wanted = subjects()
    hand = read_by_hand()
    keys = {s: ("op", s[3:]) if loc == "op" else subject_key(s, loc) for s, loc in wanted.items()}
    todo = {k for s, k in keys.items() if not (old.get(s) or {}).get("first_published")}
    answers: dict[tuple[str, str], dict] = {}
    answers.update({("arxiv", i): v for i, v in from_arxiv(sorted(v for t, v in todo if t == "arxiv")).items()})
    answers.update({("gh", r): v for r, v in from_github(sorted(v for t, v in todo if t == "gh")).items()})
    answers.update({("op", n): v for n, v in op_dates(sorted(v for t, v in todo if t == "op")).items()})
    fetch = {"hf": from_hf, "tag": from_release, "page": from_page, "own": from_own, "pypi": from_pypi,
             "npm": from_npm, "file": from_file, "zenodo": from_zenodo, "modelscope": from_modelscope,
             "toolpage": from_toolpage}
    with cf.ThreadPoolExecutor(8) as pool:
        jobs = {k: pool.submit(fetch[k[0]], k[1]) for k in todo if k[0] in fetch}
        answers.update({k: job.result() for k, job in jobs.items()})
    dates = {}
    for s in sorted(wanted):
        k, read = keys[s], hand.get(s) or {}
        if read.get("first_published"):
            dates[s] = dated(read["first_published"], read["basis"], read["source"], read.get("precision", "day"))
        elif (old.get(s) or {}).get("first_published"):
            dates[s] = old[s]
        else:
            dates[s] = answers.get(k) or unknown("no locator is recorded for it")
            if not dates[s]["first_published"] and read.get("unknown"):
                dates[s] = {**unknown(read["unknown"]), "tried": read.get("tried", [])}
    graph = json.loads((ENGINE / "docs/graph/graph.json").read_text(encoding="utf-8"))
    OUT.write_text(json.dumps({"about": __doc__.splitlines()[0], "read": datetime.date.today().isoformat(),
                               "dates": dates, "runs": op_runs(graph)}, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    write_page(dates)
    known = sum(1 for v in dates.values() if v["first_published"])
    print(f"first_published: {known} dated, {len(dates) - known} unknown, of {len(dates)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
