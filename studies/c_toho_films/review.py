"""review.py: independent rebuild of the Toho test, written from frozen_choices.json (score.py is not imported).
Reads the local tables in data/. Prints totals only: no figure, miss or sign for any single month."""
import csv, datetime as dt, io, itertools, math, pathlib, re, shutil, subprocess, sys, tempfile, unicodedata
from collections import Counter, defaultdict
from statistics import mean, median
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; day = dt.timedelta(1); iso = dt.date.fromisoformat
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
idx = lambda s: int(s[:4]) * 12 + int(s[5:7]) - 1                # a month as one number
yr = lambda i: i // 12
rev = rows(H / "data/revenue.csv")
A = {idx(r["month"]): float(r["value_myen"]) for r in rev}; OUT = {idx(r["month"]): iso(r["notice_date"]) for r in rev}
CI = {idx(r["month"]): (float(r["value_myen"]), iso(r["notice_date"])) for r in rows(H / "data/cinemas.csv")}
CNT = list(range(idx("2016-03"), idx("2019-12") + 1)) + list(range(idx("2024-01"), idx("2026-11") + 1)); L8 = CNT[-8:]
SEEN = {idx(x) for x in "2016-09 2016-11 2019-06 2024-05 2024-06 2024-07 2024-09 2025-02 2025-07 2025-08".split()}
span = lambda i: [dt.date(yr(i), i % 12 + 1, 1) + day * k for k in range((dt.date(yr(i + 1), (i + 1) % 12 + 1, 1) - dt.date(yr(i), i % 12 + 1, 1)).days)]

class Pages:
    """weekly pages; own(title, cut-off) says whether a film is Toho's"""
    def __init__(s, weeks, own, recompute=False):
        s.w, s.own = {}, own
        for r in weeks:
            po = iso(r["posted"]); su = po - day * (po.isoweekday() % 7 or 7) if recompute else iso(r["week_end"])
            x = s.w.setdefault(su, (po, r["page"], {}))
            if x[1] == r["page"]: x[2][int(r["rank"])] = (r["title"], float(r["we"]) / 1e6 if r["we"] else 0)
        s.memo = {}
    def table(s, c):
        if c in s.memo: return s.memo[c]
        use = {k: v for k, v in sorted(s.w.items()) if v[0] <= c}; fall = []
        for _, _, f in use.values():
            y = [k for k in sorted(f) if f[k][1]]
            fall += [math.log(f[a][1] / f[b][1]) / (b - a) for a, b in zip(y, y[1:]) if a >= 2]
        d = median(fall); t, before = {}, None
        for su, (_, _, f) in use.items():
            y = [k for k in sorted(f) if f[k][1]]
            if y:
                lg = np.interp(range(1, 11), y, [math.log(f[k][1]) for k in y])
                for k in range(1, 11):
                    if k > y[-1]: lg[k - 1] = math.log(f[y[-1]][1]) - d * (k - y[-1])
                    if k < y[0]: lg[k - 1] = math.log(f[y[0]][1]) + d * (y[0] - k)
                before = np.exp(lg)
            t[su] = sum(before[k - 1] for k in f if s.own(f[k][0], c))
        s.memo[c] = t; return t
    def S(s, i, c, end=6):                                       # end: weekday on which a week closes (6 Sunday, 3 Thursday)
        t = s.table(c); tot = 0; ks = list(t)
        for x in span(i):
            close = x + day * ((end - x.weekday()) % 7); su = close if end == 6 else close - day * 4
            if su not in t:
                b = [k for k in ks if k < su]; a = [k for k in ks if su < k < su + 60 * day]
                v = (t[b[-1]] + t[a[0]]) / 2 if a and b else t[b[-1]] if b else t[a[0]]
            else: v = t[su]
            tot += v / 7
        return tot
    def F(s, i, end=6, lead=5):
        c = OUT[i] - day * lead; q = range(i - 12, i); return s.S(i, c, end) * sum(A[k] for k in q) / sum(s.S(k, c, end) for k in q)
    def growth(s, i): c = OUT[i] - day * 5; return A[i - 12] * s.S(i, c) / s.S(i - 12, c)

def own_static():
    d = {r["title"]: r["toho"] == "1" for r in rows(H / "data/titles.csv")}; return lambda t, c: d.get(t, False)
W = rows(H / "data/weeks.csv"); P = Pages(W, own_static())
miss = lambda f, q=CNT: 100 * mean(abs(f[i] / A[i] - 1) for i in q)
won = lambda f, g, q=CNT: sum(abs(f[i] - A[i]) < abs(g[i] - A[i]) for i in q)
def word(w, l, a, b, n=81): return "worth building" if w >= .7 * n and l >= 5 and a < b else "caution" if a <= .9 * b and w >= .5 * n else "skip"
def line(f, g, q=CNT): w, l, a, b = won(f, g, q), won(f, g, q[-8:]), miss(f, q), miss(g, q); return f"{w}/{len(q)}, last 8 {l}, {a:.1f} against {b:.1f}: {word(w, l, a, b, len(q))}"

M = {i: P.F(i) for i in CNT}; FRI = {i: P.F(i, 3) for i in CNT}; GR = {i: P.growth(i) for i in CNT}
# --- rivals made without the rankings, from the frozen descriptions
def past(i, n, skip=False): return [A[k] for k in range(i - 12, min(A) - 1, -12) if not (skip and 2020 <= yr(k) <= 2022)][:n]
def avg(i, n, skip=False): return mean(past(i, n, skip))
gm = lambda v: math.exp(mean(map(math.log, v)))
def rivals(i):
    l = i - 1; g = lambda n, f=lambda k: A[k - 12]: sum(A[k] for k in range(i - n, i)) / sum(f(k) for k in range(i - n, i)); y = sum(A[k] for k in range(i - 12, i)); r = {}
    r["A1"] = A[i - 12]; r["A2"], r["A3"], r["A2x"], r["A3x"] = avg(i, 2), avg(i, 3), avg(i, 2, 1), avg(i, 3, 1); r["A4"] = A[l]
    a, b = past(i, 5, 1), past(l, 5, 1); r["A5"] = A[l] * sum(a) / sum(b); r["A5b"] = A[l] * sum(past(i, 3)) / sum(past(l, 3))
    r["A6"], r["A6l"], r["A6y"] = (A[i - 12] * g(n) for n in (3, 1, 12)); r["A7"] = r["A2"] * g(3, lambda k: avg(k, 2)); r["A8"] = r["A3"] * g(3, lambda k: avg(k, 3)); r["A8x"] = r["A3x"] * g(3, lambda k: avg(k, 3, 1))
    r["A9"] = (A[i - 12] + A[l]) / 2; r["A10"] = (r["A3"] + A[l]) / 2; r["A10x"] = (r["A3x"] + A[l]) / 2; r["A11"] = (r["A3"] + r["A5"]) / 2
    r["A12"] = (r["A6"] + r["A5"]) / 2; r["A12b"] = (r["A6"] + r["A3"]) / 2; r["A13"] = y / 12
    r["A14"] = y * mean(A[i - 12 * k] / sum(A[i - 12 * k - j] for j in range(12)) for k in (1, 2, 3) if i - 12 * k - 11 in A)
    r["A15"], r["A15x"] = gm(past(i, 3)), gm(past(i, 3, 1)); r["A20"] = math.sqrt(r["A15"] * A[l]); r["A21"] = math.sqrt(r["A15"] * r["A5"])
    if i in CI and CI[i][1] <= OUT[i] - 5 * day and all(k in CI for k in range(i - 12, i)):
        r["A16"] = A[i - 12] * CI[i][0] / CI[i - 12][0]; r["A17"] = CI[i][0] * y / sum(CI[k][0] for k in range(i - 12, i)); r["A17b"] = (r["A16"] + r["A17"]) / 2; r["A17c"] = r["A17d"] = r["A17"]
    else: r["A16"], r["A17"], r["A17b"], r["A17c"], r["A17d"] = A[i - 12], r["A3"], r["A3"], r["A3x"], r["A15x"]
    return r
RV = {i: rivals(i) for i in CNT}; col = lambda n: {i: RV[i][n] for i in CNT}; names = list(RV[CNT[0]])
R = {n: col(n) for n in names}
print("1. REBUILD\n main", *(f"{miss(M, q):.1f}" for q in (CNT, CNT[:46], CNT[46:], L8)), "| Friday weeks", f"{miss(FRI):.1f}", "| year ago x growth of S", f"{miss(GR):.1f}")
print(" same misses as out_first.txt, rival by rival:", end=" ")
of = {m[1]: float(m[2]) for m in re.finditer(r"(?m)^(A\w+)\s+([\d.]+)", (H / "out_first.txt").read_text(encoding="utf-8"))}
bad = [n for n in names if abs(round(miss(R[n]), 1) - of[n]) > .051]; print(len(names) - len(bad), "of", len(names), "agree;", "differ:", bad)
hard = min(names, key=lambda n: miss(R[n])); print(" hardest", hard); print(" grade A:", line(M, R[hard])); print(" grade B:", line(M, GR)); print(" Friday weeks:", line(FRI, R[hard]))
print(" the 2020 to 2023 months among the counted:", sum(2020 <= yr(i) <= 2023 for i in CNT), "; pages for 2020-02 to 2022-12:", sum(dt.date(2020, 1, 20) < k < dt.date(2022, 12, 20) for k in P.w))
print(" without the ten months seen:", line(M, R[hard], [i for i in CNT if i not in SEEN]), "; seen among last 8:", len(SEEN & set(L8)))
print(" one month removed, words:", Counter(line(M, min(R.values(), key=lambda f: miss(f, q)), q).split(": ")[1] for q in ([k for k in CNT if k != i] for i in CNT)))

print("\n2. HARDER RIVALS WITHOUT THE RANKINGS' YEN (they may lower the verdict, never raise it)")
half = lambda f, g: {i: (f[i] + g[i]) / 2 for i in CNT}
def pairs(X, label, f=M):
    V = sorted(((miss(h), a + " + " + b, won(f, h), won(f, h, L8), h) for (a, b), h in (((a, b), half(X[a], X[b])) for a, b in itertools.combinations(X, 2))), key=lambda v: v[0]); b = V[0]
    print(f" {label}: {len(V)} half-and-half pairs; hardest {b[1]}, {b[0]:.1f}; {line(f, b[4])}; fewest wins {min(v[2] for v in V)}; pairs that would make it skip {sum(word(v[2], v[3], miss(f), v[0]) == 'skip' for v in V)}"); return V
V = pairs(R, "named rivals")
E = {f"last {n}": {i: mean(A[k] for k in range(i - n, i)) for i in CNT} for n in (3, 4, 6)}
for n in (2, 4, 6, 12): E[f"season x last {n}"] = {i: avg(i, 3) * sum(A[k] for k in range(i - n, i)) / sum(avg(k, 3) for k in range(i - n, i)) for i in CNT}
for n in (2, 3): E[f"last {n} x season, 2020-22 out"] = {i: mean(A[k] * mean(past(i, 5, 1)) / mean(past(k, 5, 1)) for k in range(i - n, i)) for i in CNT}
# release calendar: every Toho title by its opening weekend. Taken from the top ten, so it knows more than a printed calendar (flops are left out)
first = {}
for su in sorted(P.w):
    for t, _ in P.w[su][2].values():
        if P.own(t, None): first.setdefault(t, su - 2 * day)
SER = re.compile("コナン|ドラえもん|クレヨンしんちゃん|ポケットモンスター|ポケモン|妖怪ウォッチ|鬼滅の刃|呪術廻戦|ゴジラ|キングダム|ヒーローアカデミア|ハイキュー|SPY|MER|踊る大捜査線|君の名は|新海|宮崎|ちいかわ|チェンソーマン|コード・ブルー|コウノドリ|ONE PIECE")
def cal(i, big=None):
    d = span(i); return sum(((d[-1] - f).days + 1) / len(d) for t, f in first.items() if (f.year, f.month) == (d[0].year, d[0].month) and f > dt.date(2015, 3, 5) and (big is None or bool(SER.search(t)) == big))
TR = [i for i in A if idx("2015-04") <= i <= idx("2019-12") or i >= idx("2023-02")]
ALLR = {i: rivals(i) for i in TR if i - 36 in A or i - 24 in A}
def fit(i, base, feats):                                          # log(figure / base) on calendar counts, earlier months only, slightly shrunk
    q = [k for k in ALLR if k < i]
    X = np.array([[1] + [f(k) for f in feats] for k in q]); y = np.array([math.log(A[k] / ALLR[k][base]) for k in q])
    b = np.linalg.solve(X.T @ X + np.eye(X.shape[1]) * .5, X.T @ y); return ALLR[i][base] * math.exp(b @ np.array([1] + [f(i) for f in feats]))
bg, sm = (lambda k: cal(k, True)), (lambda k: cal(k, False))
norm = lambda k, f: f(k) - mean([f(j) for j in ALLR if j % 12 == k % 12 and j < k] or [f(k)])
for b in ("A11", "A5", "A3", "A21", "A17b"):
    E["calendar count on " + b] = {i: fit(i, b, [cal]) for i in CNT}; E["calendar, series apart, on " + b] = {i: fit(i, b, [bg, sm]) for i in CNT}
    E["calendar against usual, on " + b] = {i: fit(i, b, [lambda k: norm(k, bg), lambda k: norm(k, sm)]) for i in CNT}
for n, f in sorted(E.items(), key=lambda x: miss(x[1]))[:6]: print("  new:", n, "|", line(M, f))
for n in ("last 3", "last 4", "last 6"): print("  the brief's smoother average,", n, "|", line(M, E[n]))
pairs({**R, **{k: E[k] for k in ("last 3", "last 4", "last 6")}}, "named rivals and the three smoother averages"); VV = pairs({**R, **E}, "named and all new rivals"); pairs({**R, **E}, "the same, Friday weeks", FRI)

print("\n3. TIMING")
print(" newest page used, days before the notice:", dict(sorted(Counter((OUT[i] - max(v[0] for v in P.w.values() if v[0] <= OUT[i] - 5 * day)).days for i in CNT).items())))
print(" days of the month left after the newest page's Sunday, most:", max(max(0, (span(i)[-1] - max(k for k, v in P.w.items() if v[0] <= OUT[i] - 5 * day)).days) for i in CNT))
print(" pages whose printed date differs from the address or the table:", sum(r[1].replace("-", ".") not in (H / "data/t8" / (r[0] + ".html")).read_text(encoding="utf-8", errors="replace") or r[0][:6] + r[0][7:9] != r[1].replace("-", "") for r in {(r["page"], r["posted"]) for r in W}), "of", len(P.w))
T = {r["title"]: r for r in rows(H / "data/titles.csv")}
toho = lambda d: "東宝" in re.split(r"\s*[/・=&、,+]\s*", d) and "東和" not in d
know = {}
for r in sorted(W, key=lambda r: r["posted"]):
    if r["dist"] and toho(r["dist"]): know.setdefault(r["title"], iso(r["posted"]))
strict = Pages(W, lambda t, c: t in know and know[t] <= c and T[t]["toho"] == "1"); MS = {i: strict.F(i) for i in CNT}
print(" films known only from comments already posted (no notice's list used at all):", line(MS, R[hard]), "| Friday weeks", line({i: strict.F(i, 3) for i in CNT}, R[hard]))
print(" titles that are Toho's only through a notice:", sum(r["why"] == "notice" for r in T.values()), "; months where the strict list changes the forecast by more than 1 percent:", sum(abs(MS[i] / M[i] - 1) > .01 for i in CNT))

print("\n4. THE READER BEFORE ITS REPAIR (files of the first commit, run on the same saved pages)")
c0 = subprocess.run(["git", "log", "--reverse", "--format=%h", "--", "."], cwd=H, capture_output=True, text=True).stdout.split()[0]
with tempfile.TemporaryDirectory() as tmp:
    q = pathlib.Path(tmp)
    for n in ("parse_weeks.py", "strip.py", "masked.py"): (q / n).write_bytes(subprocess.run(["git", "show", f"{c0}:./{n}"], cwd=H, capture_output=True).stdout)
    shutil.copytree(H / "data/t8", q / "data/t8"); subprocess.run([sys.executable, "parse_weeks.py"], cwd=q, capture_output=True); OW = rows(q / "data/weeks.csv")
nk = lambda t: re.sub(r"\W", "", unicodedata.normalize("NFKC", t)); TK = {nk(t): r["toho"] == "1" for t, r in T.items()}
old = Pages(OW, lambda t, c: TK.get(nk(t), False), True); MO = {i: old.F(i) for i in CNT}
f = lambda w: {(r["page"], r["rank"]): (r["title"], r["we"]) for r in w}; a, b = f(OW), f(W)
print(f" rows {len(OW)} then {len(W)}; weekend amounts that differ {sum(a.get(k, ('', ''))[1] != v[1] for k, v in b.items())}, of which removed {sum(bool(a.get(k, ('', ''))[1]) and not v[1] for k, v in b.items())}, added {sum(not a.get(k, ('', ''))[1] and bool(v[1]) for k, v in b.items())}")
print(" old reader:", line(MO, R[hard]), "| Friday weeks", line({i: old.F(i, 3) for i in CNT}, R[hard]))
print(" months the repair moved closer / further (over 1 percent):", sum(abs(MO[i] / M[i] - 1) > .01 and abs(M[i] - A[i]) < abs(MO[i] - A[i]) for i in CNT), "/", sum(abs(MO[i] / M[i] - 1) > .01 and abs(M[i] - A[i]) > abs(MO[i] - A[i]) for i in CNT))

def variant(change):
    X = [dict(r) for r in W]
    for r in X: r["we"] = change((r["page"], r["rank"]), r["we"], r)
    q = Pages(X, own_static()); return {i: q.F(i) for i in CNT}, {i: q.F(i, 3) for i in CNT}
dif = [k for k, v in b.items() if a.get(k, ("", ""))[1] != v[1]]
gross = [k for k in dif if a[k][1] and (float(a[k][1]) >= 1e9 or float(a[k][1]) < 1e6)]     # a whole run's takings, or a head count, read as one weekend
print(f" of the {len(dif)} changed amounts, plain errors by size alone (1 billion yen or more, or under 1 million): {len(gross)}")
m1, m3 = variant(lambda k, v, r: v if k in gross else a.get(k, ("", v))[1]); print("  only those put right, all other repairs undone:", line(m1, R[hard]), "| Friday weeks", line(m3, R[hard]))
z = [line(variant(lambda k, v, r: a[k][1] if k == j else v)[0], R[hard]).split(": ")[1] for j in dif]; print("  words with one old amount put back:", dict(Counter(z)))
print("\n5. TOHO'S FIGURES, read again from the PDFs with other code")
sys.path.insert(0, str(H)); from masked import text, plumb
ok = 0; bad = []
for r in rev:
    if r["read_from"] != "notice": continue
    p = H / "data/distribution" / f"{r['month']}_{r['notice_date']}.pdf"; v = float(r["value_myen"]); hit = False
    for get in (text, plumb):
        s = re.sub(r"[\s,]", "", unicodedata.normalize("NFKC", get(p))); q = re.search(r"(\d+)(百万)?円\(前年", s)
        if q: hit = abs(int(q[1]) / (1 if q[2] else 1e6) - v) < .002; break
    ok += hit; bad += [] if hit else [r["month"]]
print(" notices whose first amount before the growth rate agrees:", ok, "of", ok + len(bad), "; other:", bad, "; from a later notice:", [r["month"] for r in rev if r["read_from"] != "notice"])
print(" counted months without a figure:", sum(i not in A for i in CNT))
k = {r["title"] for r in W if r["posted"] >= "2026-03" and T[r["title"]]["toho"] == "1"}; print(" from February 2026 the notice counts Japanese films only; ranked Toho titles since then:", len(k))
