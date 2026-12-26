"""Independent review: own reader of the regulator's files, own scorer written from frozen_choices.json. No import of the tester's code.
Company figures and pages are read from local files; no reported figure, forecast or signed miss is printed."""
import csv, datetime as dt, html, io, itertools, pathlib, random, re, statistics as st, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
rows = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
# ---------- regulator: passengers and run date per month
PAX, RUN = {}, {}
def stamp(s):
    s = s.split()[0]
    if "-" in s: return dt.datetime.strptime(s, "%d-%b-%Y").date()
    m, d, y = map(int, s.split("/")); return dt.date(y, m, d)
def take(text):
    for line in csv.reader(io.StringIO(text)):
        c = [x.strip() for x in line]
        if len(c) > 8 and c[2].lower().startswith("passenger") and c[3].upper() == "JET2.COM LTD":
            assert c[1] not in PAX, c[1]
            PAX[c[1]], RUN[c[1]] = float(c[7]), stamp(c[0])
for y in range(2007, 2015):
    z = zipfile.ZipFile(D / "caa" / f"{y}.zip")
    for n in z.namelist():
        if re.search(r"/03_All_Services_Table\.csv$", n, re.I): take(z.read(n).decode("latin-1"))
for f in sorted((D / "caa").glob("2*.csv")): take(f.read_text(encoding="latin-1"))
def span(y, months):
    ks = [f"{y - (m > 3)}{m:02d}" for m in months]
    return (sum(PAX[k] for k in ks), max(RUN[k] for k in ks)) if all(k in PAX for k in ks) else None
FULL, FIVE, OLD = (10, 11, 12, 1, 2, 3), (10, 11, 12, 1, 2), (4, 5, 6, 7, 8, 9)
bad = 0
for r in rows("signal.csv"):
    w = {"oct_mar": FULL, "oct_feb": FIVE, "jan_mar": (1, 2, 3), "mar": (3,), "apr_sep": OLD}[r["window"]]
    s = span(int(r["half_ending_march"]), w); bad += s is None or s[0] != float(r["passengers"]) or str(s[1]) != r["latest_run_date"]
print("1. months read", len(PAX), "| rows of signal.csv that differ from my own sums or run dates:", bad)
# ---------- company figures against the saved notices
def text(p):
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", p.read_text(encoding="utf-8", errors="replace"))
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
def shown(link, v):
    f = [p for p in (D / "inv").glob("n_*.html") if p.stem.endswith("_" + link.rsplit("/", 1)[1])]
    if not f: return "no page", None
    t = text(f[0]); pat = {f"{float(v):g}", f"{float(v):.1f}", f"{float(v):.2f}"} if len(v.split(".")[-1]) < 2 else {v}
    ok = any(re.search(rf"(?<![\d.£]){re.escape(p)} ?(m\b|million)", t[max(0, m.start() - 160):m.end() + 160]) for p in pat for m in re.finditer(r"passenger|sectors|flew", t))
    return ("found" if ok else "NOT FOUND"), f[0].stem[2:12]
print("2. company.csv against the saved notices: year, full year, first half, results date the same")
for r in rows("company.csv"):
    a, d = shown(r["full_year_link"], r["full_year_m"]); b, _ = shown(r["first_half_link"], r["first_half_m"]); print("  ", r["year_to_march"], a, "|", b, "|", d == r["results_date"])
# ---------- scorer
def eastersunday(y):
    g = y % 19; c = y // 100; h = (c - c // 4 - (8 * c + 13) // 25 + 19 * g + 15) % 30
    i = h - (h // 28) * (1 - (29 // (h + 1)) * ((21 - g) // 11)); j = (y + y // 4 + i + 2 - c + c // 4) % 7; l = i - j
    m = 3 + (l + 40) // 44; return dt.date(y, m, l + 28 - 31 * (m // 4))
class Set:
    def __init__(s, name, edit=None, allow=5, thin=None):
        C = {int(r["year_to_march"]): dict(r) for r in rows(name)}
        for y, k, v in edit or (): C[y][k] = v
        g = lambda k: {y: float(r[k]) for y, r in C.items() if r[k]}
        s.fy, s.h1, s.lf = g("full_year_m"), g("first_half_m"), g("first_half_load_factor"); s.rel = {y: dt.date.fromisoformat(r["results_date"]) for y, r in C.items()}
        s.t = {y: s.fy[y] - s.h1[y] for y in s.fy if y in s.h1}; s.allow = dt.timedelta(allow); s.o = {int(r["year_to_march"]): r for r in rows("outlook.csv")}
    def ok(s, y, months, slack=None): a = span(y, months); return a and span(y - 1, months) and a[1] + (slack or s.allow) < s.rel[y]
    def main(s, y, force=None):
        w = force or (FULL if s.ok(y, FULL) else FIVE); return s.t[y - 1] * span(y, w)[0] / span(y - 1, w)[0]
    def rivals(s, y):
        t1, t2 = s.t[y - 1], s.t.get(y - 2); num = lambda k: float(s.o[y][k]) if y in s.o and s.o[y][k] else None
        h = s.h1[y] / s.h1[y - 1]; w = t1 / t2 if t2 else 1; n = num("winter_seats_nov"); f = num("winter_seats_latest"); given = n is not None or f is not None
        n = 1 + (n or 0) / 100; f = 1 + f / 100 if f is not None else n
        lh = s.lf[y] / s.lf[y - 1] if y in s.lf and y - 1 in s.lf else 1; p = num("winter_load_change_pts"); lw = 1 + p / s.lf[y - 1] if p is not None and y - 1 in s.lf else lh
        q = num("company_number_m"); L = lambda v: (dt.date(v, 3, 31) - dt.date(v - 1, 9, 30)).days
        E = lambda v: L(v) + sum(1 for k in range(-9, 8) if eastersunday(v) + dt.timedelta(k) <= dt.date(v, 3, 31)); d, e = L(y) / L(y - 1), E(y) / E(y - 1); two = (t1 + t2) / 2 if t2 else t1
        G = [1, h, n, f, n * lh, f * lw, w, two / t1, (1 + h) / 2, (h + w) / 2, (h + f) / 2, (w + f) / 2, (h + w + f) / 3, (1 + f) / 2, (1 + w) / 2, (h + f * lw) / 2, two / t1 * h, (2 * t1 - t2) / t1 if t2 else 1,
             q / t1 if q else h, q / t1 if q else f, d, h * d, f * d, e, h * e, f * e, (h + f) / 2 * e, (h + f * lw) / 2 * e, f * lw * e, (h + w + f) / 3 * e, f if given else h, f * lw if given else h]
        R = {f"A{i + 1}": t1 * x for i, x in enumerate(G)}
        past = [s.t[y - k] for k in range(1, 7) if y - k in s.t]          # not named by the test: averages of three, four and six halves (round 8, point 12)
        X = {f"avg{k}": st.mean(past[:k]) for k in (3, 4, 6)}; X["avg3 x h1"] = X["avg3"] * h; X["seats and load, else avg3 x h1"] = R["A6"] if given else X["avg3 x h1"]; X["seats and load, else year ago"] = R["A6"]
        X["seats and load, else half of h1 growth"] = R["A6"] if given else R["A9"]; X["seats and load, else h1 and last winter growth"] = R["A6"] if given else R["A10"]
        X["mean of seats+load and h1 growth where given, else h1"] = R["A16"] if given else R["A2"]; return R, X
err = lambda f, a: 100 * abs(f / a - 1)
def table(s, ys, months=None):
    M = {y: s.main(y, months) for y in ys}; R = {}; X = {}
    for y in ys: R[y], X[y] = s.rivals(y)
    return M, R, X
def word(ys, w, l8, m, r): return "too few" if len(ys) < 12 else "worth building" if w >= .7 * len(ys) and l8 >= 5 and m < r else "caution" if m <= .9 * r and 2 * w >= len(ys) else "skip"
def verdict(s, ys, M, F, tag, show=True):
    e = [err(M[y], s.t[y]) for y in ys]; r = [err(F[y], s.t[y]) for y in ys]; W = [a < b - 1e-9 for a, b in zip(e, r)]; m, q = st.mean(e), st.mean(r); v = word(ys, sum(W), sum(W[-8:]), m, q)
    if show: print(f"   {tag}: {sum(W)}/{len(ys)}, last 8 {sum(W[-8:])}, {m:.2f} against {q:.2f} -> {v}")
    return v, sum(W), q
def hardest(s, ys, R): return min(R[ys[0]], key=lambda k: st.mean(err(R[y][k], s.t[y]) for y in ys))
def full(s, ys, tag, months=None):
    M, R, X = table(s, ys, months); k = hardest(s, ys, R); return verdict(s, ys, M, {y: R[y][k] for y in ys}, f"{tag}, hardest {k}")
A = Set("company.csv"); B = Set("company_alt.csv")
Y = [y for y in range(2009, 2027) if not 2020 <= y <= 2023 and y in A.t and y - 1 in A.t and (A.ok(y, FULL) or A.ok(y, FIVE))]
print("3. counted halves", len(Y), Y); full(A, Y, "frozen score"); full(B, Y, "second set of figures")
M, R, X = table(A, Y); e8 = lambda n: (st.mean(err(R[y][n], A.t[y]) for y in Y), st.mean(err(R[y][n], A.t[y]) for y in Y[-8:]))
print("   all 32 rivals, counted / last 8:", " ".join(f"{n} {e8(n)[0]:.2f}/{e8(n)[1]:.2f}" for n in R[Y[0]]))
cnt = {y: span(y, FULL)[0] / 1e6 for y in Y}
print("   count alone: miss %.2f, last 8 %.2f; formula 2024 to 2026 %.2f, count alone %.2f" % (st.mean(err(cnt[y], A.t[y]) for y in Y), st.mean(err(cnt[y], A.t[y]) for y in Y[-8:]), st.mean(err(M[y], A.t[y]) for y in Y[-3:]), st.mean(err(cnt[y], A.t[y]) for y in Y[-3:])))
verdict(A, Y, cnt, {y: R[y]["A32"] for y in Y}, "count alone against A32"); verdict(A, Y, M, cnt, "formula against count alone")
print("4. the count of halves")
for a in (5, 6, 7, 10, 14, 21): s = Set("company.csv", allow=a); ys = [y for y in Y if s.ok(y, FULL) or s.ok(y, FIVE)]; full(s, ys, f"allowance {a} days, October to February used in {sum(not s.ok(y, FULL) for y in ys)}")
full(A, Y, "October to February in every half", FIVE); print("   shortest lead with October to February: %d days from run to results" % min((A.rel[y] - max(span(y, FIVE)[1], span(y - 1, FIVE)[1])).days for y in Y))
for add in ([2019], [2009], [2009, 2019]):
    ys = sorted(Y + add); full(A, ys, f"if March {add} had been counted (its files are too late)", FULL)
    for y in add: r = A.rivals(y)[0]; print(f"      {y}: ours {err(A.main(y, FULL), A.t[y]):.0f}%, A32 {err(r['A32'], A.t[y]):.0f}%, won {err(A.main(y, FULL), A.t[y]) < err(r['A32'], A.t[y])}")
for tag, out in (("2010", {2010}), ("2010 and 2011 (charter)", {2010, 2011}), ("2010 to 2013 (first half to 0.1m)", {2010, 2011, 2012, 2013}), ("2010 to 2014", {2010, 2011, 2012, 2013, 2014}), ("four thin leads", {2010, 2011, 2012, 2014})): full(A, [y for y in Y if y not in out], "without " + tag); full(B, [y for y in Y if y not in out], "   same, second set")
print("5. partly seen halves"); SEEN = {2016, 2017, 2018, 2025, 2026}
for tag, out in (("full years seen by the checker", SEEN), ("and 2015 (first half seen)", SEEN | {2015})):
    ys = [y for y in Y if y not in out]; print("   in the last 8:", len(out & set(Y[-8:])))
    for s, n in ((A, "first set"), (B, "second set")): m, r, _ = table(s, ys); full(s, ys, f"without {tag}, {n}"); verdict(s, ys, m, {y: r[y]["A32"] for y in ys}, "      against A32")
    full(A, ys, "      October to February", FIVE)
print("6. harder rivals, first set then second set")
for s in (A, B):
    m, r, x = table(s, Y)
    for n in x[Y[0]]: verdict(s, Y, m, {y: x[y][n] for y in Y}, n)
    al = {y: {**r[y], **x[y]} for y in Y}
    for k in (2, 3):
        v = [verdict(s, Y, m, {y: st.mean(al[y][n] for n in c) for y in Y}, "", False) + (c,) for c in itertools.combinations(al[Y[0]], k)]
        b = min(v, key=lambda q: q[2]); print(f"   joins of {k}: {len(v)}, words {({w: sum(q[0] == w for q in v) for w in {q[0] for q in v}})}, fewest wins {min(q[1] for q in v)}, smallest miss {b[2]:.2f} {b[3]}")
    F = {y: min(r[y].values(), key=lambda q: abs(q - s.t[y])) for y in Y}; print("   no single forecast can do this, for scale: best of 32 in each half, miss %.2f" % st.mean(err(F[y], s.t[y]) for y in Y))
print("7. fragility")
W = []
for y in Y:
    ys = [q for q in Y if q != y]; m, r, _ = table(A, ys); k = hardest(A, ys, r); v = verdict(A, ys, m, {q: r[q][k] for q in ys}, "", False); W.append((v[1], k, st.mean(err(m[q], A.t[q]) for q in ys) / v[2]))
print("   one half left out: wins of 11", sorted(w[0] for w in W), "| hardest then", sorted({w[1] for w in W}), "| our miss at most %.0f%% of the rival's" % (100 * max(w[2] for w in W)))
random.seed(7); c = {}
for _ in range(5000): ys = [random.choice(Y) for _ in Y]; v = word(ys, sum(err(M[y], A.t[y]) < err(R[y]["A32"], A.t[y]) for y in ys), 5, st.mean(err(M[y], A.t[y]) for y in ys), st.mean(err(R[y]["A32"], A.t[y]) for y in ys)); c[v] = c.get(v, 0) + 1
print("   halves drawn again 5000 times against A32 (last-8 rule ignored):", c)
