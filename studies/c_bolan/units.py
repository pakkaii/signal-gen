"""Millat (Massey Ferguson) tractors MADE and SOLD per month, from the car makers' association (PAMA):
its yearly workbook (July 2007 to June 2026) and, for July to November 2026, its November 2026 monthly PDF.
Both files are copies of the ones saved for the Millat test. Writes data/units.csv (kept local)."""
import csv, pathlib, openpyxl
H = pathlib.Path(__file__).resolve().parent
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
wb = openpyxl.load_workbook(H / "data/pama/five-years-12.xlsx", read_only=True, data_only=True)
out = {}
for sn in wb.sheetnames:
    y0 = int(sn[:4]); R = list(wb[sn].iter_rows(values_only=True))
    ism = lambda c: isinstance(c, str) and c.strip()[:3].lower() in MON and "'" in c
    hdr = next(r for r in R[:12] if sum(ism(c) for c in r) >= 12)
    i = next(i for i, r in enumerate(R) if any(isinstance(c, str) and "massey" in c.lower() for c in r))
    lab = lambda k, w: any(isinstance(c, str) and c.strip().lower().startswith(w) for c in R[k])
    assert lab(i, "prod") and lab(i + 1, "sale"), sn
    for j, c in enumerate(hdr):
        if ism(c):
            m = MON[c.strip()[:3].lower()]; y = y0 if m >= 7 else y0 + 1
            p, s = R[i][j], R[i + 1][j]
            if isinstance(p, (int, float)) and isinstance(s, (int, float)):
                out[f"{y}-{m:02d}"] = (int(p), int(s), "workbook " + sn)
# PDF read by row position; checked: Fiat made + Millat made = the total line, each month
FIAT = [283, 165, 800, 1539, 1802]; MF = [1078, 881, 996, 2632, 2272]; SOLD = [828, 809, 1252, 2503, 2330]; TOT = [1361, 1046, 1796, 4171, 4074]
for m, f, p, s, t in zip(range(7, 12), FIAT, MF, SOLD, TOT):
    assert f + p == t
    out[f"2026-{m:02d}"] = (p, s, "PDF November 2026")
a = [out[f"2025-{m:02d}"][:2] for m in range(7, 12)]          # the PDF's own 2025 columns
assert a == list(zip([1029, 712, 1588, 1409, 1714], [875, 682, 620, 2005, 2303])), a
with open(H / "data/units.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["month", "made", "sold", "source"])
    for k in sorted(out): w.writerow([k, *out[k]])
print(len(out), "months", min(out), max(out))
