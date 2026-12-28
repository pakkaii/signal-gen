"""Checks the local table of barrels: months add up to the printed quarter; each number stands in the note's own text layer (where it has one). Prints no barrel count."""
import csv, pathlib, re, sys
F = sys.argv[1]; bad = 0
for r in csv.DictReader(open(F, encoding="utf8")):
    m = [r["m1"], r["m2"], r["m3"]]
    gap = abs(sum(float(x) for x in m) - float(r["sold"])) if all(m) and r["sold"] else 0
    miss, layer = [], False
    if "release" not in r["source"]:
        t = ""
        for s in r["source"].split(";"):
            p = pathlib.Path(f"data/notes/{s}.txt"); t += p.read_text(encoding="utf8", errors="replace") if p.exists() else ""
        layer = len(re.sub(r"\s", "", t)) > 300; flat = re.sub(r"[ .,]", "", t)
        if layer: miss = [k for k in ("m1", "m2", "m3", "sold", "sold_final") if r[k] not in ("", "0") and r[k] not in flat]
    if gap > 5 or miss: bad += 1
    print(r["quarter"], r["kind"], r["printed"], "months - total gap", round(gap), "| text layer" if layer else "| no text layer, read by eye", "| not found in text: " + ",".join(miss) if miss else "")
print("rows to look at:", bad)
