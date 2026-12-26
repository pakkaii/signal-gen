"""D.R. Horton: homes closed and homes in backlog, first printed, from the results releases saved by an earlier study of this project
(studies/c_dr_horton/data/releases). Writes dhi.csv. Run without --write it only checks the layout and prints no amount."""
import csv, pathlib, re, sys
from masked import text
H = pathlib.Path(__file__).parent; R = H.parent / "c_dr_horton" / "data" / "releases"
QE = {"12312": "Q4", "3312": "Q1", "6302": "Q2", "9302": "Q3"}
def nums(L):
    s = " ".join(L); s = re.sub(r"\([^)]{1,2}\)", " ", s)
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", s)]
def total(L, w):
    """first row of w numbers whose first equals the sum of the rows before it"""
    v = nums(L)
    for o in range(0, 12):
        x = v[o:]; acc = 0; k = 0
        while (k + 1) * w <= len(x):
            r = x[k * w:(k + 1) * w]
            if k >= 3 and abs(r[0] - acc) < 0.5: return r
            acc += r[0]; k += 1
    return None
out = []
for f in sorted(R.glob("dhi_*exhibit991.htm")):
    m = re.search(r"dhi_(\d{4}-\d\d-\d\d)_a(12312|3312|6302|9302)(\d{3})exhibit991", f.name)
    if not m: continue
    q = "2" + m.group(3) if len(m.group(3)) == 3 else m.group(3); per = q + QE[m.group(2)]
    if per < "2015Q4": continue
    L = text(f); i = max(k for k, l in enumerate(L) if re.fullmatch(r"HOMES CLOSED.*", l))
    stop = lambda k: next((x for x in range(k + 1, len(L)) if re.search(r"^(SALES ORDER BACKLOG|LAND AND LOT|HOMES IN INVENTORY|D\.R\. HORTON, INC|NET SALES)", L[x])), len(L))
    bk = [k for k, l in enumerate(L) if re.fullmatch(r"SALES ORDER BACKLOG.*", l)]
    a = total(L[i + 1:stop(i)], 4 if per.endswith("Q4") else 8); b = total(L[bk[-1] + 1:stop(bk[-1])], 4) if bk else None
    if per == "2018Q3": d1 = "2018-10-09"      # the figure stood first in a preliminary notice of that day
    else: d1 = m.group(1)
    print(per, m.group(1), "closings", "ok" if a else "MISSING", "backlog", "ok" if b else ("not printed" if not bk else "MISSING"))
    if a: out.append(["DHI", per, int(a[0]), int(b[0]) if b else "", int(a[2]), d1, "results release of " + m.group(1) + ", tables Homes closed and Sales order backlog"])
if "--write" in sys.argv:
    w = csv.writer(open(H / "dhi.csv", "w", newline="", encoding="utf8")); w.writerow("builder quarter closings backlog_end yearago_printed release_date source".split()); w.writerows(out)
