"""Independent review of c_murapol, 2 January 2027. Own code, written from frozen_choices.json and frozen_amendment.json; score.py is never imported.
Prints averages, wins and verdicts only. Quarter-by-quarter detail goes to data/review_detail.txt (ignored by git: private-use tables).
Run from this folder:  ../../.venv/Scripts/python -I -X utf8 review.py > out_review.txt"""
import csv, datetime as dt, html, itertools, pathlib, re, statistics as st, subprocess
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
day = dt.date.fromisoformat
detail = open(DATA / "review_detail.txt", "w", encoding="utf8")
note = lambda *a: print(*a, file=detail)
def table(name): return list(csv.DictReader(open(DATA / name, encoding="utf8")))
def num(quarter): y, k = quarter.split("Q"); return 4 * int(y) + int(k) - 1
def name(i): return f"{i // 4}Q{i % 4 + 1}"
def text(path):
    t = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", open(path, encoding="utf8", errors="replace").read())
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
def joined(t): return re.sub(r"(?<![\d.,])(\d{1,2})[ .](?=\d{3}(?!\d))", r"\1", t)

# ---------------------------------------------------------------- 1. inputs, read again from the saved pages
print("1. INPUTS")
src = open(DATA / "fin/mur_q2.html", encoding="utf8").read()
tab = re.search(r'(?s)<table class="report-table.*?</table>', src)[0]
strip = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
lines = re.findall(r"(?s)<tr.*?</tr>", tab)
heads = [strip(x)[:7].replace("/", "") for x in re.findall(r"(?s)<th.*?</th>", lines[0]) if re.match(r"20\d\d/Q", strip(x))]
days = re.findall(r"20\d\d-\d\d-\d\d", strip(lines[1]))
money = [int(re.sub(r"\D", "", strip(x))) / 1000 for x in re.findall(r'(?s)<span class="value">(.*?)</span>\s*</span>|<span class="value">(.*?)</span>', lines[2]) for x in [x[0] or x[1]]]
page = {num(a): (c, day(b)) for a, b, c in zip(heads, days, money)}
REV = {num(r["quarter"]): (float(r["revenue"]), day(r["results_date"])) for r in table("revenue.csv")}
assert len(heads) == len(days) == len(money)
print(f"  revenue and results days read again from the saved page: {sum(page.get(q) != v for q, v in REV.items())} of {len(REV)} differ")
COUNT = {}
for r in table("counts.csv"): COUNT.setdefault(num(r["quarter"]), []).append((day(r["printed"]), float(r["flats"]), r["kind"], r["source"]))
newest = lambda q, on: max((x for x in COUNT.get(q, []) if x[0] <= on), default=None, key=lambda x: x[0])

ok, bad = 0, []
counted = [q for q in COUNT if q in REV and q // 4 >= 2024 and any(x[2] == "notice" for x in COUNT[q])]
listed = {}
for f in (DATA / "lists").glob("MUR_*.html"):
    for m in re.finditer(r'href="(?:https://www\.biznesradar\.pl)?/a/(\d+),[^"]+"(?:(?!href="/a/).){0,6000}?(20\d\d-\d\d-\d\d) \d\d:\d\d:\d\d', f.read_text(encoding="utf8", errors="replace"), re.S): listed.setdefault(m[1], m[2])
for q in sorted(counted):
    d, n, _, s = [x for x in COUNT[q] if x[2] == "notice"][-1]; t = joined(text(DATA / s)); head = t[t.find("Strona główna"):][:1500] if s.startswith("si/") else t[:9000]
    dated = (d.strftime("%d.%m.%Y") in head) if s.startswith("si/") else d.isoformat() in head
    if not s.startswith("si/"): dated = dated and listed.get(re.search(r"a_?(\d+)", s)[1], d.isoformat()) == d.isoformat()
    k = q % 4; before = sum(newest(j, d)[1] for j in range(q - k, q)); private = [m.start() for m in re.finditer(r"detaliczn", t)]
    near = lambda v: any(any(abs(m.start() - p) < 250 for p in private) for m in re.finditer(rf"(?<!\d){int(v)}(?!\d)", t))
    how = "the quarter itself" if near(n) else "the running total less earlier quarters" if near(n + before) else None
    lead = (REV[q][1] - d).days; good = dated and how and lead >= 5; ok += bool(good); bad += [] if good else [name(q)]
    note("proof", name(q), d, s, "dated" if dated else "NOT DATED", how, "lead", lead)
print(f"  counted quarters whose saved page shows the day, the count of private buyers' flats and a lead of at least 5 days: {ok} of {len(counted)}; not proven: {bad or 'none'}")
t = joined(text(next((DATA / "si").glob("20240409*"))))
q1 = [x for x in COUNT[num("2024Q1")]]
pages = [p for p in [*(DATA / "art").glob("*.html"), *(DATA / "si").glob("2*.html"), *(DATA / "lists").glob("*.html")] if re.search(rf"(?<!\d){int(q1[0][1])}(?!\d) ?lokal", joined(text(p)))]
print(f"  January to March 2024: the saved page of 9 April 2024 names Murapol: {'Murapol' in t}; gives flats handed over: {bool(re.search('przekaza', t[t.find('Murapol poinformowa'):][:400]))}; "
      f"earliest day on which a saved page shows the count: {min(d for p in pages for d in [dt.datetime.strptime(re.search(r'20[0-9]{6}', p.name)[0], '%Y%m%d').date() if p.parent.name == 'si' else day(listed.get(re.sub(r'[^0-9]', '', p.stem), '2099-01-01'))])} (results: {REV[num('2024Q1')][1]}) -> rightly left out")

# ---------------------------------------------------------------- 2. forecasts, own code
TARGET = {}
for r in table("targets.csv"): TARGET.setdefault(int(r["year"]), []).append((day(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
PLAN = {}
for r in table("quarter_plans.csv"): PLAN.setdefault(num(r["quarter"]), []).append((day(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
FUND = [(day(r["signed"]), float(r["sum"]), day(r["end"]), day(r["printed"])) for r in table("prs.csv")]
PRICE = {num(r["TIME_PERIOD"].replace("-", "")): float(r["OBS_VALUE"]) for r in csv.DictReader(open(H.parent / "c_dom_tvs_hypoport/data/hpi_pl_new.csv", encoding="utf8")) if r["OBS_VALUE"]}
mean = lambda v: sum(v) / len(v)
GROWTH_NEEDS = 4                                             # "yearly growth" wants four full quarters a year earlier, as in the frozen scorer; 2 is the other reading of the frozen words (shown below)
def mix(a, b): return None if a is None or b is None else (a + b) / 2

class Day:
    """What was in print on one day: results of earlier days only, counts up to and including the day."""
    def __init__(s, on): s.on = on; s.rev = {q: v for q, (v, d) in REV.items() if d < on}
    def flats(s, q): x = newest(q, s.on); return x and x[1]
    def avg(s, last, most, least):
        for m in range(most, least - 1, -1):
            if all(last - i in s.rev for i in range(m)): return mean([s.rev[last - i] for i in range(m)])
    def per_flat(s, last, sizes=(4, 3, 2)):
        for m in sizes:
            k = [last - i for i in range(m)]
            if all(i in s.rev and s.flats(i) for i in k): return sum(s.rev[i] for i in k) / sum(s.flats(i) for i in k), m
        return None, None

def guesses(q, on):
    """-> (revenue per flat, every simple forecast by its frozen name, shorter forms per flat). The new count is not an argument: none of the simple forecasts can use it."""
    d = Day(on); L = max(i for i in d.rev if i < q); R = d.rev.get; pf, size = d.per_flat(L); year, k = divmod(q, 4)
    ya = R(q - 4); last = R(L); A = {m: d.avg(L, m, low) for m, low in ((2, 2), (3, 2), (4, 2), (5, 3), (6, 3), (8, 4))}
    up1 = PRICE[q - 6] / PRICE[q - 10]; up4 = PRICE[q - 6] / mean([PRICE[q - 6 - i] for i in (1, 2, 3, 4)])
    first = {"last quarter": last, "year ago": ya, "year ago x latest growth": ya * last / R(L - 4) if R(L - 4) else None,
             "average of last 3": A[3], "average of last 4": A[4], "average of last 6": A[6], "half last, half year ago": mix(last, ya),
             "same quarter, last 2 years": mix(ya, R(q - 8)) or ya, "half year ago, half last 4": mix(ya, A[4]), "year ago x flat prices": ya * up1, "last 4 x flat prices": A[4] * up4}
    past = d.avg(L - 4, 4, GROWTH_NEEDS); first["year ago x yearly growth"] = ya * A[4] / past if past else None
    told = [x for x in TARGET.get(year, []) if x[0] <= on]; even = season = None
    if told:
        done = [d.flats(year * 4 + i) if year * 4 + i in d.rev else None for i in range(k)]
        if None not in done:
            left = max(max(told)[1] - sum(done), 0); even = left / (4 - k) * pf
            ly = [d.flats(year * 4 - 4 + i) if year * 4 - 4 + i in d.rev else None for i in range(k, 4)]
            if None not in ly: season = left * ly[0] / sum(ly) * pf
    for label, g in (("even split", even), ("last year's split", season)):
        for other in ("year ago", "average of last 4", "same quarter, last 2 years"): first[f"target ({label}), else {other}"] = g or first[other]
    more = {f"average of last {m}": A[m] for m in (2, 5, 8)}
    for other, v in (("last quarter", last), ("average of last 3", A[3]), ("average of last 6", A[6]), ("average of last 8", A[8]), ("last 4 x flat prices", first["last 4 x flat prices"]), ("half year ago, half last 4", first["half year ago, half last 4"])):
        more[f"target (even split), else {other}"] = even or v
    for m in (3, 4, 6, 8):
        more[f"half target, half average of last {m}"] = mix(even, A[m]) or A[m]
        if m != 4: more[f"half year ago, half average of last {m}"] = mix(ya, A[m])
    more["half target, half year ago"] = mix(even, ya) or mix(ya, A[4])
    more["target at last quarter's revenue per flat, else average of last 4"] = even / pf * last / d.flats(L) if even else A[4]
    more["target x flat prices, else average of last 4"] = even * up4 if even else A[4]
    share = [R((year - j) * 4 + k) / mean([R((year - j) * 4 + i) for i in range(4)]) for j in (1, 2, 3) if all((year - j) * 4 + i in d.rev for i in range(4))]
    more["average of last 4 x usual season"] = A[4] * (mean(share) if share else 1)
    a, b = [R(year * 4 - 4 + i) for i in range(4)], [R(year * 4 + i) for i in range(k)]
    more["last year's revenue less what is done, split evenly"] = max(sum(a) - sum(b), 0) / (4 - k) if None not in a + b else A[4]
    run = list(itertools.takewhile(lambda v: v is not None, (R(L - i) for i in range(6))))
    more["weighted average, half as much weight each quarter back"] = sum(v / 2 ** i for i, v in enumerate(run)) / sum(1 / 2 ** i for i in range(len(run)))
    p = max((x for x in PLAN.get(q, []) if x[0] <= on), default=None); p = p and p[1] * pf
    more["plan for the quarter, else target (even split), else average of last 4"] = p or even or A[4]
    more["half plan or target, half average of last 4"] = mix(p or even, A[4]) or A[4]
    have = [v for v in first.values() if v is not None]; more["average of the first 18"], more["middle one of the first 18"] = mean(have), st.median(have)
    assert len(first) == 18
    def falls(j):                                             # part of the contracts with rental funds, announced by this day, that falls in quarter j
        lo, hi = dt.date(j // 4, j % 4 * 3 + 1, 1), dt.date((j + 1) // 4, (j + 1) % 4 * 3 + 1, 1)
        return sum(v * max((min(hi, e + dt.timedelta(1)) - max(lo, s)).days, 0) / ((e - s).days + 1) for s, v, e, pr in FUND if pr <= on)
    c4, cy = falls(q) - mean([falls(L - i) for i in range(4)]), falls(q) - falls(q - 4)          # zero where no contract was known
    funds = {"average of last 4 + change in rental-fund contracts": max(A[4] + c4, 0), "year ago + change in rental-fund contracts": max(ya + cy, 0),
             "target (even split), else average of last 4, + change in rental-fund contracts": max((even or A[4]) + c4, 0),
             "half year ago, half last 4, + change in rental-fund contracts": mix(max(ya + cy, 0), max(A[4] + c4, 0))}
    short = {"last year's revenue x growth in flats": ya / d.flats(q - 4), "last quarter's revenue per flat": last / d.flats(L)}
    return dict(per=pf, size=size, L=L, rivals=first | more, funds=funds, short=short, even=even, season=season, ya=ya, A=A, plan=p)

def rows(extra=None, correction=0):
    out = []
    for q in sorted(COUNT):
        x = [(a, b) for a, b, kind, _ in COUNT[q] if kind == "notice"] + ([extra[1]] if extra and extra[0] == q else [])
        x = [y for y in x if q in REV and (REV[q][1] - y[0]).days >= 5]
        if not x: continue
        on, n = max(x); g = guesses(q, on); out.append(dict(q=q, on=on, n=n, actual=REV[q][0], ours=n * g["per"], lead=(REV[q][1] - on).days, **g))
    return [r for r in out if not 2020 <= r["q"] // 4 <= 2023]

def misses(R, get, of_quarter):
    m = mean([r["actual"] for r in R]); return [abs(get(r) - r["actual"]) / (r["actual"] if of_quarter else m) for r in R]
def score(R, of_quarter, key="rivals", ours=lambda r: r["ours"]):
    """the hardest simple forecast, and the grade by the frozen bar"""
    names = [k for k in R[0][key] if sum(r[key].get(k) is not None for r in R) >= .9 * len(R)]
    m = mean([r["actual"] for r in R])
    def miss(k): return mean([abs(r[key][k] - r["actual"]) / (r["actual"] if of_quarter else m) for r in R if r[key].get(k) is not None])
    rank = sorted((miss(k), k) for k in names); a, b = rank[0][1], rank[1][1]; assert all(r[key][k] is not None for r in R for k in (a, b))
    pair = lambda r: (r[key][a] + r[key][b]) / 2; pm = mean(misses(R, pair, of_quarter))
    hard, get = (f"average of two: {a}; {b}", pair) if pm < rank[0][0] else (a, lambda r: r[key][a])
    o, h = misses(R, ours, of_quarter), misses(R, get, of_quarter); won = [x < y for x, y in zip(o, h)]; w, n, w8 = sum(won), len(R), sum(won[-8:]); mo, mh = mean(o), mean(h)
    def word(w, w8): return "too few" if n < 12 else "worth building" if w / n >= .7 and w8 >= 5 and mo < mh else "caution" if mo <= .9 * mh and w / n >= .5 else "skip"
    g = word(w, w8); g = "caution" if g == "worth building" and word(w - 1, w8 - 1) != g else g
    return dict(hard=hard, ours=mo, rival=mh, won=w, n=n, last8=w8, word=g, lost=[name(r["q"]) for r, x in zip(R, won) if not x], rank=rank)
ORDER = ["too few", "skip", "caution", "worth building"]
def both(R, label, **k):
    s = [score(R, x, **k) for x in (True, False)]
    for what, x in zip(("of the quarter itself", "of the average quarter"), s):
        print(f"  {label}, {what}: ours {x['ours']:.1%}, hardest {x['rival']:.1%} [{x['hard']}]; won {x['won']} of {x['n']}, last 8: {x['last8']}; {x['word']}")
        note(label, what, "lost:", x["lost"])
    return min((x["word"] for x in s), key=ORDER.index), s

C = rows()
print("\n2. SCORE, REBUILT"); word, S = both(C, "proven quarters"); print("  lower of the two grades:", word)
old = {num(r["quarter"]): r for r in table("forecasts.csv")}; worst, missing = 0, set()
for r in C:
    for k, v in (r["rivals"] | {"ours": r["ours"]}).items():
        x = old[r["q"]].get(k)
        if x in (None, ""): missing.add(k) if v is not None else None
        elif v is not None: worst = max(worst, abs(v - float(x)))
        note(name(r["q"]), k, None if v is None else round(v, 2), x)
print(f"  {len(C[0]['rivals'])} simple forecasts and ours against the study's own table: largest difference {worst:.4f} million zloty; not in that table: {sorted(missing) or 'none'}")
GROWTH_NEEDS = 2; x = score(rows(), False); y = score(rows(), True); GROWTH_NEEDS = 4
print(f"  other reading of 'yearly growth' (two quarters a year earlier are enough): hardest {y['rival']:.1%} and {x['rival']:.1%}, won {y['won']} and {x['won']}")
low = [r["ours"] < r["actual"] for r in C]; print(f"  ours too low in {sum(low)} of {len(C)}; leads {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days; bases shorter than four quarters: {sum(r['size'] < 4 for r in C)}")
for k in C[0]["short"]:
    f = lambda r: r["n"] * r["short"][k]; w = sum(abs(f(r) - r["actual"]) < abs(r["ours"] - r["actual"]) for r in C)
    print(f"  shorter form, {k}: {mean(misses(C, f, True)):.1%} and {mean(misses(C, f, False)):.1%}; nearer than ours in {w}")
wins = [sum(a < b for a, b in zip(misses(C, lambda r: r["ours"], False), misses(C, lambda r: r["rivals"][k], False))) for k in C[0]["rivals"] if all(r["rivals"][k] is not None for r in C)]
print(f"  wins against any one named simple forecast: {min(wins)} to {max(wins)} of {len(C)}")
U = rows((num("2024Q1"), (day(table("unproven.csv")[0]["printed"]), float(table("unproven.csv")[0]["flats"])))); both(U, "with January to March 2024, not proven")

print("\n3. HARDER SIMPLE FORECASTS NOBODY NAMED (looked for after the score; they can lower a verdict, never raise it)")
new = {"rental-fund rivals named in the frozen file, zero change where no contract was known": [lambda r, k=k: r["funds"][k] for k in C[0]["funds"]],
       "half target by last year's split (else average of last 4), half year ago": [lambda r: mix(r["season"] or r["A"][4], r["ya"])],
       "thirds: year ago, average of last 4, target": [lambda r: mean([r["ya"], r["A"][4], r["even"] or r["A"][4]])],
       "thirds: year ago, average of last 8, plan or target": [lambda r: mean([r["ya"], r["A"][8], r["plan"] or r["even"] or r["A"][4]])],
       "half plan or target, half year ago": [lambda r: mix(r["plan"] or r["even"] or r["A"][4], r["ya"])]}
for k, fs in new.items(): print(f"  {k}: " + "; ".join(f"{min(mean(misses(C, f, x)) for f in fs):.1%} {w}" for x, w in ((True, "of the quarter"), (False, "of the average quarter"))))
ks = [k for k in C[0]["rivals"] if all(r["rivals"][k] is not None for r in C)]
for x, w in ((True, "of the quarter"), (False, "of the average quarter")):
    m, a, b = min((mean(misses(C, lambda r: mix(r["rivals"][a], r["rivals"][b]), x)), a, b) for a, b in itertools.combinations(ks, 2)); o, h = misses(C, lambda r: r["ours"], x), misses(C, lambda r: mix(r["rivals"][a], r["rivals"][b]), x)
    print(f"  best of all {len(ks) * (len(ks) - 1) // 2} averages of two named ones, {w}: {m:.1%} [{a}; {b}]; ours nearer in {sum(i < j for i, j in zip(o, h))}")

print("\n4. FRAGILITY")
for x, w in ((True, "of the quarter"), (False, "of the average quarter")):
    L1 = [score([z for z in C if z is not r], x) for r in C]; print(f"  one quarter out, {w}: won {min(s['won'] for s in L1)} to {max(s['won'] for s in L1)} of 9; ours {min(s['ours'] for s in L1):.1%} to {max(s['ours'] for s in L1):.1%}; rival {min(s['rival'] for s in L1):.1%} to {max(s['rival'] for s in L1):.1%}")
for m in (2, 3, 5, 6, 8):
    f = lambda r: r["n"] * (Day(r["on"]).per_flat(r["L"], range(m, 1, -1))[0]); print(f"  revenue per flat over the last {m} quarters: {mean(misses(C, f, True)):.1%} and {mean(misses(C, f, False)):.1%}")

print("\n5. THE TWELFTH QUARTER")
Q = num("2026Q4"); on = dt.date(2027, 1, 15); g = guesses(Q, on)
def possible(R):
    """every outcome on a wide grid of made-up revenue and made-up forecasts; the hardest forecast is chosen anew each time"""
    seen, base, switch = {}, score(R, False)["hard"], 0
    for actual in range(200, 1201, 25):
        for share in (1.0, .99, 1.02, .95, 1.05, .9, 1.1, .8, 1.2, .6, 1.5, 2.5):
            T = R + [dict(q=Q, actual=float(actual), ours=actual * share, rivals=g["rivals"])]; two = [score(T, x) for x in (True, False)]
            w = min((t["word"] for t in two), key=ORDER.index); seen[w] = seen.get(w, 0) + 1; switch += two[1]["hard"] != base
            if w == "worth building": note("worth building possible at made-up revenue", actual, "share", share, [(t["won"], t["hard"]) for t in two])
    return seen, switch
for R, label in ((C, "January to March 2024 still unproven"), (U, "January to March 2024 proven")):
    s, sw = possible(R); print(f"  {label}: {len(R) + 1} quarters after October to December 2026; grades over {sum(s.values())} made-up outcomes: {s}; another forecast becomes the hardest (average-quarter measure) in {sw}")
ideal = [min((score(U + [dict(q=Q, actual=float(a), ours=float(a), rivals=g["rivals"])], x)["word"] for x in (True, False)), key=ORDER.index) for a in range(150, 1501, 10)]
print(f"  January to March 2024 proven and our next forecast exactly right, revenue anywhere from 150 to 1,500 million: {({w: ideal.count(w) for w in set(ideal)})}")
for n, w in ((12, 8), (12, 9), (12, 10)): print(f"  {w} of {n}: {w / n:.0%}; with one more lost {w - 1} of {n}: {(w - 1) / n:.0%} -> {'worth building can stand' if (w - 1) / n >= .7 else 'held at caution' if w / n >= .7 else 'under the bar'}")
print(f"  route without January to March 2024: now {S[0]['won']} and {S[1]['won']} of 10 (each measure); the twelfth is January to March 2027, so at most {S[0]['won'] + 2} and {S[1]['won'] + 2} of 12 against the same rivals")

print("\n6. LIVE FORECAST")
k = [Q - 1 - i for i in range(4)]; per = sum(REV[i][0] for i in k) / sum(newest(i, on)[1] for i in k)
nine = sum(REV[i][0] for i in range(Q - 3, Q)); hard = mix(g["rivals"]["half plan or target, half average of last 4"], g["rivals"]["average of the first 18"]); hard2 = mix(g["rivals"]["year ago"], g["rivals"]["half year ago, half average of last 8"])
print(f"  base quarters {name(k[-1])} to {name(k[0])}; revenue per flat {per:.3f}; nine months {nine:.3f} million zloty; hardest (average quarter) {hard:.0f}, hardest (quarter itself) {hard2:.0f}, plan {g['plan']:.0f}")
import json
want = json.load(open(H / "live_expected.json", encoding="utf8")); print("  agree with live_expected.json:", all((round(per, 3) == want["per_flat"], round(hard) == want["benchmark_next"], round(hard2) == want["second_rival_next"], round(g["plan"]) == want["plan_next"], round(g["A"][4]) == want["average_next"])))

print("\n7. PRIVATE FIGURES IN TRACKED FILES (file: how many different quarterly revenues / counts / forecasts stand there)")
root = H.parent.parent; git = lambda *a: subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, encoding="utf8").stdout
def found(t):
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t.replace("sha256", "")); has = lambda v: re.search(rf"(?<![\d.]){re.escape(v)}(?![\d]|\.\d)", t)
    r = {q for q, (v, _) in REV.items() if any(has(x) for x in (f"{v:.3f}", f"{v:.1f}", f"{int(v * 10) / 10:.1f}", f"{v:.3f}".replace(".", ",")))}
    c = {q for q, v in COUNT.items() if q >= num("2022Q4") and any(x[1] > 250 and has(str(int(x[1]))) for x in v)}
    f = {r["q"] for r in C if has(f"{r['ours']:.1f}") or has(f"{r['ours']:.2f}")}
    return len(r), len(c), len(f)
mine = {"review.py", "out_review.txt", "review.md"}
for f in git("ls-files", "studies/c_murapol").split("\n"):
    if f and pathlib.Path(f).name not in mine:
        x = found((root / f).read_text(encoding="utf8", errors="replace"))
        if f.endswith((".sha256", "requests_log.csv", "net.py")): continue
        if max(x) >= 1: print("  file", f, x)
for h in git("log", "--format=%h", "origin/main..HEAD", "--", "studies/c_murapol").split():
    if h and "Murapol:" in (s := git("show", "-s", "--format=%s", h)):
        for f in git("show", "--format=", "--name-only", h).split("\n"):
            if f and pathlib.Path(f).name not in mine and not f.endswith((".sha256", "requests_log.csv", "net.py")) and max(x := found(git("show", f"{h}:{f}"))) >= 1: print("  commit", h, f, x)
        if max(x := found(s)) >= 1: print("  commit", h, "its own title", x)
