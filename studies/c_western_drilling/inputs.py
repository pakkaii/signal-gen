"""Fingerprints and dates of the inputs. Shows no signal and no figure."""
import csv, datetime as dt, hashlib, pathlib, re, sys
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; E = H.parent / "c_western_energy"; sys.path.insert(0, str(E))
import score as W
for f in (E / "data/notices.csv", E / "rigs_running.csv", E / "reported.csv", E / "score.py", E / "frozen_choices.json", H.parent / "c_mmg/data/CMO-Historical-Data-Monthly.xlsx", H / "revenue.csv"):
    print(hashlib.sha256(f.read_bytes()).hexdigest()[:16], f.relative_to(H.parent).as_posix())
word = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
bad, n = [], 0
for r in csv.DictReader(open(E / "rigs_running.csv", encoding="utf-8")):
    if r["company"] != "Western" or not r["active"]: continue
    t = " ".join((E / f"data/reports/wes_{W.qn(r['for_quarter'], -1)}.txt").read_text(encoding="latin1").split())
    m = re.search(r"Currently, (\w+) of Western's drilling rigs", t.replace("\u0092", "'").replace("\x92", "'").replace("â\x80\x99", "'"))
    v = (word.get(m[1].lower()) if not m[1].isdigit() else int(m[1])) if m else None; n += 1
    if v != int(float(r["active"])): bad.append((r["for_quarter"], bool(m)))
print("rigs-running lines read again in the reports:", n, "| not confirmed by script:", bad)
runs = {r[0] for r in W.N}
print("quarter, results, last list used (five days before), days from quarter end to results, days without a list in the quarter and in the year-ago quarter")
for q in [f"{y}Q{k}" for y in (2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4)][:-1]:
    rel = W.REL["Western"][q]; last = max(r for r in runs if r <= rel - dt.timedelta(5))
    gone = lambda x: (lambda a, b: sum(a + dt.timedelta(i) not in runs for i in range((b - a).days)))(*W.bounds(x))
    print(q, rel, last, (rel - W.bounds(q)[1]).days + 1, gone(q), gone(W.qn(q, -4)))
