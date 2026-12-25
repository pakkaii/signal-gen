"""Independent review of the Getlink test. Own code: nothing is imported from score.py.
python -I -X utf8 review.py > out_review.txt     Needs pdftotext and the local files under data/ (not committed). No web requests."""
import collections, csv, datetime as D, io, json, math, pathlib, random, re, statistics as st, subprocess, zipfile
P = pathlib.Path(__file__).resolve().parent
rows = lambda f: list(csv.DictReader(open(P / f, encoding="utf-8")))
say = print
Q = lambda s: int(s[:4]) * 4 + int(s[5]) - 1                 # quarters as whole numbers
N = lambda i: f"{i // 4}Q{i % 4 + 1}"
iso = D.date.fromisoformat

# ---------- 1. inputs, read into plain dictionaries ----------
cum = {}; kind = {}; pdate = {}
for r in rows("traffic.csv"):
    i = Q(r["period"]); cum[i] = [int(r[k]) for k in ("trucks_ytd", "cars_ytd", "trucks_ytd_last_year", "cars_ytd_last_year")]
    kind[i] = r["kind"]; pdate[i] = iso(r["printed"])
rev = {Q(r["period"]): float(r["quarter_eur_m"]) for r in rows("revenue.csv")}
rel = {Q(r["period"]): iso(r["release_date"]) for r in rows("revenue.csv")}
basis = {Q(r["period"]): r["basis"] for r in rows("revenue.csv")}
z = zipfile.ZipFile(P / "data/eurofxref-hist-2026-12-23.zip"); day = collections.defaultdict(list); lastday = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
    v = (r.get("GBP") or "").strip()
    if v and v != "N/A":
        y, m, d = map(int, r["Date"].split("-")); day[y * 4 + (m - 1) // 3].append(float(v)); lastday[y * 4 + (m - 1) // 3] = max(lastday.get(y * 4 + (m - 1) // 3, D.date(1, 1, 1)), D.date(y, m, d))
fx = {i: len(v) / sum(v) for i, v in day.items()}            # euros per pound
gap = max(abs(fx[Q(r["period"])] - float(r["eur_per_gbp"])) for r in rows("fx_quarterly.csv"))
say(f"EXCHANGE RATE: {len(rows('fx_quarterly.csv'))} quarterly averages rebuilt from the central bank's file, largest gap {gap:.6f}")

# ---------- 2. forecasts ----------
def cnt(i):
    if i not in cum: return None
    if i % 4 == 0: return cum[i]
    return [a - b for a, b in zip(cum[i], cum[i - 1])] if i - 1 in cum else None
def fc(i, w=2.0, s=0.5, R=rev, extra=None):
    """every forecast for quarter i, from what was out on the notice's day. used: the latest date of any input."""
    if extra: day0 = extra
    elif kind.get(i) == "notice": day0 = pdate[i]
    else: return None
    if i not in rel or day0 >= rel[i] or cnt(i) is None: return None
    ok = lambda j: j in R and rel[j] < day0
    if not all(ok(j) for j in (i - 1, i - 4, i - 5, i - 8)): return None
    cur = lambda j: (1 - s) + s * fx[j] / fx[j - 4]
    gr = lambda j, ww: (lambda c: (ww * c[0] + c[1]) / (ww * c[2] + c[3]))(cnt(j))
    def price(j, ww=w): return R[j] / R[j - 4] / cur(j) / gr(j, ww) if ok(j) and ok(j - 4) and cnt(j) else None
    a, b = R[i - 4], R[i - 1]; o = {"last_quarter": b, "year_ago": a, "avg_two_years": (a + R[i - 8]) / 2, "year_ago_fx": a * cur(i)}
    o["year_ago_x_growth"] = a * b / R[i - 5]; o["year_ago_fx_x_growth"] = a * cur(i) * b / R[i - 5] / cur(i - 1)
    o["all_vehicles"] = a * cur(i) * gr(i, 1); o["S1"] = a * cur(i) * gr(i, w)
    p = [price(i - k) for k in range(1, 5)]
    if p[0] is None: return None
    o["MAIN"] = o["S1"] * p[0]
    if None not in p: o["S2"] = o["S1"] * sum(p) / 4
    c, l = cnt(i), cnt(i - 1)
    if l: o["S3"] = b * (w * c[0] + c[1]) / (w * l[0] + l[1]) * ((1 - s) + s * fx[i] / fx[i - 1])
    # ----- added by the reviewer, after the score: information only -----
    q1 = price(i - 1, 1.0); past = [x for x in (price(i - k, 1.0) for k in range(1, 60)) if x]; four = [price(i - k, 1.0) for k in range(1, 5)]
    o["r_allveh_latest_price"] = o["all_vehicles"] * q1
    if None not in four: o["r_allveh_4q_price"] = o["all_vehicles"] * sum(four) / 4
    o["r_allveh_all_past_price"] = o["all_vehicles"] * sum(past) / len(past)
    o["r_allveh_middle_past_price"] = o["all_vehicles"] * st.median(past)
    y = price(i - 4, 1.0)
    if y: o["r_allveh_price_same_quarter_last_year"] = o["all_vehicles"] * y
    o["r_price_without_counts"] = a * cur(i) * p[0]
    g4 = [R[i - k] / R[i - k - 4] for k in range(1, 5) if ok(i - k - 4)]; o["r_year_ago_x_avg_growth_4q"] = a * sum(g4) / len(g4)
    o["r_year_ago_fx_x_3pct"] = a * cur(i) * 1.03; o["r_year_ago_x_3pct"] = a * 1.03
    for k in (1, 2, 3, 4): o[f"r_allveh_plus_{k}pct"] = o["all_vehicles"] * (1 + k / 100)
    o["used"] = max([lastday[i], lastday[i - 1], pdate[i] if not extra else day0] + [rel[j] for j in (i - 1, i - 4, i - 5, i - 8)] + [pdate[j] for j in (i - 1,) if i % 4 and j in pdate])
    o["day0"] = day0; return o
F = {i: f for i in sorted(rev) if i >= 2016 * 4 and (f := fc(i))}
OURS = ["MAIN", "S1", "S2", "S3"]; PLAIN = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_fx", "year_ago_fx_x_growth"]; RIV = PLAIN + ["all_vehicles"]
C = [i for i in F if not 2020 <= i // 4 <= 2023]
ms = lambda i, n, G=F, R=rev: abs(G[i][n] / R[i] - 1) * 100
av = lambda ps, n, G=F, R=rev: sum(ms(i, n, G, R) for i in ps) / len(ps)
won = lambda ps, b, a="MAIN", G=F, R=rev: sum(ms(i, a, G, R) < ms(i, b, G, R) for i in ps)

per = {Q(r["period"]): r for r in rows("periods.csv")}; same = tot = 0; big = 0
for i, r in per.items():
    for n in OURS + RIV:
        if r[n] == "": continue
        tot += 1; g = abs(F[i][n] - float(r[n])); big = max(big, g); same += g < .0501
say(f"FORECASTS: {same} of {tot} agree with periods.csv, largest gap EUR {big:.3f}m (the file is rounded to 0.1); periods equal: {sorted(per) == sorted(F)}")
lines = [l.split() for l in open(P / "out_first.txt", encoding="utf-8")]; ord_ = OURS + RIV; ok = n_ = 0; mx = 0
for l in lines:
    if l and re.fullmatch(r"\d{4}Q\d", l[0]) and len(l) == 14:
        for n, v in zip(ord_, l[3:]): n_ += 1; g = abs((F[Q(l[0])][n] / rev[Q(l[0])] - 1) * 100 - float(v[:-1])); mx = max(mx, g); ok += g < .0051
say(f"MISSES in out_first.txt: {ok} of {n_} agree, largest gap {mx:.4f} points")
sets = {"COUNTED": C, "last 8": C[-8:], "all quarters": list(F), "2020 to 2023": [i for i in F if i not in C]}; cur_ = None; ok = n_ = 0
for l in open(P / "out_first.txt", encoding="utf-8"):
    m = re.match(r"== (\w+ ?\w*(?: to 2023)?)", l)
    if l.startswith("== apart"): cur_ = None
    elif m: cur_ = next((v for k, v in sets.items() if l[3:].startswith(k)), None)
    m = re.match(r"\s+(\w+)\s+n=\s*(\d+) average miss\s+([\d.]+)%\s+against (\w+): won\s+(\d+)\s+against (\w+): won\s+(\d+)", l)
    if m and cur_:
        n = m[1]; t = [int(m[2]) == len(cur_), abs(av(cur_, n) - float(m[3])) < .0051, won(cur_, m[4], n) == int(m[5]), won(cur_, m[6], n) == int(m[7])]; ok += sum(t); n_ += 4
say(f"SCORE LINES in out_first.txt: {ok} of {n_} agree")
late = [N(i) for i in F if F[i]["used"] > F[i]["day0"]]; say(f"LOOK-AHEAD: forecasts using anything dated after the notice: {late or 'none'}; notice on or after the revenue day: {[N(i) for i in F if F[i]['day0'] >= rel[i]] or 'none'}")
say("   last rate of the quarter is on or before the notice in", sum(lastday[i] <= pdate[i] for i in F), "of", len(F), "; days from notice to revenue, counted:", sorted((rel[i] - pdate[i]).days for i in C))

# ---------- 3. saved documents ----------
def txt(f): return subprocess.run(["pdftotext", "-enc", "UTF-8", "-table", str(P / "data/pdf" / f), "-"], capture_output=True).stdout.decode("utf-8", "replace").replace("\f", "")
MON = "january february march april may june july august september october november december".split(); MF = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
def dated(t):
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th|er)?\s+(" + "|".join(MON + MF) + r")\s+(20\d\d)", t[:3000], re.I); k = m[2].lower(); return D.date(int(m[3]), (MON if k in MON else MF).index(k) + 1, int(m[1]))
big_ = lambda l: [int(re.sub(r"\D", "", x)) for x in re.findall(r"(?<![\d.,])\d{1,3}(?:[,\u202f\u00a0 ]\d{3})+(?!\d)", l)]
sayq = collections.Counter(); bad = []
for r in rows("traffic.csv"):
    f = r["document"].split("/")[-1]; i = Q(r["period"])
    if not f.startswith("FC"): sayq["not on disk (Quartr)"] += 1; continue
    t = txt(f)
    if r["kind"] == "notice":
        four = [v for l in t.splitlines() if len(v := big_(re.sub(r"\s{2,}", " | ", l))) == 4]
        tr, ca = four[0], [sum(c) for c in zip(*four[1:])]; got = [tr[2], ca[2], tr[3], ca[3]]
        g = got == cum[i] and dated(t) == pdate[i] and f.split("_")[1][:8] == pdate[i].strftime("%Y%m%d")
        sayq["notices: four counts and the printed date read again and equal" if g else "notice DIFFERS"] += 1
        if not g: bad.append((r["period"], got, cum[i], dated(t)))
        months = tr[0] if i % 4 else None
    else:
        want = cum[i]; have = set(x for l in t.splitlines() for x in big_(re.sub(r"\s{2,}", " | ", l)))
        pairs = lambda v: v in have or any(v - x in have for x in have) or any(v - x - y in have for x in have for y in have if x + y < v)
        now = want[0] in have and pairs(want[1]); old = want[2] in have and pairs(want[3]) or i - 4 in cum and cum[i - 4][:2] == want[2:]
        g = now and old; sayq["revenue releases: counts found, passenger vehicles as a sum" if g else "release to look at"] += 1
        if not g: bad.append((r["period"], "release", want))
say("\nTRAFFIC, 47 rows:", dict(sayq), "\n   to look at:", bad or "none")
t = txt("FCBWR088670_20151022.pdf"); say("   nine months of 2015: the release prints 2,204,022 cars (+2%):", "2,204,022" in t, "; half-year + third quarter = 1,159,863 + 864,159 =", 1159863 + 864159, "; the October 2016 notice repeats 2,024,022:", "2,024,022" in txt("FCBWR096062_20161010.pdf"))
links = sum(cum[i][2:] == cum[i - 4][:2] for i in cum if i - 4 in cum); say(f"   last year's count equals the count printed a year earlier in {links} of {sum(i - 4 in cum for i in cum)}:", [(N(i), cum[i][2:], cum[i - 4][:2]) for i in cum if i - 4 in cum and cum[i][2:] != cum[i - 4][:2]])

files = sorted(f.name for f in (P / "data/pdf").glob("*.pdf")); first = {}; again = collections.defaultdict(set)
for f in files:
    if not re.search(r"_\d{4}(01|04|07|10)(1[7-9]|2\d)", f): continue
    t = txt(f); d = D.date(int(f[12:16]), int(f[16:18]), int(f[18:20])) ; q0 = d.year * 4 + (d.month - 1) // 3 - 1; blocks = t.splitlines()
    for l in blocks:
        if not re.match(r"\W*(?:eurotunnel )?shuttles?(?: ser\w+)?(?:\s|$)", l, re.I) and not re.match(r"\W*(?:services? )?navettes", l, re.I): continue
        v = [float(x.replace(",", ".")) for x in re.findall(r"(?<![\d.,])\d{2,3}(?:[.,]\d)?(?![\d%.,])", l)]
        if len(v) >= 3:
            for i in (q0, q0 - 1) :
                if i in rev and v[0] == rev[i] and i == q0: first[i] = f; again[i - 4].add((v[-1], f)); again[("cc", i - 4)].add(v[1])
c = collections.Counter(); bad = []
for i in rev:
    if i in first: c["printed in the release of the day, read again"] += 1
    elif any(a[0] == rev[i] for a in again[i]): c["read again in the 'published' column a year later"] += 1
    else: c["not on disk as a printed quarter"] += 1; bad.append(N(i) + " " + basis[i])
say(f"\nREVENUE, {len(rev)} rows:", dict(c), "\n   not on disk:", bad)
pr = [(i, a) for i in first for a in {x[0] for x in again[i]}]
say(f"   first print against the 'published' column a year later: {sum(abs(a - rev[i]) < 1e-9 for i, a in pr)} of {len(pr)} equal; others:", [(N(i), rev[i], a) for i, a in pr if a != rev[i]])
dd = sum(rel[i] == D.date(int(f[12:16]), int(f[16:18]), int(f[18:20])) == dated(txt(f)) for i, f in first.items()); say(f"   release date = file name = date printed in the document: {dd} of {len(first)}")
year = {2014: 526.7, 2015: 579.7, 2018: 636.4, 2019: 629.9, 2020: 521.4, 2021: 476.6, 2022: 732, 2023: 726, 2024: 727, 2025: 738}
say("   quarters less the year printed in the saved releases:", {y: round(sum(rev[y * 4 + k] for k in range(4)) - v, 1) for y, v in year.items()})
nine = {2016: 467.3, 2017: 464.0}; say("   three quarters less the nine months:", {y: round(sum(rev[y * 4 + k] for k in range(3)) - v, 1) for y, v in nine.items()})
say("   counted quarters by basis:", dict(collections.Counter(basis[i] for i in C)))
say("   year-ago figure at the new rate (printed only with the revenue): used in no forecast; the forecasts match with first prints only")
say("   22 January 2019 was a", D.date(2019, 1, 22).strftime("%A") + "; the notice says 'Thursday 22 January 2019'. The Thursday was the 24th, so the lead for Q4 2018 is 12 or 14 days")
nd = {r["url"].split("/")[-1]: r["last_modified"] for r in rows("requests_log.csv") if r["last_modified"]}; import email.utils as eu
n = [(N(i), eu.parsedate_to_datetime(nd[u]).date()) for i in C for u in [next(r["document"].split("/")[-1] for r in rows("traffic.csv") if r["period"] == N(i))]]
say("   store's saved date before the revenue:", sum(d < rel[Q(p)] for p, d in n), "of", len(n), "; same day as the notice:", sum(d == pdate[Q(p)] for p, d in n), "; not:", [(p, str(d)) for p, d in n if d != pdate[Q(p)]])

# ---------- 4. verdict ----------
H = "all_vehicles"; L8 = C[-8:]; M = [i for i in C if i // 4 >= 2024]; E = [i for i in C if i // 4 < 2020]
say("\nVERDICT TESTS against", H)
W = won(C, H); k = math.ceil(.7 * len(C) - 1e-9); say(f"   {W} of {len(C)} = {W / len(C):.1%}; bar {k}; wins that may flip before the 70% bar fails: {W - k}; so {W - k + 1} flip fails it. {W - 1} of {len(C)} = {(W - 1) / len(C):.1%}")
say("   smallest winning margins, points:", [(N(i), round(ms(i, H) - ms(i, "MAIN"), 3)) for i in sorted(C, key=lambda i: ms(i, H) - ms(i, "MAIN")) if ms(i, H) > ms(i, "MAIN")][:4], "  smallest losses:", [(N(i), round(ms(i, "MAIN") - ms(i, H), 3)) for i in sorted(C, key=lambda i: ms(i, "MAIN") - ms(i, H)) if ms(i, H) <= ms(i, "MAIN")][:3])
def show(t, ps):
    h = min(RIV, key=lambda n: av(ps, n)); np = min(PLAIN, key=lambda n: av(ps, n))
    say(f"   {t:34s} n={len(ps):2d} ours {av(ps, 'MAIN'):.2f}% | {H} {av(ps, H):.2f}%, won {won(ps, H)} ({won(ps, H) / len(ps):.0%}), {1 - av(ps, 'MAIN') / av(ps, H):.0%} smaller | hardest here {h} {av(ps, h):.2f}%, won {won(ps, h)} ({won(ps, h) / len(ps):.0%}) | hardest without counts {np} {av(ps, np):.2f}%, won {won(ps, np)}")
worst = max(C, key=lambda i: av([j for j in C if j != i], "MAIN") / av([j for j in C if j != i], H))
drop = lambda *a: [i for i in C if N(i) not in a]
for t, ps in [("counted", C), ("last 8", L8), ("2024 on", M), ("2016 to 2019", E), ("all 35", list(F)), ("2020 to 2023", [i for i in F if i not in C]), ("without most influential " + N(worst), drop(N(worst))), ("without Q3 2024, Q3 2026", drop("2024Q3", "2026Q3")), ("without Q1, Q2, Q4 2019", drop("2019Q1", "2019Q2", "2019Q4")), ("without 2016", drop("2016Q3", "2016Q4")),
              ("without any 'quoted' or 'difference'", [i for i in C if basis[i] == "printed"]), ("without Q4 2018, Q2 2019 (store date)", drop("2018Q4", "2019Q2")), ("last 12", C[-12:])] + [(f"quarter {q + 1} of the year", [i for i in C if i % 4 == q]) for q in range(4)]: show(t, ps)
one = [(won([j for j in C if j != i], H), N(i)) for i in C]; say("   leave one out: wins of 22 from", min(one), "to", max(one)[0], "; two out, share of pairs keeping 70%:", round(sum((lambda ps: won(ps, H) >= .7 * len(ps))([j for j in C if j not in (a, b)]) for x, a in enumerate(C) for b in C[x + 1:]) / (len(C) * (len(C) - 1) / 2), 2))
p = sum(math.comb(23, j) for j in range(W, 24)) / 2 ** 23; say(f"   chance of {W} or more of 23 with a fair coin: {p:.3f}")

# ---------- 5. rivals built by the reviewer, information only ----------
say("\nEXTRA RIVALS (after the score; none can decide)      miss | ours closer of 23 | last 8 miss | ours closer of 8 | 2024 on")
for n in [H, "S2"] + sorted({k for f in F.values() for k in f if k.startswith("r_")}):
    ps = [i for i in C if n in F[i]]; say(f"   {n:40s} n={len(ps)} {av(ps, n):5.2f}% | {won(ps, n):2d} | {av(L8, n):.2f}% | {won(L8, n)} | {av(M, n):.2f}%, {won(M, n)} of 11")
say("   ours: 1.61% | last 8", f"{av(L8, 'MAIN'):.2f}% | 2024 on {av(M, 'MAIN'):.2f}%")
say("   price growth known on the day, all past quarters averaged (one weight for all vehicles):", {N(i): round((F[i]["r_allveh_all_past_price"] / F[i][H] - 1) * 100, 1) for i in C if i in (C[0], C[6], C[12], C[-1])})
say("\nWHERE THE EDGE COMES FROM (average miss, counted quarters)")
for t, a in [("year ago with the pound", "year_ago_fx"), ("+ counts", "S1"), ("+ price step, no counts", "r_price_without_counts"), ("+ both (ours)", "MAIN")]: say(f"   {t:28s} {av(C, a):.2f}%   2016-19 {av(E, a):.2f}%   2024 on {av(M, a):.2f}%")
a, b, c_, d = (av(C, x) for x in ("year_ago_fx", "S1", "r_price_without_counts", "MAIN")); say(f"   from {a:.2f} to {d:.2f}: counts {((a - b) + (c_ - d)) / 2:.2f} points, price {((a - c_) + (b - d)) / 2:.2f} (average of the two orders). From the hardest rival {av(C, H):.2f}: truck weight {av(C, H) - b:.2f}, price {b - d:.2f}")

# ---------- 6. the 2018 quarters ----------
G = dict(F)
for p_, d0 in (("2018Q2", D.date(2018, 7, 11)), ("2018Q3", D.date(2018, 10, 11))): G[Q(p_)] = fc(Q(p_), extra=d0)
C2 = sorted(C + [Q("2018Q2"), Q("2018Q3")]); h2 = min(RIV, key=lambda n: av(C2, n, G)); w2 = won(C2, h2, G=G)
say(f"\nWITH Q2 AND Q3 2018 (assumed dates): {w2} of 25 ({w2 / 25:.0%}) against {h2}, {av(C2, 'MAIN', G):.2f}% v {av(C2, h2, G):.2f}%; one flip {(w2 - 1) / 25:.0%}, two flips {(w2 - 2) / 25:.0%}")
J = dict(F); [J.update({Q(p_): fc(Q(p_), extra=d0)}) for p_, d0 in (("2016Q1", D.date(2016, 4, 11)), ("2016Q2", D.date(2016, 7, 11)))]; C3 = sorted(C + [Q("2016Q1"), Q("2016Q2")])
say(f"WITH Q1 AND Q2 2016 (no such notices were printed; assumed dates): {won(C3, H, G=J)} of 25, {av(C3, 'MAIN', J):.2f}% v {av(C3, H, J):.2f}%;", {N(i): [round((J[i][n] / rev[i] - 1) * 100, 2) for n in ("MAIN", H)] for i in C3[:2]})
idx = {m: sorted(set(re.findall(r"FCBWR\d+_(\d{8})\.pdf", (P / f"data/idx/BWR_2018_{m}_.html").read_text("latin-1")))) for m in ("04", "10")}; say("   store's 2018 folders: October holds files dated", idx["10"][0], "to", idx["10"][-1], "; July answered 404 in the request log:", sum(r["status"] == "404" and "2018/07" in r["url"] for r in rows("requests_log.csv")), "times")

# ---------- 7. noise ----------
random.seed(7); rd = [i for i in rev if rev[i] == int(rev[i]) and (i >= Q("2022Q4")) or basis[i] == "difference" and i < Q("2018Q1")]; keep = []
for _ in range(8000):
    R = dict(rev)
    for i in rd: R[i] += random.uniform(-.5, .5)
    G_ = {i: fc(i, R=R) for i in C}; keep.append((won(C, H, G=G_, R=R), won(L8, H, G=G_, R=R)))
say(f"\nROUNDING redrawn 8,000 times ({len(rd)} whole-million figures): 70% kept in {sum(a > 16 for a, _ in keep) / 8000:.0%}; five of the last 8 in {sum(b > 4 for _, b in keep) / 8000:.0%}")
w = [sum(abs(F[i]["MAIN"] * (1 + random.gauss(0, .01)) / rev[i] - 1) * 100 < ms(i, H) for i in C) for _ in range(5000)]; say(f"1% RANDOM ERROR: 70% kept in {sum(x > 16 for x in w) / 5000:.0%}; at least half won in {sum(x > 11 for x in w) / 5000:.0%}")
for b in (-1, -.5, .5, 1): say(f"   ours {b:+}% throughout: won {sum(abs(F[i]['MAIN'] * (1 + b / 100) / rev[i] - 1) * 100 < ms(i, H) for i in C)} of 23, last 8 {sum(abs(F[i]['MAIN'] * (1 + b / 100) / rev[i] - 1) * 100 < ms(i, H) for i in L8)}")

# ---------- 8. files opened, personal details ----------
ck = collections.Counter(json.load(open(P / "data/checked.json")).values()); say("\nFILES OPENED in the store:", sum(ck.values()), "; not Getlink's:", ck["other"], "; without readable text:", ck["no text"])
tr = subprocess.run(["git", "ls-files", "."], cwd=P, capture_output=True, text=True).stdout.split(); pat = re.compile("ka" + r"iji|gma" + r"il|App" + r"Data|[A-Za-z]:[\\/]Us" + r"ers|[\w.]+@[\w.]+\.\w+", re.I); hit = collections.Counter()
for f in tr:
    for m in pat.findall((P / f).read_text("utf-8", "replace")): hit[f + ": " + ("the project's public commit address" if "noreply" in m else "FOUND")] += 1
say("PERSONAL DETAILS in", len(tr), "committed files:", dict(hit)); f = 1.0 + .5 * (fx[Q("2026Q4")] / fx[Q("2025Q4")] - 1)
pg = rev[Q("2026Q3")] / rev[Q("2025Q3")] / (.5 + .5 * fx[Q("2026Q3")] / fx[Q("2025Q3")]); c = cnt(Q("2026Q3")); pg /= (2 * c[0] + c[1]) / (2 * c[2] + c[3]); say(f"Q4 2026 with no growth in vehicles: EUR {155 * f * pg:.1f}m")
