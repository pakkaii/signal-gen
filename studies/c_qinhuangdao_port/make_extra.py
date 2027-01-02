"""data/early.csv (January-March 2017 from the announcement of 4 July 2017, printed in units of 10,000 yuan) and data/scope.csv (purchases and sales of 5% or more). Prints checks and shares only."""
import csv, pathlib, re, read_docs as r
H = pathlib.Path(__file__).resolve().parent
R = {(int(x["year"]), int(x["quarter"])): x for x in csv.DictReader(open(H / "data/revenue.csv"))}
t = r.text(H / "data/side/prospectus_summary_2017-07-04.pdf")
v = [r.num(m) * 10000 for m in re.findall(r"^\s*Revenue\s+(\d[\d,]+\.\d\d)\s*$", t, re.M)]; assert len(v) == 1
print("January-March 2017: early print v year-ago column of April 2018:", f"{abs(v[0] / float(R[2018, 1]['comp']) - 1):.3%}")
with open(H / "data/early.csv", "w", newline="") as f: csv.writer(f).writerows([["year", "quarter", "value", "printed"], [2017, 1, v[0], "2017-07-04"]])
A = {}
for y in range(2016, 2026):
    s = " ".join(r.text(H / f"data/docs/report_{y}Q4.pdf").split())
    m = re.search(r"ancillary port services and value-added services (?:of the Company )?amounted to RMB([\d,.]+\d) ?(million|thousand)?", s)
    A[y] = float(m[1].replace(",", "")) * {"million": 1e6, "thousand": 1e3, None: 1}[m[2]]
    print(y, f"ancillary and value-added services: {A[y] / float(R[y, 4]['ytd']):.2%} of revenue")
tug = (A[2023] - A[2025]) / float(R[2023, 4]["ytd"]); print(f"tug size by the frozen rule: {tug:.2%} of 2023 revenue; 5% rule", "HIT" if tug >= .05 else "not hit")
with open(H / "data/scope.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "quarter", "reason"])
    if tug >= .05: w.writerows([[2024, 2, "tugs"], [2024, 3, "tugs"], [2024, 4, "tugs"], [2025, 1, "tugs"]])
for p in sorted((H / "data/docs").glob("report_*Q[24].pdf")):
    s = " ".join(r.text(p).split())
    for m in re.finditer(r"[^.]*(?:consolidation scope|scope of consolidation)[^.]*\.", s, re.I): print(p.stem[7:], re.sub(r"\d", "#", m[0]).strip()[-230:])
