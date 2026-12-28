"""fingerprints.py: sha256 of the local input tables -> fingerprints.csv; dates of the third notice and of the results -> timing.csv (dates only)"""
import csv, datetime as dt, hashlib, pathlib
D = pathlib.Path("data"); w = csv.writer(open("fingerprints.csv", "w", newline="", encoding="utf-8")); w.writerow(["file", "rows", "sha256"])
for f in ("figures.csv", "takings.csv", "cinemas.csv", "outlook.csv", "takings_2011_2012.csv", "outlook_hand.csv"):
    b = (D / f).read_bytes(); w.writerow([f, b.count(b"\n") - 1, hashlib.sha256(b).hexdigest()])
rd = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8")))
note = {r["month"]: r["notice_date"] for r in rd("takings.csv")}; w = csv.writer(open("timing.csv", "w", newline="", encoding="utf-8")); w.writerow(["quarter", "third_notice", "results", "days"])
for r in rd("figures.csv"):
    m0 = (int(r["fy_end_feb"]) - 1) * 12 + 2 + 3 * (int(r["quarter"]) - 1); ms = [f"{(m0 + k) // 12}-{(m0 + k) % 12 + 1:02d}" for k in range(3)]
    if ms[0] >= "2012-12" and ms[2] in note: w.writerow([f"{ms[0]}..{ms[2]}", note[ms[2]], r["release_date"], (dt.date.fromisoformat(r["release_date"]) - dt.date.fromisoformat(note[ms[2]])).days])
