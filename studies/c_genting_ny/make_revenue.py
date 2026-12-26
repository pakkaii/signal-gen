"""data/revenue.csv: first-printed segment revenue per quarter, with the board's approval date (= results day) from the same report, and checks."""
import csv, pathlib, re, subprocess, datetime, collections
H = pathlib.Path(__file__).resolve().parent; h = collections.defaultdict(list)
for r in csv.DictReader(open(H / "data" / "raw_hits.csv")): h[r["quarter"]].append(r)
# read by eye from picture-only reports (scan.py), each checked: Malaysia + UK + US = printed subtotal; values kept local in data/by_eye.csv
EYE = {r["quarter"]: r for r in csv.DictReader(open(H / "data" / "by_eye.csv"))}
want = [f"{y}Q{q}" for y in [*range(2012, 2020), *range(2022, 2027)] for q in range(1, 5) if f"{y}Q{q}" < "2026Q4"]
R, bad = [], []
for q in want:
    if q in EYE:
        e = EYE[q]; assert abs(float(e['malaysia']) + float(e['uk']) + float(e['us']) - float(e['subtotal'])) < .15
        R.append([q, float(e['us']), '', 'by eye']); continue
    v = {float(x["us_now"]) for x in h[q] if x["sum_ok_now"] == "True"}
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(H / "data/reports" / f"r{q}.pdf"), "-"], capture_output=True).stdout.decode("utf8", "replace")
    d = re.findall(r"resolution\s+of\s+the\s+Board\s+of\s+Directors\s+on\s+(\d{1,2}\s+\w+\s+\d{4})", t) or re.findall(r"KUALA LUMPUR,?\s+(\d{1,2}\s+\w+\s+\d{4})", t)
    try: d = datetime.datetime.strptime(" ".join(d[0].split()), "%d %B %Y").date().isoformat() if d else ""
    except ValueError: d = "?" + d[0]
    if len(v) != 1: bad.append((q, sorted(v), len(t))); continue
    R.append([q, v.pop(), d, sum(x["sum_ok_now"] == "True" for x in h[q])])
with open(H / "data" / "revenue.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "segment_rm_mil", "results_day", "tables_agreeing"]); w.writerows(R)
print(len(R), "quarters read; not read:", bad)
first = {r[0]: r[1] for r in R}
print("year-ago or last-quarter figures printed differently later:")
for q in want:
    y = f"{int(q[:4]) - 1}{q[4:]}"; p = f"{q[:4]}Q{int(q[5]) - 1}" if q[5] != "1" else f"{int(q[:4]) - 1}Q4"
    for x in h[q]:
        s = float(x["us_second"]); ref = {first.get(y), first.get(p)}
        if x["sum_ok_second"] == "True" and s not in ref and any(ref - {None}): print("  ", q, "line", x["line"], s, "first printed:", y, first.get(y), p, first.get(p))
print("results days:", [(r[0], r[2]) for r in R])
