# sandbox.run, runtime python, entry clean.py, argv: in/table.csv
# Reads a two-column CSV (name,value), validates it, and writes out/data.js for the page and
# out/layout.json for measure.layout, so drawn values and labels can be checked without a picture.
import csv, json, sys, os

rows = []
with open(sys.argv[1], newline="") as f:
    for name, value in csv.reader(f):
        try:
            rows.append({"name": name.strip(), "value": float(value)})
        except ValueError:
            continue                                   # header or bad row: skipped, counted below
assert 3 <= len(rows) <= 8, "this chart holds 3 to 8 bars; got %d" % len(rows)
assert all(r["value"] >= 0 for r in rows), "bars from a zero baseline need non-negative values"
assert all(len(r["name"]) <= 18 for r in rows), "labels over 18 characters will not fit left of the bars"

top = max(rows, key=lambda r: r["value"])
data = {"title": "Average rent by city, 2026", "unit": "USD a month", "source": "supplied table",
        "highlight": top["name"], "note": "%s is highest: %g" % (top["name"], top["value"]), "rows": rows}
os.makedirs("out", exist_ok=True)
with open("out/data.js", "w") as f:
    f.write("const DATA = %s;\n" % json.dumps(data))

# Layout of the final state (t = 12 s), mirroring index.html's geometry constants.
X0, X1, Y0, ROW, BAR = 420, 1680, 220, 110, 64
mx = max(r["value"] for r in rows)
order = sorted(range(len(rows)), key=lambda i: -rows[i]["value"])
els = [{"id": "title", "kind": "text", "text": data["title"], "font_px": 56, "box": [120, 80, 1500, 64], "color": "1F2937", "opacity": 1}]
for rank, i in enumerate(order):
    y = Y0 + ROW * rank
    w = (X1 - X0) * rows[i]["value"] / mx
    els.append({"id": "bar%d" % i, "kind": "box", "box": [X0, y, w, BAR], "color": "2563EB", "opacity": 1})
    els.append({"id": "name%d" % i, "kind": "text", "text": rows[i]["name"], "font_px": 32, "box": [96, y + 12, 300, 40], "color": "1F2937", "opacity": 1})
    els.append({"id": "val%d" % i, "kind": "text", "text": "%g" % rows[i]["value"], "font_px": 32, "box": [X0 + w + 16, y + 12, 160, 40], "color": "1F2937", "opacity": 1})
with open("out/layout.json", "w") as f:
    json.dump({"frames": [{"t": 12, "width": 1920, "height": 1080, "background": "F4F1EA", "elements": els}]}, f)
# unverified: value labels placed past the longest bar may cross the 5 % safe margin at x > 1824.
print("rows", len(rows), "max", mx)
