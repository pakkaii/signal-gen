"""review.py: independent rebuild, written from frozen_choices.json. Reads the saved PDFs itself (not seg.csv or kpi.csv) and never imports score.py.
Uses stamps from prints.csv after checking them against the raw exchange list. Prints scores and rates only."""
import csv, datetime as dt, glob, itertools, re, subprocess, email.utils as eu
D = dt.date
def txt(f): return subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
def num(s): return [int(re.sub(r"\D", "", x)) if re.search(r"\d", x) else 0 for x in re.findall(r"(?<!\S)(?:\d{1,3}(?:[ ,\u00a0]\d{3})+|\d+|[-–−‐])(?=\s{2,}|\s*$)", s)]
idx = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
nm = lambda i: f"{i // 4}Q{i % 4 + 1}"
sh = lambda q, n: nm(idx(q) - n)
YTD, SUM = {}, {}
for f in sorted(glob.glob("data/rep/*.pdf")):
    q = f[-10:-4]; t = txt(f).splitlines()
    if q < "2018": continue
    got = {"d": [], "p": [], "t": []}
    for i, l in enumerate(t):
        for k, p in (("d", r"\s*Vessel dues\s"), ("p", r"\s*Passenger fees\s"), ("t", r"\s*Total segment revenue\*?")):
            if re.match(p, l, re.I):
                r = re.sub(r"\(note \d+\)", "", re.sub(p, "    ", l, count=1, flags=re.I)); v = num("   " + r) or (num("   " + t[i + 1]) if k == "t" else [])
                if len(v) >= 4: got[k].append(v[0])
    for j, c in enumerate(("own", "ya")): YTD[q, c] = [got[k][j] for k in "dpt"]
    SUM[q] = [n for l in t if re.match(r"\s*(Sales\s+)?revenue\s", l, re.I) for n in num("   " + re.sub(r"^\s*(Sales\s+)?revenue", "", l, flags=re.I))]
def Q(rep, c):
    if (rep, c) not in YTD: return None
    a = YTD[rep, c]
    if rep[5] == "1": return a[:]
    return [x - y for x, y in zip(a, YTD[sh(rep, 1), c])] if (sh(rep, 1), c) in YTD else None
KP = {}
for f in sorted(glob.glob("data/kpi/*.pdf")):
    q = f[-10:-4]; raw = open(f, "rb").read(); t = txt(f); r = {}
    for k, p in (("pas", r"Number of passengers by routes.*?\)"), ("fer", r"Passenger vessels \(incl\. Ro.Pax\)"), ("cru", r"Cruise vessels(?: \(traditional\))?"), ("cp", r"Cruise \(traditional\)")):
        m = re.search(r"^\s*" + p + r"(.*)$", t, re.M); v = num("   " + m[1]); r[k], r[k + "y"] = v[0], v[1]
    ds = re.findall(rb"(?:CreationDate|ModDate)\s*\(D:(\d{8})", raw) + [x.replace(b"-", b"") for x in re.findall(rb"<xmp:ModifyDate>(\d{4}-\d\d-\d\d)", raw)]
    s = max(ds).decode(); r["made"] = D(int(s[:4]), int(s[4:6]), int(s[6:])); m = re.search(r"preliminary as of ([\d.]+(?: \w+ \d{4})?)", t); r["note"] = m[1] if m else ""; KP[q] = r
PR = {r["quarter"]: D.fromisoformat(r["printed"]) for r in csv.DictReader(open("prints.csv"))}
for r in csv.DictReader(open("stamps.csv")): assert eu.parsedate_to_datetime(r["exchange_file_stamp_utc"]).date() == PR[r["quarter"]]
LM = {}
for r in csv.DictReader(open("requests_log.csv", encoding="utf-8")):
    m = re.match(r"data/kpi/(\d{4}Q\d)", r["saved_as"] or "")
    if m: LM[m[1]] = eu.parsedate_to_datetime(r["last_modified"]).date()
C = [f"2019Q{i}" for i in (1, 2, 3, 4)] + [f"{y}Q{i}" for y in (2024, 2025) for i in (1, 2, 3, 4)] + ["2026Q1", "2026Q2", "2026Q3"]
print("== 1. inputs read again from the PDFs")
o = {(r["report"], {"own": "own", "year_ago": "ya"}[r["col"]], r["line"]): float(r["ytd"]) for r in csv.DictReader(open("data/seg.csv"))}
print("segment note: values", len(o), "differences from the tester's table:", [k for k, v in o.items() if YTD[k[0], k[1]][("dues", "pax", "total").index(k[2])] != v])
print("year-to-date total also in the revenue table of the management report:", sum(YTD[q, "own"][2] in SUM[q] for q in C), "of 15; single quarter there:", sum(Q(q, "own")[2] in SUM[q] for q in C if q[5] != "1"), "of", sum(q[5] != "1" for q in C), "(first quarters are the same thing)", [q for q in C if Q(q, "own")[2] not in SUM[q]])
kk = {r["quarter"]: r for r in csv.DictReader(open("data/kpi.csv"))}; M = {"pas": "pass", "fer": "ferry", "cru": "cruise", "cp": "crpax"}
print("count files:", len(KP), "differences:", [(q, a) for q in KP for a in M for s, s2 in (("", ""), ("y", "_ya")) if KP[q][a + s] != float(kk[q][M[a] + s2])], [(q, "day") for q in KP if KP[q]["made"].isoformat() != kk[q]["made"]])
print("counts printed again a year later, changes:", [(q, a, KP[q][a], KP[sh(q, -4)][a + "y"]) for q in KP if sh(q, -4) in KP for a in ("pas", "fer", "cru") if KP[q][a] != KP[sh(q, -4)][a + "y"]])
print("notice dates (inside file | 'preliminary as of' | web server | forecast day | results):")
for q in C: print("  ", q, KP[q]["made"], "|", KP[q]["note"] or "-", "|", LM.get(q), "|", KP[q]["made"] + dt.timedelta(4), "|", PR[q], (PR[q] - KP[q]["made"]).days - 4, "days")

def known(q, fd):
    for rep, c in ((sh(q, -4), "ya"), (q, "own")):
        if rep in PR and PR[rep] < fd and Q(rep, c): return Q(rep, c)
def calls(q, y="", w=8): return KP[q]["fer" + y] + w * KP[q]["cru" + y]
def body(q, b, w=8): return b[0] * calls(q, "", w) / calls(q, "y", w) + b[1] * KP[q]["pas"] / KP[q]["pasy"] + b[2] - b[0] - b[1]
S = 1.0202; EVEN = {2025: (1, S, S, S), 2026: (S,) * 4}; CR = {2025: .542 / .496, 2026: .561 / .542}; CPF = {2025: 1.65 / 1.51, 2026: 1.708 / 1.65}
def fee(q, b, F=EVEN, cr=CR, cpf=None):
    y, i = int(q[:4]), int(q[5]) - 1; f = F.get(y, (1,) * 4)[i]; s = 8 * KP[q]["cruy"] / calls(q, "y"); d = (1 - s) * f + s * cr.get(y, 1); p = f
    if cpf: u = .5 * KP[q]["cpy"] / KP[q]["pasy"]; p = (1 - u) * f + u * cpf.get(y, 1)      # one charge per cruise passenger, two for a ferry passenger counted in and out
    return (b[0] * d + b[1] * p + b[2] - b[0] - b[1]) / b[2]
dn = lambda q: (D(int(q[:4]) + (q[5] == "4"), int(q[5]) * 3 % 12 + 1, 1) - D(int(q[:4]), int(q[5]) * 3 - 2, 1)).days
def make(q, F=EVEN, cr=CR, w=8, cpf=None, base=None):
    fd = KP[q]["made"] + dt.timedelta(4); T = lambda n: (known(sh(q, n), fd) or [None] * 3)[2]
    b, l, lb = base or known(sh(q, 4), fd), T(1), known(sh(q, 5), fd); Y = b[2]; G = l / lb[2]; left = l / body(sh(q, 1), lb, w)
    r = {"ya": Y, "yaG": Y * G, "ya_halfG": Y * (1 + G) / 2, "last": l}
    for k in (2, 3, 4, 6): p = [(T(i), T(i + 4)) for i in range(1, k + 1) if T(i) and T(i + 4)]; r[f"s{k}"] = Y * sum(x for x, _ in p) / sum(x for _, x in p)
    for k in (3, 4, 6): v = [T(i) for i in range(1, k + 1) if T(i)]; r[f"a{k}"] = sum(v) / len(v)
    y2 = T(8) or Y; f = fee(q, b, F, cr, cpf); dd = dn(q) / dn(sh(q, 4)); dg = dd / (dn(sh(q, 1)) / dn(sh(q, 5)))
    r.update(two=(Y + y2) / 2, twoG=(Y + y2) / 2 * G, own_again=Y * Y / y2, last2s=l * (Y / lb[2] + (y2 / T(9) if T(8) and T(9) else Y / lb[2])) / 2, fee=Y * f)
    r.update(twofee=r["two"] * f, yaD=Y * dd, feeD=Y * f * dd, yaGD=Y * G * dg, s4D=r["s4"] * dd)
    for x, z in itertools.combinations(("ya", "yaG", "s4", "fee", "two", "last2s", "last"), 2): r[f"{x}+{z}"] = (r[x] + r[z]) / 2
    return dict(main=body(q, b, w) * left, S1=body(q, b, w) * f, nol=body(q, b, w), dues=(b[0] * calls(q, "", w) / calls(q, "y", w) + b[2] - b[0]) * l / (lb[0] * calls(sh(q, 1), "", w) / calls(sh(q, 1), "y", w) + lb[2] - lb[0])), r
A = {q: Q(q, "own")[2] for q in C}
def word(o, h, n):
    w = sum(x < y for x, y in zip(o, h)); w8 = sum(x < y for x, y in zip(o[-8:], h[-8:])); a, b = sum(o) / n, sum(h) / n
    return ("too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= .5 * n else "skip"), w, w8, a, b
def run(ps=C, form="main", rival=None, show=True, label="", act=None, X=None, **k):
    X = X or {q: make(q, **k) for q in ps}; act = act or A; e = lambda q, v: abs(v / act[q] - 1) * 100
    R = {n: [e(q, X[q][1][n]) for q in ps] for n in X[ps[0]][1]}; h = rival or min(R, key=lambda n: sum(R[n])); o = [e(q, X[q][0][form]) for q in ps]; z = word(o, R[h], len(ps))
    if show: print(f"  {label:60s} v {h:10s} {z[3]:.2f}% v {z[4]:.2f}%, won {z[1]} of {len(ps)}, last 8 {z[2]} -> {z[0]}")
    return z, h, R, o, X
print("\n== 2. rebuilt score"); z, h, R, o, X = run(label="main, frozen rules"); print("  rivals:", len(R), " differences from periods.csv over 0.05 point:", [r["quarter"] for r in csv.DictReader(open("periods.csv")) if abs((X[r["quarter"]][0]["main"] / A[r["quarter"]] - 1) * 100 - float(r["main_miss_pct"])) > .0501 or abs((X[r["quarter"]][1]["fee"] / A[r["quarter"]] - 1) * 100 - float(r["hardest_miss_pct"])) > .0501])
print("  hardest five:", [(n, round(sum(v) / 15, 2), sum(a < b for a, b in zip(o, v))) for n, v in sorted(R.items(), key=lambda x: sum(x[1]))[:5]])
for f in ("S1", "dues", "nol"): run(form=f, label=f"other form: {f}")
print("  gaps (rival miss less ours), points:", [(q, round(b - a, 1)) for q, a, b in zip(C, o, R["fee"])])
print("\n== 3. when did ferry fees rise? passenger fees per passenger and dues per weighted call, change on the year, %")
for q in C: a, b = Q(q, "own"), Q(q, "ya"); print(f"   {q}  fees a passenger {((a[1] / b[1]) / (KP[q]['pas'] / KP[q]['pasy']) - 1) * 100:+5.1f}   dues a call {((a[0] / b[0]) / (calls(q) / calls(q, 'y')) - 1) * 100:+5.1f}")
O = 1.041; T2 = 1.02
for n, kw in (("2% steps, 1 April 2025 and 2026 (contract cap)", dict(F={2025: (1, T2, T2, T2), 2026: (T2,) * 4})), ("steps on 1 March", dict(F={2025: (1 + .02 / 3, T2, T2, T2), 2026: (1.02 * (1 + .02 / 3) / (1 + .02 / 3),) + (T2,) * 3})), ("steps on 1 January", dict(F={2025: (S,) * 4, 2026: (S,) * 4})), ("all in April 2025 (breaks the cap)", dict(F={2025: (1, O, O, O), 2026: (O, 1, 1, 1)})), ("all in April 2026 (none in 2025)", dict(F={2026: (1, O, O, O)})), ("cruise passengers at their own printed fee", dict(cpf=CPF)), ("cruise dues also +5% in 2024 and 2019 (not known)", dict(cr={**CR, 2019: 1.05, 2024: 1.05})), ("cruise dues also +10% in 2024 and 2019 (not known)", dict(cr={**CR, 2019: 1.1, 2024: 1.1}))):
    run(label=n, **kw)
for s in (.25, .5, .6, .7, .75, .8, .9, 1): a = 1 + .041 * s; b = O / a; run(label=f"share of the 4.1% that came in April 2025: {s:.0%}", rival="fee", F={2025: (1, a, a, a), 2026: (a, b, b, b)})
print("\n== 4. each quarter removed, rival chosen again")
for q in C: run([x for x in C if x != q], label="without " + q)
for n, w in (("one win flipped", 1), ("two wins flipped", 2)): print(f"  {n}: {z[1] - w} of 15 -> {'caution' if z[1] - w >= 7.5 else 'skip'}")
run([q for q in C if q not in ("2019Q1", "2025Q1", "2026Q3")], label="without the three partly seen"); run([q for q in C if q > "2020"], label="2024 on (information)")
for q in ("2019Q1", "2025Q1", "2026Q3"): run([x for x in C if x not in ("2019Q1", "2025Q1", "2026Q3") or x == q], label="partly seen: only " + q + " kept")
print("\n== 5. the three 2018 quarters put back (their year-ago figures were NOT in print on the day)")
E = ["2018Q2", "2018Q3", "2018Q4"]; X2 = dict(X); A2 = dict(A)
for q in E:
    b, p, pb = Q(q, "ya"), Q(sh(q, 1), "own"), Q(sh(q, 1), "ya"); A2[q] = Q(q, "own")[2]; m = body(q, b) * p[2] / body(sh(q, 1), pb); X2[q] = ({"main": m}, {n: b[2] * (p[2] / pb[2] if n == "yaG" else 1) for n in R})
for r in ("fee",): run(E + C, X=X2, act=A2, rival=r, label="18 quarters, no fee change assumed for 2018")
print("  2017 reports that print a table by segment:", [q for q in ("2017Q1", "2017Q2", "2017Q3", "2017Q4") if re.search(r"Total segment revenue|Passenger harbours\s{2,}", txt(f"data/rep/{q}.pdf"), re.I)])
print("\n== 6. harder forecasts nobody named (after the score, information): every pair of the named ones"); B = [n for n in R if "+" not in n]; P = []
for x, y in itertools.combinations(B, 2): v = [abs((X[q][1][x] + X[q][1][y]) / 2 / A[q] - 1) * 100 for q in C]; P.append((word(o, v, 15), x + "+" + y))
P.sort(key=lambda x: x[0][4]); [print(f"   {n:18s} {p[4]:.2f}%, we won {p[1]} -> {p[0]}") for p, n in P[:6]]
hd = [(n, p) for p, n in P if p[4] <= z[4]]; print("   pairs at least as hard as the frozen rival:", len(hd), "; words:", {w: sum(p[0] == w for _, p in hd) for w in ("worth building", "caution", "skip")}, [(n, round(p[4], 2), p[1]) for n, p in hd if p[0] == "skip"])
v = [abs(X[q][1]["s4"] * fee(q, known(sh(q, 4), KP[q]["made"] + dt.timedelta(4))) / A[q] - 1) * 100 for q in C]; print("   average of four with season x fees: ", word(o, v, 15))
print("\n== 7. weight of a cruise call"); [run(w=w, label=f"weight {w}", rival="fee") for w in (4, 6, 8, 10, 12)]
