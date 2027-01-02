"""Compares the table with the sentences of the same paper (million tonnes sold; coal sales income). Prints agreements, no amounts."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent / "data"
ok = [0, 0, 0]; no = []
for r in csv.DictReader(open(H / "tables.csv", encoding="utf-8")):
    if r["column"] != "cur": continue
    n = f"{r['year']}Q{r['quarter']}"
    t = re.sub(r"\s+", "", (H / f"docs/report_{n}.pdf.txt").read_text(encoding="utf-8"))
    tot, inc, own = (float(r["own_t"]) + float(r["tr_t"])) / 1000, (float(r["own_inc"]) + float(r["tr_inc"])) / 1000, float(r["own_t"]) / 1000
    a = {float(x) for x in re.findall(r"(\d+\.\d+)milliont", t)}
    b = {float(x) for x in re.findall(r"RMB(\d+\.\d+)billion", t)} | {float(x.replace(",", "")) / 1000 for x in re.findall(r"RMB([\d,]+(?:\.\d+)?)million", t)}
    for k, (v, S, e) in enumerate(((tot, a, .011), (own, a, .011), (inc, b, .0011))):
        if any(abs(v - x) <= e for x in S): ok[k] += 1
        else: no.append((n, ["all tonnes", "own tonnes", "income"][k]))
print("found again in the text, of 47: all tonnes", ok[0], "own tonnes", ok[1], "income", ok[2]); print("not found:", no)
