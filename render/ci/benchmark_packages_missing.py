"""Lists the benchmark pages that have no example package, grouped by system (the engine the benchmark runs on)
and task family. Usage: python ci/benchmark_packages_missing.py [--json]. Reads docs/benchmarks/catalogue.json,
the pages beside it and the example folders of the skill render-box-benchmark-environments; writes nothing."""
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "docs/benchmarks"
EXAMPLES = ROOT / "skills/render-box-benchmark-environments/examples"


def rows() -> list[dict]:
    catalogue = {row["slug"]: row for row in json.loads((PAGES / "catalogue.json").read_text())["benchmarks"]}
    held = {path.name for path in EXAMPLES.iterdir() if (path / "env").is_dir()}
    out = []
    for page in sorted(PAGES.glob("*.md")):
        row = catalogue.get(page.stem, {})
        out.append({"slug": page.stem, "package": page.stem in held, "system": row.get("engine") or "unstated",
                    "family": row.get("family") or "unstated", "importance": row.get("importance") or "",
                    "verdict": row.get("verdict") or ""})
    return out


def main(argv: list[str]) -> int:
    table = rows()
    missing = [row for row in table if not row["package"]]
    if "--json" in argv:
        print(json.dumps({"pages": len(table), "with_package": len(table) - len(missing), "missing": missing}, indent=1))
        return 0
    print(f"{len(table)} pages, {len(table) - len(missing)} with a package, {len(missing)} without.")
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in missing:
        groups[(row["family"], row["system"])].append(row)
    family = None
    for (fam, system), members in sorted(groups.items()):
        if fam != family:
            family = fam
            print(f"\n## {fam}")
        names = ", ".join(row["slug"] + ("*" if row["importance"] == "major" else "") for row in members)
        print(f"- {system}: {names}")
    print("\n* marks a benchmark the catalogue calls major.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
