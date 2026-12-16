# sandbox.run, runtime python, entry validate.py, argv: in/records.csv
# Step 1 of every batch: refuse bad records before any render, and pick the worst cases to render first.
# Writes out/records.json (clean records), out/extremes.json (indices to test first), out/report.json.
import csv, json, sys, os

LIMITS = {"name": 28, "headline": 60, "price": 12}       # characters each slot can hold at its floor size
REQUIRED = ["name", "headline", "price", "photo"]

records, problems = [], []
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for n, row in enumerate(csv.DictReader(f), start=1):
        missing = [k for k in REQUIRED if not (row.get(k) or "").strip()]
        too_long = [k for k, lim in LIMITS.items() if len((row.get(k) or "").strip()) > lim]
        if missing or too_long:
            problems.append({"row": n, "missing": missing, "too_long": too_long})
            continue
        records.append({k: row[k].strip() for k in REQUIRED})

# Worst cases: longest of each text slot, shortest name, and the record with the most characters in all.
def idx(key, fn): return fn(range(len(records)), key=lambda i: len(records[i][key]))
extremes = []
if records:
    extremes = sorted({idx("name", max), idx("name", min), idx("headline", max), idx("price", max),
                       max(range(len(records)), key=lambda i: sum(len(v) for v in records[i].values()))})
os.makedirs("out", exist_ok=True)
json.dump(records, open("out/records.json", "w"), ensure_ascii=False)
json.dump(extremes, open("out/extremes.json", "w"))
json.dump({"accepted": len(records), "refused": len(problems), "problems": problems[:50]}, open("out/report.json", "w"))
print("accepted", len(records), "refused", len(problems), "extremes", extremes)
# A refused record is reported, never silently dropped: the person decides to fix or leave it out.
