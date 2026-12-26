"""get_data.py: the company's own lists give the file names (saved pages of the scout); downloads interim reports and quarterly key figures, 10 s apart."""
import re, pathlib, sys
from net import fetch, DATA
S = pathlib.Path("../idea_scout/data")
def links(f): return re.findall(r'href="(https://www\.ts\.ee/[^"]+\.pdf)"', open(S / f, encoding="utf-8", errors="replace").read())
REP, KPI = {}, {}
def key(u):
    n = u.rsplit("/", 1)[1]
    m = re.search(r"Interim_Report_(\d+)_months_(\d{4})", n)
    if m: return f"{m[2]}Q{int(m[1]) // 3}"
    if n == "6-kuud-2026-ENG.pdf": return "2026Q2"
    if n == "9-kuud-2024-ENG.pdf": return "2024Q3"
    if n == "2024-Unaudited-Interim-Report.pdf": return "2024Q4"
    if n.startswith("Interim-Report-01.04.2024"): return "2024Q2"
    y = re.search(r"20[12]\d", n)[0]
    q = re.search(r"Q([1-4])", n)
    q = q[1] if q else {"9M": "3", "6-months": "2", "12-months": "4", "12M": "4"}[re.search(r"9M|12-months|6-months|12M", n)[0]]
    return f"{y}Q{q}"
for u in links("round8_L/ts_interim.html"): REP[key(u)] = u
for u in links("round8_pt/ts_key.html"): KPI[key(u)] = u
if __name__ == "__main__":
    if "--list" in sys.argv:
        for q in sorted(set(REP) | set(KPI)): print(q, REP.get(q, "-").rsplit("/", 1)[-1], "|", KPI.get(q, "-").rsplit("/", 1)[-1])
        sys.exit()
    for kind, d in (("kpi", KPI), ("rep", REP)):
        for q in sorted(d):
            if "2020Q1" <= q <= "2021Q4" or (kind == "kpi" and q < "2017Q1") or (kind == "rep" and q < "2017Q1"): continue
            s, h, b = fetch(d[q], DATA / kind / f"{q}.pdf"); print(kind, q, s, len(b), h.get("Last-Modified") or h.get("last-modified"), flush=True)
            if s in (401, 403, 429, 503): sys.exit("refused")
