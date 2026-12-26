"""Reads the segment's quarterly revenue from the saved reports (pdftotext -table). A block is kept only where Malaysia + UK + US = subtotal,
for this quarter and for the same quarter a year before. Writes data/raw_hits.csv."""
import re, subprocess, pathlib, csv, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; OUT = []
NUM = re.compile(r"(?<![\w.,'#])(\(?-?\d{1,3}(?:,\d{3})*\.\d\)?)\d?(?![\d%])")
def nums(l): return [float(re.sub(r"[(),-]", "", x)) * (-1 if x[0] in "(-" else 1) for x in NUM.findall(l)]
for f in sorted((H / "data" / "reports").glob("r20*.pdf")):
    L = [l for l in subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace").splitlines() if l.strip()]
    for i, l in enumerate(L):
        if not re.match(r"\s*-?\s*Malaysia\b", l): continue
        r = [nums(x) for x in L[i:i + 9]]; r = [x for x in r if len(x) >= 2][:4]
        if len(r) < 4: continue
        ok = [abs(r[0][k] + r[1][k] + r[2][k] - r[3][k]) < .25 for k in (0, 1)]
        if any(ok) and r[3][0] > 1000: OUT.append([f.stem[1:], i, *ok, r[2][0], r[2][1], r[3][0], r[3][1], len(r[2])])
with open(H / "data" / "raw_hits.csv", "w", newline="") as g:
    w = csv.writer(g); w.writerow(["quarter", "line", "sum_ok_now", "sum_ok_second", "us_now", "us_second", "subtotal_now", "subtotal_second", "columns"]); w.writerows(OUT)
q = None
for r in OUT:
    if r[0] != q: q = r[0]; print()
    print(*r)
