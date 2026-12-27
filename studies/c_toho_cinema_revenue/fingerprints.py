"""fingerprints.py: proves the local inputs without publishing them: fingerprints.csv (sha256, rows) and timing.csv (dates only)."""
import csv, hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent
with open(H / "fingerprints.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["file", "sha256", "rows"])
    for n in ("takings.csv", "dist.csv", "figures.csv", "outlook.csv", "outlook_slides.csv"):
        b = (H / "data" / n).read_bytes(); w.writerow([n, hashlib.sha256(b).hexdigest(), b.count(b"\n") - 1])
import score as s, datetime as dt
with open(H / "timing.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["months", "notice_1", "notice_2", "notice_3", "results", "cut_off", "days_from_notice_3_to_results"])
    for i in sorted(s.R):
        if not s.REL.get(i): continue
        c = s.REL[i] - dt.timedelta(days=5); x = [s.get(s.TK, m, c) for m in s.months(i)]
        if all(x): w.writerow([s.name(i), *[a[0] for a in x], s.REL[i], c, (s.REL[i] - x[2][0]).days])
        else: print("no notices", s.name(i))
