"""Reviewer's own rebuild (26 December 2026). Written from frozen_choices.json, not from score.py. Every rival R* was made after the scores were known.
Reported royalties below were typed by the reviewer from the reports opened on Quartr; October to December = year less nine months.
GSK's sales are read from the tables of its saved releases (data/, local); this script prints no sales figure."""
import csv, datetime as dt, io, itertools, json, pathlib, re, statistics as st, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; mean = lambda v: sum(v) / len(v)
# --- royalties, $ thousand, from the opened pages (quarters marked + are needed as history only and come from revenue.csv)
OWN = {"2018Q2": 5422, "2018Q3": 6526.291, "2018Q4": 47733 - 30424 - 11947.982, "2019Q1": 17869 - 9263, "2019Q2": 9263, "2019Q3": 12204, "2019Q4": 30424 - 30073,
       "2023Q1": 41174 - 22068, "2023Q2": 22068, "2024Q1": 50349 - 22582, "2024Q2": 22582, "2024Q3": 24658, "2024Q4": 100978 - 75006, "2025Q1": 48387 - 24831, "2025Q2": 24831,
       "2025Q3": 29148, "2025Q4": 108588 - 77535, "2026Q1": 57291 - 28146, "2026Q2": 28146, "2026Q3": 25410}
T = {r["quarter"]: r for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8"))}
R = {q: float(r["royalty_musd"]) for q, r in T.items()}; MS = {q: float(r["milestone_musd"] or 0) for q, r in T.items()}
print("1. REBUILD\nroyalty: quarters checked against opened reports", len(OWN), "| differing by more than $2,000:", [q for q, v in OWN.items() if abs(v / 1000 - R[q]) > .002] or "none")
for q, v in OWN.items(): R[q] = v / 1000
# --- exchange rate from the ECB file itself
z = zipfile.ZipFile(next((H / "data").glob("eurofxref*.zip"))); D = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8"), skipinitialspace=True):
    if r["USD"] not in ("", "N/A") and r["GBP"] not in ("", "N/A"): y, m, _ = r["Date"].split("-"); D.setdefault(f"{y}Q{(int(m)+2)//3}", []).append(float(r["USD"]) / float(r["GBP"]))
FX = {q: mean(v) for q, v in D.items()}
print("exchange rate: largest gap to fx.csv", f"{max(abs(FX[r['quarter']] - float(r['usd_per_gbp'])) for r in csv.DictReader(open(H/'fx.csv')))  :.5f}")
# --- GSK sales, from the saved releases
G = {r["quarter"]: r for r in csv.DictReader(open(H / "gsk.csv", encoding="utf-8"))}; f0 = lambda x: float(x) if x else 0.0
SH = {q: f0(r["shingrix_q"]) for q, r in G.items()}; AR = {q: f0(r["arexvy_q"]) for q, r in G.items()}
tab = H / "data/review_tables.txt"; bad = []; seen = 0
if tab.exists():
    q = None
    MON = {m: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
    vals = {}; iss = {}
    for l in tab.read_text(encoding="utf-8", errors="replace").split("\n"):
        if m := re.match(r"===== (q\d|fy)-(\d{4})", l): q = m[2] + ("Q4" if m[1] == "fy" else m[1].upper())
        elif m := re.match(r"\s+\d+ (Shingrix|Arexvy)@\d+ ([\d,]+)@", l): vals.setdefault((q, m[1]), []).append(float(m[2].replace(",", "")))
        elif m := re.search(r"Issued: \w+, (\d+) (\w+) (\d{4})", l): iss[q] = f"{m[3]}-{MON[m[2]]:02d}-{int(m[1]):02d}"
    for (q, n), v in vals.items(): seen += 1; x = (SH if n == "Shingrix" else AR)[q]; bad += [] if x in v else [(q, n)]
    print("GSK: table lines read from saved releases", seen, "in", len(iss), "releases | not matching gsk.csv:", bad or "none", "| issue dates differing:", [q for q, d in iss.items() if d != G[q]["release_date"]] or "none")
S = {q: SH[q] + AR[q] for q in SH}; QS = [f"{y}Q{k}" for y in range(2018, 2027) for k in range(1, 5)][:35]; b = lambda q, k=1: QS[QS.index(q) - k] if QS.index(q) >= k else None
OUT = [q for q in QS if "2020" <= q[:4] <= "2023"]; C = [q for q in QS if q >= "2018Q3" and q not in OUT and q not in ("2019Q1", "2019Q4")]; L = C[-8:]
main = {q: .02 * S[q] * FX[q] for q in QS}
EV = {q: R[q] + MS[q] for q in QS}; EV["2023Q3"] = EV["2023Q4"] = (R["2023Q3"] + R["2023Q4"]) / 2
miss = lambda F, hs, A=R: 100 * mean([abs(F[q] / A[q] - 1) for q in hs]); wins = lambda F, hs, A=R, M=main: sum(abs(M[q] - A[q]) < abs(F[q] - A[q]) - 1e-12 for q in hs)
def word(F, hs, flip=0, A=R):
    w, l = wins(F, hs, A) - flip, wins(F, hs[-8:], A) - flip; a, c = miss(main, hs, A), miss(F, hs, A)
    return "too few" if len(hs) < 12 else "worth building" if w >= .7 * len(hs) and l >= 5 and a < c else "caution" if a <= .9 * c and w >= .5 * len(hs) else "skip"
def show(n, F, hs=C, A=R): print(f"  {n:62s} miss {miss(F, hs, A):6.2f}  last 8 {miss(F, hs[-8:], A):6.2f}  we won {wins(F, hs, A):2d}/{len(hs)}, last 8 {wins(F, hs[-8:], A)}  {word(F, hs, 0, A)}; one flipped: {word(F, hs, 1, A)}")
A1e = {q: EV[b(q)] for q in QS[1:]}
print(f"counted {len(C)}: our miss {miss(main, C):.2f}, last 8 {miss(main, L):.2f}"); show("A1e, last quarter evened (hardest named beforehand)", A1e)
lead = {q: (dt.date.fromisoformat(T[q]["release_date"]) - dt.date.fromisoformat(G[q]["release_date"])).days for q in C}; print("lead in days:", lead)
sub = [(d, f) for x in [json.load(open(H / "data/subs.json"))["filings"]["recent"]] for d, f, i in zip(x["filingDate"], x["form"], x["items"]) if f == "8-K" and "2.02" in i]
print("counted release dates not on the SEC list of results notices:", [q for q in C if (T[q]["release_date"], "8-K") not in sub] or "none")
# --- 2. rivals made by the reviewer, none uses GSK's new sales
print("\n2. HARDER RIVALS, made after the scores (none uses GSK's new sales)")
PE = {q: EV[q] / FX[q] for q in QS}; RV = {}
def hist(X, q, n): return [X[b(q, k)] for k in range(1, n + 1) if b(q, k) and X[b(q, k)]]
def season(X, q, yrs):                                   # usual step from last quarter into this one, middle of the last few years
    s = [X[b(q, 4*y)] / X[b(q, 4*y + 1)] for y in range(1, yrs + 1) if b(q, 4*y + 1) and X[b(q, 4*y)] and X[b(q, 4*y + 1)]]; return st.median(s) if s else 1
def share(X, q, yrs):                                    # this calendar quarter against the average of the four before it
    s = [X[b(q, 4*y)] / mean(hist(X, b(q, 4*y), 4)) for y in range(1, yrs + 1) if b(q, 4*y + 4) and X[b(q, 4*y)]]; return st.median(s) if s else 1
GO = [r for r in csv.DictReader(open(H / "outlook.csv", encoding="utf-8")) if r["kind"] == "vaccines_growth"]
def outl(q):
    g = [r for r in GO if r["year"] == q[:4] and r["given_on"] < G[q]["release_date"]]; return 1 + (float(g[-1]["low"]) + float(g[-1]["high"])) / 200 if g else None
for tag, X, c in (("", R, 0), (" evened", EV, 0), (" evened, currency", PE, 1)):
    k = lambda q: FX[q] if c else 1
    for n in (3, 4, 6): RV[f"average of last {n}{tag}"] = {q: mean(hist(X, q, n)) * k(q) for q in C}
    for y in (2, 3, 4): RV[f"last x usual season, {y} years{tag}"] = {q: X[b(q)] * season(X, q, y) * k(q) for q in C}; RV[f"average of four x usual season, {y} years{tag}"] = {q: mean(hist(X, q, 4)) * share(X, q, y) * k(q) for q in C}
    for n in (3, 4, 6): RV[f"half last, half average of {n}{tag}"] = {q: (X[b(q)] + mean(hist(X, q, n))) / 2 * k(q) for q in C}
    RV[f"half last, half last x season (3 years){tag}"] = {q: X[b(q)] * (1 + season(X, q, 3)) / 2 * k(q) for q in C}
    RV[f"last x GSK outlook (quarter of it){tag}"] = {q: X[b(q)] * (1 + ((outl(q) or 1) - 1) / 4) * k(q) for q in C}
    RV[f"last year's average x GSK outlook{tag}"] = {q: mean([X[f"{int(q[:4])-1}Q{j}"] for j in (1, 2, 3, 4)]) * outl(q) * k(q) if outl(q) else X[b(q)] * k(q) for q in C}
    RV[f"outlook less royalty so far, spread{tag}"] = {q: ((sum(X[f"{int(q[:4])-1}Q{j}"] for j in (1, 2, 3, 4)) * outl(q) - sum(X[f"{q[:4]}Q{j}"] for j in range(1, int(q[-1])))) / (5 - int(q[-1]))) * k(q) if outl(q) else X[b(q)] * k(q) for q in C}
    RV[f"half last, half last year's average x outlook{tag}"] = {q: (X[b(q)] * k(q) + RV[f"last year's average x GSK outlook{tag}"][q]) / 2 for q in C}
rank = sorted(RV, key=lambda n: miss(RV[n], C)); print(f"  {len(RV)} built; the ten hardest by average miss:"); [show(n, RV[n]) for n in rank[:10]]
print("  the hardest on the last 8 alone:"); [show(n, RV[n]) for n in sorted(RV, key=lambda n: miss(RV[n], L))[:3]]
low = min(RV, key=lambda n: wins(RV[n], C)); print("  fewest wins for us:"); show(low, RV[low]); print("  the averages of brief point 12:"); [show(n, RV[n]) for n in RV if n.startswith("average of last") and ("currency" not in n)]
hard = rank[0]; print("  words over all of them:", {w: sum(word(RV[n], C) == w for n in RV) for w in ("worth building", "caution", "skip")}, "| with one win flipped:", {w: sum(word(RV[n], C, 1) == w for n in RV) for w in ("worth building", "caution", "skip")})
# --- 3. fragility
print("\n3. FRAGILITY, against A1e and against the reviewer's hardest")
for n, F in (("A1e", A1e), (hard, RV[hard])):
    print(f"  {n}: each quarter out", sorted({word(F, [x for x in C if x != q]) for q in C}), "| each pair out", sorted({word(F, [x for x in C if x not in p]) for p in itertools.combinations(C, 2)}))
print("  left-out quarters put back, against A1e:"); a2 = {q: EV[b(q, 4)] for q in QS[4:]}
back = dict(R); back.update({q: R[q] + MS[q] for q in QS})
for n, hs, A in (("with January to March 2019", sorted(C + ["2019Q1"]), R), ("with October to December 2019 as printed", sorted(C + ["2019Q4"]), R), ("... with the milestone put back into the royalty", sorted(C + ["2019Q4"]), back), ("both, milestone put back", sorted(C + ["2019Q1", "2019Q4"]), back)):
    show(n, A1e, hs, A)
hs = sorted(C + ["2019Q4"]); print("  2019Q4: we", round(main["2019Q4"], 2), "last quarter", R["2019Q3"], "year ago", round(R["2018Q4"], 2), "printed", round(R["2019Q4"], 2), "printed + milestone", round(back["2019Q4"], 2))
print("  as printed, average miss in $m:", *(f"{n} {mean([abs(F[q] - R[q]) for q in hs]):.2f};" for n, F in (("ours", main), ("last quarter evened", A1e))), "middle miss in percent:", *(f"{n} {100*st.median([abs(F[q]/R[q]-1) for q in hs]):.1f};" for n, F in (("ours", main), ("last quarter evened", A1e))))
# --- 4. what had been seen
print("\n4. WHAT HAD BEEN SEEN"); SEEN = ["2018Q3", "2019Q2", "2019Q3", "2024Q1", "2025Q3", "2026Q1", "2026Q2", "2026Q3"]      # the quarter's royalty itself, by the scout, the checker or the tester
left = [q for q in C if q not in SEEN]; print("  royalty of the quarter itself seen by scout, checker or tester:", SEEN, "| in the last 8:", [q for q in L if q in SEEN])
show(f"unseen quarters {left[0]} to {left[-1]}", A1e, left); print(f"  our own miss on the unseen {len(left)}: {miss(main, left):.2f}, on the seen {miss(main, SEEN):.2f}; reviewer's hardest {miss(RV[hard], left):.2f}"); show("the same, reviewer's hardest", RV[hard], left)
show("seen quarters", A1e, SEEN); l4 = [q for q in L if q not in SEEN]; print(f"  unseen among the last 8: {l4} won {wins(A1e, l4)}/{len(l4)}, miss {miss(main, l4):.2f} against {miss(A1e, l4):.2f}")
print("  also taking out years whose total this tester had seen (2018, 2019, 2024, 2025):", [q for q in left if q[:4] not in ("2018", "2019", "2024", "2025")] or "none left")
# --- 5. the overshoot
print("\n5. WHY THE FORMULA RAN HIGH: reported / formula")
r = lambda hs, M=EV: sum(R[q] + MS[q] for q in hs) / sum(main[q] for q in hs)
for y in range(2018, 2027): hs = [q for q in QS if q[:4] == str(y)]; print(f"  {y}: year {r(hs):.3f} | quarters", *(f"{(R[q] + MS[q]) / main[q]:.3f}" for q in hs))
h1 = main["2018Q1"] + main["2018Q2"]; print(f"  January to June 2018: formula {h1:.2f}, less the $2.5m credit {h1 - 2.5:.2f}, printed {R['2018Q2']:.2f}")
print(f"  year 2018 with the credit taken off the formula: {17.309 / (sum(main[f'2018Q{k}'] for k in (1,2,3,4)) - 2.5):.3f}")
CL = [q for q in C if q[:4] == "2018" or q[:4] == "2019"]
for n, F in (("same quarter", main), ("one quarter late", {q: .02 * S[b(q)] * FX[b(q)] for q in QS[1:]}), ("half and half", {q: .01 * (S[b(q)] * FX[b(q)] + S[q] * FX[q]) for q in QS[1:]}), ("last quarter's exchange rate", {q: .02 * S[q] * FX[b(q)] for q in QS[1:]}), ("one tenth late", {q: .02 * (.9 * S[q] * FX[q] + .1 * S[b(q)] * FX[b(q)]) for q in QS[1:]})):
    print(f"  booking test, {n:30s} miss 2018-19 {miss(F, CL):6.2f}, 2024-26 {miss(F, [q for q in C if q > '2023']):6.2f}")
for rate in (.018, .019, .0195, .02, .021): F = {q: main[q] * rate / .02 for q in C}; print(f"  flat rate {100*rate:.2f}%: miss {miss(F, C):.2f}, last 8 {miss(F, L):.2f}, beats A1e {sum(abs(F[q]-R[q]) < abs(A1e[q]-R[q]) for q in C)}/{len(C)}")
