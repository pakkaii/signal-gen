"""GSK's sales of the two vaccines as first printed (million pounds), read by position from its releases (table.py). Prints the checks."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; W = json.loads((H / "data/gsk_links.json").read_text())
# quarter, issue date, Shingrix quarter, year to date, Arexvy quarter, year to date, file
R = (H / "data/gsk_raw.txt").read_text(encoding="utf-8").strip()   # kept local: GSK allows personal, non-commercial use
P = {}
with open(H / "gsk.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter", "release_date", "shingrix_q", "shingrix_ytd", "arexvy_q", "arexvy_ytd", "note", "source"])
    for l in R.split("\n"):
        q, d, s, sy, a, ay, n = l.split(); note = "derived: year less six months less fourth quarter; release not in the list we could read" if q == "2023Q3" else ""
        w.writerow([q, d, s, sy, a.replace("-", ""), ay.replace("-", ""), note, W[n]])
        k = int(q[-1]); y = q[:4]; P[q] = (int(s), int(sy), int(a.replace("-", "0")), int(ay.replace("-", "0")))
        p = P.get(f"{y}Q{k-1}", (0, 0, 0, 0)) if k > 1 else (0, 0, 0, 0)
        for n1, i in (("Shingrix", 0), ("Arexvy", 2)):
            if abs(p[i + 1] + P[q][i] - P[q][i + 1]) > 0: print(q, n1, "quarter plus earlier quarters differs from the printed total by", p[i + 1] + P[q][i] - P[q][i + 1])
O = """vaccines_growth 2023 15 15 2023-02-01 fy-2022-results-announcement "mid-teens"
vaccines_growth 2024 7 12 2024-01-31 fy-2023-results-announcement "high single-digit to low double-digit"
vaccines_growth 2024 1 6 2024-07-31 q2-2024-results-announcement "low to mid-single digit"
vaccines_growth 2024 -3 -1 2024-10-30 q3-2024-results-announcement "decrease of low-single digit"
vaccines_growth 2025 -3 -1 2025-02-05 fy-2024-results-announcement "decrease of a low single-digit"
vaccines_growth 2025 -3 0 2025-07-30 q2-2025-results-announcement "decrease by a low-single digit to broadly stable"
vaccines_growth 2026 -3 0 2026-02-04 fy-2025-results-announcement "decline of a low single-digit to stable"
vaccines_growth 2026 0 3 2026-07-28 q2-2026-results-announcement "broadly stable to an increase at a low-single digit"
shingrix_sales 2018 600 650 2018-07-25 q2-2018-results-and-rd-update-announcement "GBP 600-650 million"
shingrix_sales 2018 700 750 2018-10-31 q3-2018-results-announcement "GBP 700-750 million" """
with open(H / "outlook.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["kind", "year", "low", "high", "given_on", "words", "source"])
    for l in O.split("\n"):
        a = l.strip().split(" ", 6); w.writerow(a[:5] + [a[6].strip('"'), W[a[5]]])
print("written")
