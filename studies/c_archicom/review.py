"""Independent review of c_archicom, 28 December 2026. Own code, written from frozen_choices.json; nothing is imported from score.py.
Extra forecasts: review_candidates.md (committed first). Figures read by eye are in data/review_inputs.json (local). Prints no flats and no revenue.
Run in this folder: ../../.venv/Scripts/python -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, glob, html, json, pathlib, re, statistics as st
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
day = dt.date.fromisoformat
num = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
load = lambda f: list(csv.DictReader(open(DATA / f, encoding="utf8")))
X = json.load(open(DATA / "review_inputs.json"))

cnt = {}                                                             # quarter -> (day, all flats, Echo's, kind, source)
for r in load("counts.csv"): cnt.setdefault(num(r["quarter"]), []).append((day(r["printed"]), float(r["total"]), float(r["echo"]), r["kind"], r["source"]))
rev = {num(r["quarter"]): (float(r["revenue"]), day(r["results_date"])) for r in load("revenue.csv")}
TG = [(int(r["year"]), day(r["printed"]), r["scope"], (float(r["low"]) + float(r["high"])) / 2) for r in load("targets.csv")]
y, sc, sh, tot, d = X["target_fix"]; FIX = [t for t in TG if not (t[0] == y and t[1] == day(d))] + [(y, day(d), sc, sh * tot)]
PL = [(num(r["quarter"]), day(r["printed"]), (float(r["low"]) + float(r["high"])) / 2) for r in load("quarter_plans.csv")]
hpi = {num(r["TIME_PERIOD"].replace("-", "")): float(r["OBS_VALUE"]) for r in csv.DictReader(open(H.parent / "c_dom_tvs_hypoport/data/hpi_pl_new.csv", encoding="utf8")) if r["OBS_VALUE"]}
sold = {num(k): v for k, v in X["sales"].items()}

def mean(D, qs):
    v = [D.get(q) for q in qs]
    return sum(v) / len(v) if v and None not in v else None
half = lambda a, b: None if None in (a, b) else (a + b) / 2
mul = lambda *a: None if None in a else __import__("math").prod(a)

def work(q, targets, own=True, first=False, cut=5, window=4):
    actual, res = rev[q]
    early = sorted(c for c in cnt[q] if c[3] == "notice" and (res - c[0]).days >= cut)
    if not early: return None
    c = early[0] if first else early[-1]; on = c[0]
    n = c[1] - c[2] if own else c[1]
    R = {k: v for k, (v, d) in rev.items() if d < on}
    F, A = {}, {}
    for k, v in cnt.items():
        z = [w for w in sorted(v, key=lambda w: w[0]) if w[0] <= on]
        if z: A[k] = z[-1][1]; F[k] = z[-1][1] - z[-1][2]
    if not own: F = dict(A)
    L = max(k for k in R if k < q); back = lambda m, e=L: range(e - m + 1, e + 1)
    def rate(D, m):
        a, b = [R.get(k) for k in back(m)], [D.get(k) for k in back(m)]
        return sum(a) / sum(b) if None not in a + b and sum(b) else None
    p, p4 = rate(F, window), rate(F, 4)
    if p is None or p4 is None: return None
    ya, last, a = R.get(q - 4), R[L], {m: mean(R, back(m)) for m in (2, 3, 4, 5, 6, 8, 12)}
    up = lambda m: hpi[q - 6] / st.mean(hpi[q - 6 - i] for i in range(1, m + 1)) if all(q - 6 - i in hpi for i in range(m + 1)) else None
    N = {"last quarter": last, "year ago": ya, "year ago x latest growth": mul(ya, last / R[L - 4]) if L - 4 in R else None}
    for m in (3, 4, 6): N[f"average of last {m}"] = a[m]
    N["half last, half year ago"] = half(last, ya); N["same quarter, last 2 years"] = half(ya, R.get(q - 8))
    b4 = mean(R, back(4, L - 4)); N["year ago x yearly growth"] = mul(ya, a[4] / b4) if b4 and a[4] else None
    N["half year ago, half last 4"] = half(ya, a[4])
    N["year ago x flat prices"] = mul(ya, hpi[q - 6] / hpi[q - 10]) if q - 10 in hpi else None
    N["last 4 x flat prices"] = mul(a[4], up(4))
    yr, k = divmod(q, 4); Y = yr * 4; E = left = T = None; G = {}
    ownshare = sum(F[i] for i in back(4)) / sum(A[i] for i in back(4))
    t = sorted(z for z in targets if z[0] == yr and z[1] <= on)
    if t:
        T = t[-1][3] * (ownshare if t[-1][2] == "all" else 1)
        if all(Y + i in F and Y + i in R for i in range(k)):
            left = max(T - sum(F[Y + i] for i in range(k)), 0); E = left / (4 - k) * p4 or None
            ly = [F.get(Y - 4 + i) for i in range(k, 4)]
            G = {"even split": E, "last year's split": left * ly[0] / sum(ly) * p4 or None if None not in ly and sum(ly) else None}
    for s in ("even split", "last year's split"):
        for f in ("year ago", "average of last 4", "same quarter, last 2 years"): N[f"target ({s}), else {f}"] = G.get(s) or N[f]
    U = {f"average of last {m}": a[m] for m in (2, 5, 8)}
    for f, v in (("last quarter", last), ("average of last 3", a[3]), ("average of last 6", a[6]), ("last 4 x flat prices", N["last 4 x flat prices"]), ("half year ago, half last 4", N["half year ago, half last 4"])):
        U[f"target (even split), else {f}"] = E or v
    U["half target, half average of last 4"] = half(E, a[4]) if E else a[4]
    U["half target, half year ago"] = half(E, ya) if E else half(ya, a[4])
    U["target at last quarter's revenue per flat, else average of last 4"] = left / (4 - k) * last / F[L] if E and F.get(L) else a[4]
    U["target x flat prices, else average of last 4"] = E * up(4) if E and up(4) else a[4]
    sh = [R[Y - 4 * j + k] / sum(R[Y - 4 * j + i] for i in range(k, 4)) for j in (1, 2, 3) if all(Y - 4 * j + i in R for i in range(k, 4))]
    ts = left * st.mean(sh) * p4 if left and len(sh) >= 2 else None
    U["target x average seasonal share, else average of last 4"] = ts or a[4]
    U["target x average seasonal share, else last 4 x flat prices"] = ts or N["last 4 x flat prices"]
    full = {j: mean(R, range(Y - 4 * j, Y - 4 * j + 4)) for j in (1, 2, 3)}
    idx = [R[Y - 4 * j + k] / full[j] for j in full if full[j]]
    U["average of last 4 x usual season"] = a[4] * st.mean(idx) if a[4] and len(idx) >= 2 else a[4]
    U["last year's revenue less what is done, split evenly"] = max(full[1] * 4 - sum(R[Y + i] for i in range(k)), 0) / (4 - k) if full[1] and all(Y + i in R for i in range(k)) else a[4]
    U["weighted average, half as much weight each quarter back"] = sum(R[L - i] * .5 ** (i + 1) for i in range(6)) / (1 - .5 ** 6) if all(L - i in R for i in range(6)) else a[4]
    z = sorted(v for v in PL if v[0] == q and v[1] <= on); P = z[-1][2] * ownshare * p4 if z else None; B = P or E
    V = {}
    for f, v in (("last quarter", last), ("average of last 3", a[3]), ("average of last 4", a[4]), ("average of last 5", a[5]), ("average of last 6", a[6]), ("year ago", ya), ("last 4 x flat prices", N["last 4 x flat prices"]), ("half year ago, half last 4", N["half year ago, half last 4"])):
        V[f"plan for the quarter, else target (even split), else {f}"] = B or v
        V[f"plan for the quarter, else {f}"] = P or v
    V["half plan or target, half average of last 4"] = half(B, a[4]) if B else a[4]
    nn = [v for v in N.values() if v is not None]
    U["average of the first 18"], U["middle one of the first 18"] = st.mean(nn), st.median(nn)
    # ---- review_candidates.md
    W = {}
    for m in (2, 3, 5, 6, 8):
        W[f"1. half target, half average of last {m}"] = half(E, a[m]) if E else a[m]
        W[f"1. half plan or target, half average of last {m}"] = half(B, a[m]) if B else a[m]
    W["2. target, else average of last 8"], W["2. plan, else average of last 8"], W["2. plan, else target, else average of last 8"] = E or a[8], P or a[8], B or a[8]
    for m in (3, 5, 6, 8): W[f"3. average of last {m} x flat prices"] = mul(a[m], up(m))
    W["3. same quarter, last 2 years x flat prices"] = mul(half(ya, R.get(q - 8)), hpi[q - 6] / half(hpi[q - 10], hpi[q - 14])) if q - 14 in hpi else None
    W["3. half target, half (last 4 x flat prices)"] = half(E, N["last 4 x flat prices"]) if E else N["last 4 x flat prices"]
    for lab, D in (("revenue", R), ("flats", F)):
        s = [D[Y - 4 * j + k] / sum(D[Y - 4 * j + i] for i in range(4)) for j in (1, 2, 3) if all(Y - 4 * j + i in D for i in range(4))]
        w = T * st.mean(s) * p4 if T and len(s) >= 2 else None
        for m in (4, 8): W[f"4. whole target x usual share of the quarter by {lab}, else average of last {m}"] = w or a[m]
    W["4. same quarter, last 3 years"] = mean(R, (q - 4, q - 8, q - 12))
    W["5. a quarter of the target, else average of last 4"] = T / 4 * p4 if T else a[4]
    s4, s8, sl = mean(sold, range(q - 7, q - 3)), mean(sold, range(q - 11, q - 3)), mean(sold, back(4))
    W["6. flats sold 4 to 7 quarters before"] = s4 * p4 if s4 else a[4]; W["6. flats sold 4 to 11 quarters before"] = s8 * p4 if s8 else a[4]
    W["6. flats sold in the last 4 quarters"] = sl * p4 if sl else a[4]; W["6. half flats sold 4 to 7 before, half average of last 4"] = half(s4 * p4, a[4]) if s4 else a[4]
    W["7. average of last 12"] = a[12]
    for m in (4, 6, 8): W[f"7. middle value of last {m}"] = st.median(R[i] for i in back(m)) if all(i in R for i in back(m)) else None
    W["8. half last quarter, half average of last 8"] = half(last, a[8])
    for m in (6, 8): W[f"8. half year ago, half average of last {m}"] = half(ya, a[m])
    al = [v for v in {**N, **U, **V}.values() if v is not None]
    W["9. average of all 54"], W["9. middle one of all 54"] = st.mean(al), st.median(al)
    lq = last / F[L] if F.get(L) else None; pa = rate(A, 4)
    S = {"flats x last quarter's revenue per flat": mul(n, lq), "year ago x growth in flats": mul(ya, n / F[q - 4]) if F.get(q - 4) else None, "flats x 8-quarter revenue per flat": mul(n, rate(F, 8)), "Echo's flats left in": mul(c[1], pa)}
    return dict(q=q, a=actual, on=on, res=res, lead=(res - on).days, n=n, src=c[4], L=L, ours=n * p, frozen={**N, **U}, plan=V, mine=W, short=S,
                late=[i for i in back(4) if rev[i][1] >= on or min(w[0] for w in cnt[i]) > on])

def run(targets=TG, allq=False, **kw):
    o = [work(q, targets, **kw) for q in sorted(cnt) if q in rev]
    return [r for r in o if r and (allq or not 2020 <= r["q"] // 4 <= 2023)]

def grade(n, w, w8, o, r):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and o < r: return "worth building"
    return "caution" if o <= .9 * r and w / n >= .5 else "skip"
RK = ["too few", "skip", "caution", "worth building"]
def one(rows, get, ours=lambda r: r["ours"]):
    use = [r for r in rows if get(r) is not None]; avg = st.mean(r["a"] for r in rows); l8 = {r["q"] for r in rows[-8:]}
    o, v = [abs(ours(r) - r["a"]) for r in use], [abs(get(r) - r["a"]) for r in use]; w = [x < y for x, y in zip(o, v)]
    return dict(n=len(use), w=sum(w), w8=sum(x for x, r in zip(w, use) if r["q"] in l8), ours=(st.mean(x / r["a"] for x, r in zip(o, use)), st.mean(o) / avg),
                riv=(st.mean(x / r["a"] for x, r in zip(v, use)), st.mean(v) / avg), lost=[name(r["q"]) for x, r in zip(w, use) if not x], close=[(name(r["q"]), (y - x) / avg) for x, y, r in zip(o, v, use)])
def word(s, i, flip=True):
    g = grade(s["n"], s["w"], s["w8"], s["ours"][i], s["riv"][i]); g1 = grade(s["n"], s["w"] - 1, s["w8"] - 1, s["ours"][i], s["riv"][i])
    return "caution" if flip and g == "worth building" and g1 != g else g
def judge(rows, keys, ours=lambda r: r["ours"]):
    names = [(k, f) for k in keys for f in rows[0][k]]
    s = {kf: one(rows, lambda r: r[kf[0]][kf[1]], ours) for kf in names}; s = {k: v for k, v in s.items() if v["n"] >= .9 * len(rows)}
    h = [min(s, key=lambda k: (s[k]["riv"][i], k[1])) for i in (0, 1)]; g = [word(s[h[i]], i) for i in (0, 1)]
    return h, s, g, min(g, key=RK.index)
MEAS = ("share of the quarter itself", "share of the average quarter")
def show(lab, rows, keys, **kw):
    h, s, g, v = judge(rows, keys, **kw); print(f"   {lab}: {v.upper()}")
    for i in (1, 0): z = s[h[i]]; print(f"      {MEAS[i]}: hardest = {h[i][1]}; ours {z['ours'][i]:.1%} against {z['riv'][i]:.1%}; won {z['w']} of {z['n']}, last 8 {z['w8']} -> {g[i]}; lost {z['lost']}")
    return h, s, g, v

FR, TE, ALL = ("frozen",), ("frozen", "plan"), ("frozen", "plan", "mine")
C, K = run(), run(FIX)
print("1. REBUILT"); old = {num(r["quarter"]): r for r in load("forecasts.csv")}; my = {r["q"]: r for r in run(allq=True)}
print(f"   quarters: mine {len(my)}, tester's {len(old)}, the same: {set(my) == set(old)}; counted {len(C)}; our formula differs in {sum(abs(my[q]['ours'] - float(old[q]['ours'])) > .011 for q in old)}")
bad = [(name(q), k) for q in old for part in ("frozen", "plan") for k, v in my[q][part].items() if (old[q][k] == "") != (v is None) or (v is not None and abs(v - float(old[q][k])) > .011)]
print(f"   the tester's rivals: {len(C[0]['frozen'])} frozen + {len(C[0]['plan'])} on plans; differences in {len(bad)} of {len(old) * 54} forecasts {bad[:4]}")

print("\n2. THE VERDICT, both measures, lower grade stands")
show("a. the 37 frozen forecasts, plans left out", C, FR); show("b. with the 17 on plans, as in the draft", C, TE); show("c. b with the 2025 target put right", K, TE); hh, ss, gg, vv = show("d. c with the reviewer's list", K, ALL)
print("   quarters changed by the correction:", [name(a["q"]) for a, b in zip(C, K) if any(a[p][k] != b[p][k] for p in ("frozen", "plan") for k in a[p])])

print("\n3. NEAR TIES: every forecast within 1.5 points of the hardest, share of the average quarter (d)")
srt = sorted(ss.items(), key=lambda x: x[1]["riv"][1]); m0 = srt[0][1]["riv"][1]
for (p, k), v in srt:
    if v["riv"][1] < m0 + .015 or v["riv"][1] < .455: print(f"      {p:6s} {k:62s} {v['riv'][1]:6.1%} won {v['w']:2d} of {v['n']} last8 {v['w8']} -> {word(v, 1, False):14s} with the one-flip rule: {word(v, 1)}")
low = [(p, k) for (p, k), v in ss.items() if min(word(v, 0), word(v, 1), key=RK.index) != "worth building"]
print(f"   of all {len(ss)} forecasts taken one by one, {len(low)} would not give 'worth building' under the one-flip rule:"); [print("      ", p, "|", k, f"{ss[p, k]['riv'][1]:.1%}, won {ss[p, k]['w']}, last8 {ss[p, k]['w8']}") for p, k in low]
print("\n   the reviewer's list, sorted"); [print(f"      {k:75s} {v['riv'][0]:7.1%} {v['riv'][1]:6.1%} won {v['w']:2d} of {v['n']} last8 {v['w8']}") for (p, k), v in srt if p == "mine"]

print("\n4. FRAGILITY")
for lab, rows, keys in (("b", C, TE), ("c", K, TE), ("d", K, ALL)):
    ch = []
    for x in rows:
        r = [z for z in rows if z is not x]; h, s, g, v = judge(r, keys)
        if v != "worth building": ch.append(f"without {name(x['q'])}: {v} (hardest {h[1][1]}, {s[h[1]]['w']} of {s[h[1]]['n']}, last8 {s[h[1]]['w8']})")
    print(f"   {lab}, one quarter left out: {ch or 'no change'}")
z = ss[hh[1]]; print("   closest wins against the hardest of d, points of the average quarter:", [f"{k} {v:.1%}" for k, v in sorted(z["close"], key=lambda t: abs(t[1])) if v > 0][:4], "; closest losses:", [f"{k} {v:.1%}" for k, v in sorted(z["close"], key=lambda t: abs(t[1])) if v <= 0][:4])
for lab, rows in (("without the 2025 land sale quarter and the four with it in the base", [r for r in K if not num("2025Q2") <= r["q"] <= num("2026Q2")]), ("without 2024Q1 to Q3", [r for r in K if not num("2024Q1") <= r["q"] <= num("2024Q3")]), ("with 2020 to 2023", run(FIX, allq=True)),
                  ("first count printed", run(FIX, first=True)), ("count at least 10 days before results", run(FIX, cut=10)), ("unseen quarters", [r for r in K if name(r["q"]) in "2017Q3 2017Q4 2018Q1 2018Q2 2018Q3 2019Q2 2019Q3 2019Q4".split()]), ("2017 to 2019", [r for r in K if r["q"] < 8080]), ("since 2024", [r for r in K if r["q"] > 8080])): show(lab, rows, ALL)

print("\n5. ECHO'S FLATS")
show("all flats, Echo's left in, everywhere (own code, same rivals but at revenue per all flats)", run(FIX, own=False), ALL)
print("   grade B, against shorter forms of our own formula:"); show("all 21", C, ("short",)); show("since 2024 (few)", [r for r in C if r["q"] > 8080], ("short",))
sf = {k: one(K, lambda r: r["mine"].get(k), lambda r: r["ours"]) for k in ()}
for k in C[0]["short"]:
    if all(r["short"].get(k) is not None for r in K):
        show(f"shorter form in our place: {k}", K, ALL, ours=lambda r, k=k: r["short"][k])

print("\n6. PAPERS AND DATES")
clean = lambda p: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", open(p, encoding="utf8", errors="replace").read()))).replace("\xa0", " "))
ok = dok = ech = need = 0; miss = []; body = {}
for p in glob.glob(str(DATA / "gpw" / "n_*.html")): body[re.search(r"_(\d+)\.html", p).group(1)] = (clean(p), re.search(r"n_(\d{4}-\d\d-\d\d)", p).group(1))
stamp = {}
for p in glob.glob(str(DATA / "gpw" / "*list_*.html")):
    for m in re.finditer(r"(\d\d)-(\d\d)-(\d{4}) \d\d:\d\d:\d\d.*?geru_id=(\d+)", open(p, encoding="utf8", errors="replace").read(), re.S): stamp[m.group(4)] = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
for r in C:
    i = r["src"].split()[-1]; t, d = body[i]; t = t[t.find("Treść raportu"):]; t = re.sub(r"(?<=\d)[ .](?=\d{3}(?!\d))", "", t)
    c = [z for z in cnt[r["q"]] if z[4] == r["src"] and z[3] == "notice"][0]; Yq = r["q"] // 4 * 4
    ytd = [sum([w for w in sorted(cnt[k]) if w[0] <= r["on"]][-1][1] for k in range(Yq, r["q"])) + c[1]] if r["q"] % 4 else []
    hit = [v for v in [c[1]] + ytd if re.search(rf"(?<!\d){int(v)}(?!\d)", t)]; ok += bool(hit); dok += stamp.get(i) == str(r["on"])
    if not hit: miss.append(name(r["q"]))
    if r["q"] >= num("2024Q1"): need += 1; ech += bool(re.search(rf"z czego {int(c[2])} .{{0,12}}to bezpośrednio przekazania Grupy Echo", t))
print(f"   counted notices: count (or the running total) stands in {ok} of {len(C)} {miss}; exchange's own time stamp gives the day used in {dok}; Echo's part printed in the same notice in {ech} of {need} since 2024")
print(f"   notice to results: {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days, middle {st.median(r['lead'] for r in C)}; base quarters not in print on the day: {[name(i) for r in C for i in r['late']] or 'none'}")
tot = lambda y, a, b: sum(rev[y * 4 + i - 1][0] for i in range(a, b + 1))
e = [(y, a, b) for y, a, b, v, s in X["read_totals"] if abs(tot(y, a, b) - v) > (.0015 if round(v, 1) != v and s[0] == "p" else .51 if v == int(v) and v > 50 else .051)]
print(f"   revenue: {len(X['read_totals'])} running totals read by eye in papers on disk; differ: {e or 'none'}; growth rates in lead lines that do not fit: {[g for g in X['growth'] if abs(tot(*g[3:6]) / tot(*g[:3]) - 1 - g[6]) > .0051] or 'none'}")
pub = " ".join(v[0] for v in body.values()); print("   earlier sales figures found in the saved notices:", sum(bool(re.search(rf"(?<!\d){v}(?!\d)", pub)) for v in sold.values()), "of", len(sold), "(the rest are totals less Echo's part)")
print("\n7. WHICH WAY IT MISSES"); g = {name(r["q"]): r["ours"] / r["a"] - 1 for r in C}
print(f"   average {st.mean(g.values()):+.1%}; largest {[(k, f'{v:+.0%}') for k, v in sorted(g.items(), key=lambda t: -abs(t[1]))[:4]]}; without the largest: {st.mean(sorted((abs(v) for v in g.values()))[:-1]):.1%} average miss as a share of the quarter")
print("\n8. HOW THIN, AND HOW MUCH IS BOOKKEEPING (hardest of d fixed unless said)")
hk = hh[1]; use = lambda rows: one(rows, lambda r: r[hk[0]][hk[1]])
print("   two more lost quarters:", grade(z["n"], z["w"] - 2, z["w8"] - 2, z["ours"][1], z["riv"][1]))
it = __import__("itertools").combinations
def pairs(rows, keys):
    o = [(name(a["q"]), name(b["q"])) for a, b in it(rows, 2) if judge([r for r in rows if r not in (a, b)], keys)[3] != "worth building"]
    return len(o), len(rows) * (len(rows) - 1) // 2
print("   any two quarters left out, hardest chosen again: not 'worth building' in %d of %d pairs (draft's list), %d of %d (d)" % (*pairs(K, TE), *pairs(K, ALL)))
for lab, q in (("the two we missed by about half or more, 2024Q2 and 2025Q1, left out", ("2024Q2", "2025Q1")),): show(lab, [r for r in K if name(r["q"]) not in q], ALL)
for lab, f in (("unseen", lambda r: name(r["q"]) in "2017Q3 2017Q4 2018Q1 2018Q2 2018Q3 2019Q2 2019Q3 2019Q4".split()), ("2017 to 2019", lambda r: r["q"] < 8080), ("since 2024", lambda r: r["q"] > 8080)):
    s = use([r for r in K if f(r)]); print(f"   {lab}: won {s['w']} of {s['n']} against the hardest of all 21")
cor = lambda a, b: st.correlation(a, b) ** 2
A1 = [r["a"] for r in C]; print(f"   share of the ups and downs of revenue explained: own flats alone {cor([r['n'] for r in C], A1):.0%}, our forecast {cor([r['ours'] for r in C], A1):.0%}, hardest simple forecast {cor([r[hk[0]][hk[1]] for r in K], A1):.0%}")
pf = [r["a"] / r["n"] / (r["ours"] / r["n"]) for r in C]; print(f"   within 10%: {sum(abs(1 / v - 1) <= .1 for v in pf)} of {len(C)}, within 20%: {sum(abs(1 / v - 1) <= .2 for v in pf)}")
f = work(num("2026Q3"), FIX)                                          # next live forecast: what has to be beaten
fr = {k: v for k, (v, d) in rev.items()}; b = lambda m: mean(fr, range(num("2026Q3") - m + 1, num("2026Q3") + 1))
p4 = sum(fr[num("2026Q3") - i] for i in range(4)) / sum((lambda w: w[1] - w[2])(max(cnt[num("2026Q3") - i], key=lambda w: w[0])) for i in range(4))
own = [max(cnt[num(q)], key=lambda w: w[0]) for q in ("2025Q4", "2026Q1", "2026Q2", "2026Q3")]; sh = sum(w[1] - w[2] for w in own) / sum(w[1] for w in own)
E4 = (3100 * sh - sum(w[1] - w[2] for w in own[1:])) * p4; print(f"   next, 2026Q4: {p4:.3f} million zloty per own flat; half target, half average of last 8: {half(E4, b(8)):.0f} million")
