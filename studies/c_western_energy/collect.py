"""Writes reported.csv and rigs_running.csv: figures read from the companies' own reports (and, for Ensign's
rigs running, its results calls in Quartr). Pages are found by searching each saved PDF for the printed figure."""
import csv
import pathlib
import re
import subprocess

H = pathlib.Path(__file__).resolve().parent
log = "\n".join((H / f"data/dl_{c}.log").read_text() for c in ("wes", "esi", "tot"))
R = {}
for c, q, u in re.findall(r"\('(20\d\dQ\d)', '([^']+)'\)", log) and [(None, a, b) for a, b in re.findall(r"\('(20\d\dQ\d)', '([^']+)'\)", log)]:
    k = "wes" if "westernenergy" in u else "esi" if "ensign" in u else "tot"
    R[k, q] = u
for q, u in {"2018Q3": "2018/11/TotalQ32018", "2018Q4": "2019/03/TotalAR2018", "2019Q4": "2020/03/TotalAR2019",
             "2024Q4": "2025/03/Total2024AR_Mar5", "2026Q3": "2026/11/TotalQ32026"}.items():
    R["tot", q] = f"https://www.totalenergy.ca/wp-content/uploads/{u}.pdf"

exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_collect_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
TD = """- - 2018-11-08 2019-03-07 2019-05-09 2019-08-08 2019-11-07 2020-03-12 2024-05-09 2024-08-08 2024-11-01
2025-03-06 2025-05-08 2025-08-01 2025-11-01 2026-03-10 2026-05-12 2026-08-12 2026-11-10""".split()
Q = [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]


def page(k, q, n):
    f = H / f"data/reports/{k}_{q}.pdf"
    if not f.exists():
        return ""
    t = subprocess.run(["pdftotext", "-raw", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace").split("\f")
    for i, p in enumerate(t):
        if re.search(rf"(?<![\d,]){n:,}(?!\d)", p) and re.search("days", p, re.I):
            return i + 1
    return "read from the page image"


with open(H / "reported.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["company", "quarter", "days", "release_date", "document", "page", "note"])
    for co, k, V, dates in (("Western", "wes", W, WD), ("Ensign", "esi", E, ED), ("Total", "tot", T, TD)):
        rel = dict(zip(Q, dates))
        for y, v in V.items():
            for i, n in enumerate(v):
                if n is None:
                    continue
                q = f"{y}Q{i + 1}"
                d = f"{y + 1}Q{i + 1}" if y in (2016, 2022) else q
                note = "comparative printed a year later" if d != q else ""
                find = n
                if co == "Ensign" and i == 3:
                    note, find = (note + "; " if note else "") + "year less nine months", EY[y]
                if co == "Total" and rel.get(q) in ("2024-11-01", "2025-08-01", "2025-11-01"):
                    note = "release day not printed in the report; set early on purpose"
                w.writerow([co, q, n, rel.get(q, "").strip("-") and rel[q], R[k, d], page(k, d, find), note])

exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_collect_2.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
with open(H / "rigs_running.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["company", "for_quarter", "active", "expected", "document", "note"])
    for q, n in run.items():
        p = f"{int(q[:4]) - (q[5] == '1')}Q{(int(q[5]) - 2) % 4 + 1}"
        w.writerow(["Western", q, n or "", "", f"management report for {p}",
                    "Canada and US together" if n else "that report gives no rigs-running line"])
    for q, (a, e, ev, s) in call.items():
        w.writerow(["Ensign", q, a, e or "", f"https://web.quartr.com/m/events/{ev}", s])
