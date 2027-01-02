"""Cathay's line from its papers by pattern -> data/line.csv; stakes -> data/stake.csv; Air China's profits: typed from the papers into data/ac_typed.csv (local), then each number is looked up again
in its own paper, in a line of net profit to shareholders, and as last year's figure in the paper one year later -> data/airchina.csv. Prints counts and proofs, no values.
The papers of 30 August and 29 October 2026 are not read (July to December 2026)."""
import csv, pathlib, re
H = pathlib.Path(__file__).resolve().parent; T = H / "data" / "txt"
num = lambda s: (-1 if s[0] in "(-–" else 1) * float(re.sub(r"[^\d.]", "", s))
day = lambda f: re.search(r"_(\d{8})_", f.name)[1]; iso = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
def write(f, head, R):
    with open(H / "data" / f, "w", newline="", encoding="utf8") as o: csv.writer(o).writerows([head, *R])
pap = {}
for f in sorted(T.glob("cathay_results_*.txt")):                    # the profit and loss row: two numbers only
    for t in f.read_text(encoding="utf8").splitlines():
        m = re.fullmatch(r"Share of [\w()/]*(?:profits?|losses|\(losses\))[\w()/]* of associates (\([\d,]+\)|[\d,]+) (\([\d,]+\)|[\d,]+)", t)
        if m: pap[day(f)] = (num(m[1]), num(m[2])); break
    else: print("no row in", f.name)
L, half1, full = [], {}, {}
for d, (v, old) in pap.items():
    y = int(d[:4])
    if d[4:6] == "08": half1[y] = v, d; half1.setdefault(y - 1, (old, d))
    else: full[y - 1] = v, d
for y in sorted(half1):
    L.append([f"{y}H1", half1[y][0], iso(half1[y][1])])
    if y in full: L.append([f"{y}H2", full[y][0] - half1[y][0], iso(full[y][1])])
write("line.csv", ["half", "value", "printed"], L)
ch = [(d, pap[d][1], pap[k][0]) for d in pap for k in pap if int(k[:4]) == int(d[:4]) - 1 and k[4:6] == d[4:6]]
print(f"Cathay: {len(pap)} papers, {len(L)} halves; last year's column equals the first print in {sum(a == b for _, a, b in ch)} of {len(ch)}; restated in papers of", [d for d, a, b in ch if a != b])
A, n1, n2, m2 = [], 0, 0, []
typed = {r["report"]: r for r in csv.DictReader(open(H / "data" / "ac_typed.csv", encoding="utf8"))}
def has(date, v):
    s = f"{abs(round(v)):,}"; neg = v < 0
    for f in T.glob(f"airchina_results_{date}_*.txt"):
        X = f.read_text(encoding="utf8").replace("Ne t", "Net").splitlines()
        for i, t in enumerate(X):
            if re.search(r"(?<![\d,])" + s + r"(?![\d,])", t) and re.search("net (loss |profits? |\\(loss\\)/profit |profit/\\(loss\\) )(is represented.*)?|attributable", " ".join(X[max(0, i - 4):i + 1]), re.I) and "attributable" in " ".join(X[max(0, i - 4):i + 2]).lower():
                if neg == bool(re.search(r"[-–(]" + s, t)): return True
    return False
for k, r in typed.items():
    v = float(r["value"]); ok = has(r["printed"].replace("-", ""), v); n1 += ok
    if not ok: print("   not found in its paper:", k)
    nx = typed.get(f"{int(k[:4]) + 1}{k[4:]}")
    if nx: o = has(nx["printed"].replace("-", ""), v); n2 += o; m2 += [] if o else [k]
    A.append([k, v / 1000, r["printed"]])
for k in [k for k in typed if k.endswith("M9")]:                     # first half = nine months less the third quarter, both in the October paper
    r = typed[k]
    if r["third_quarter"]: A.append([k[:4] + "H1", (float(r["value"]) - float(r["third_quarter"])) / 1000, r["printed"]])
write("airchina.csv", ["report", "value", "printed"], A)
print(f"Air China: {len(typed)} reports, {n1} found in their own paper; found again a year later {n2}; restated or not found a year later:", m2)
q = [k for k, r in typed.items() if k.endswith("M9") and r["third_quarter"] and has(r["printed"].replace("-", ""), float(r["third_quarter"]))]; print("third quarters found in the paper:", len(q))
write("stake.csv", ["stake", "effective", "printed"], csv.reader(open(H / "data" / "stake_typed.csv", encoding="utf8")))
for s, e, p in csv.reader(open(H / "data" / "stake_typed.csv", encoding="utf8")):
    print("  stake", s, "printed", p, "found:", any(s in f.read_text(encoding="utf8") for f in T.glob(f"cathay_results_{p.replace('-', '')}_*.txt")))
