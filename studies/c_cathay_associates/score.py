"""Scorer for c_cathay_associates. Rules: frozen_choices.json. Reads data/line.csv (half,value,printed), data/airchina.csv (report,value,printed; report = 2012Q1, 2012M9 or 2012FY,
RMB million), data/stake.csv (stake,effective,printed), ECB rates and World Bank oil price. Prints averages only; values by half go to data/forecasts.csv (local).
python -I -X utf8 score.py"""
import csv, datetime as dt, io, itertools, math, pathlib, statistics as st, zipfile
import openpyxl
H = pathlib.Path(__file__).resolve().parent; S = H.parent
D = dt.date.fromisoformat
hi = lambda s: int(s[:4]) * 2 + int(s[-1]) - 1
hs = lambda i: f"{i // 2}H{i % 2 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
FIRST, LAST = hi("2011H1"), hi("2026H1")                      # July to December 2026 is never worked out
LINE = {hi(r["half"]): (float(r["value"]), D(r["printed"])) for r in rows("line.csv")}
AC = {r["report"]: (float(r["value"]), D(r["printed"])) for r in rows("airchina.csv")}
STAKE = [(D(r["printed"]), D(r["effective"]), float(r["stake"]) / 100) for r in rows("stake.csv")]

def window(h):                                                # the delayed half-year
    y = h // 2
    return (dt.date(y - 1, 10, 1), dt.date(y, 3, 31)) if h % 2 == 0 else (dt.date(y, 4, 1), dt.date(y, 9, 30))
def prices():
    hk, us = {}, {}
    with zipfile.ZipFile(H / "data" / "eurofxref-hist.zip") as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf8")):
            try: c = float(r["CNY"]); hk[D(r["Date"])] = float(r["HKD"]) / c; us[D(r["Date"])] = c / float(r["USD"])
            except ValueError: pass
    ws = openpyxl.load_workbook(H / "data" / "CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"]
    oil, col = {}, None
    for r in ws.iter_rows(values_only=True):
        if col is None:
            if any(str(c).strip() == "Crude oil, Brent" for c in r): col = [str(c).strip() for c in r].index("Crude oil, Brent")
        elif r[0] and "M" in str(r[0]) and isinstance(r[col], (int, float)): oil[int(str(r[0])[:4]), int(str(r[0])[5:])] = r[col]
    R, O, U = {}, {}, {}
    for h in range(hi("2009H1"), LAST + 1):
        a, b = window(h); R[h] = st.mean(v for d, v in hk.items() if a <= d <= b)
        ms = [((a.year * 12 + a.month - 1 + i) // 12, (a.month - 1 + i) % 12 + 1) for i in range(6)]; O[h] = math.log(st.mean(oil[m] for m in ms))
        U[h] = math.log(us[max(d for d in us if d <= b)] / us[max(d for d in us if d < a)])
    return R, O, U
RATE, OIL, USD = prices()

def reports(h): y = h // 2; return (f"{y - 1}FY", f"{y - 1}M9", f"{y}Q1") if h % 2 == 0 else (f"{y}M9", f"{y}Q1")
def profit(h):
    v = [AC[k][0] if k in AC else None for k in reports(h)]
    if None in v: return None
    return v[0] - v[1] + v[2] if h % 2 == 0 else v[0] - v[1]
def day(h):
    k = reports(h); return max(AC[x][1] for x in k) if all(x in AC for x in k) else None
def stake(h):
    d = day(h); return max((e, p, s) for p, e, s in STAKE if p <= d and e <= window(h)[1])[2]
part = lambda h: stake(h) * profit(h) * RATE[h]

def fit(past, xs):                                            # slopes through the origin on changes from a year ago
    prs = [(LINE[i][0] - LINE[i - 2][0], [x[i] - x[i - 2] for x in xs]) for i in past if i - 2 in past]
    if len(prs) < 6: return None
    if len(xs) == 1: return [sum(y * x[0] for y, x in prs) / sum(x[0] ** 2 for y, x in prs)]
    a, b, c = (sum(x[i] * x[j] for _, x in prs) for i, j in ((0, 0), (0, 1), (1, 1))); p, q = (sum(y * x[i] for y, x in prs) for i in (0, 1)); z = a * c - b * b
    return [(p * c - q * b) / z, (a * q - b * p) / z]
def rivals(h, on):
    P = sorted(i for i in LINE if i < h and LINE[i][1] <= on); V = {i: LINE[i][0] for i in P}; L = h - 1
    if L not in V or h - 2 not in V: return None
    W = {"zero": {}, "last half": {L: 1}, "year ago": {h - 2: 1}}   # every base is a weighting of past halves, so prices can move it
    for n in (3, 4, 6, 8): k = P[-n:]; W[f"average of last {n}"] = {i: 1 / len(k) for i in k}
    for n in (2, 3): k = [h - 2 * j for j in range(1, n + 1) if h - 2 * j in V]; W[f"same half, {n} years"] = {i: 1 / len(k) for i in k}
    if L - 2 in V: W["year ago plus latest change"] = {h - 2: 1, L: 1, L - 2: -1}
    m = sorted(P[-4:], key=V.get); m = m[1:-1] if len(m) == 4 else m; W["middle of last 4"] = {i: 1 / len(m) for i in m}
    B = dict(W)
    for a, b in itertools.combinations(W, 2): B[f"half {a}, half {b}"] = {i: (W[a].get(i, 0) + W[b].get(i, 0)) / 2 for i in {**W[a], **W[b]}}
    F = {k: (x, fit(P, x)) for k, x in {"oil": [OIL], "dollar": [USD], "oil and dollar": [OIL, USD]}.items()}
    out, single = {}, list(W)
    for n, w in B.items():
        v = sum(V[i] * c for i, c in w.items()); out[n] = v
        out[n + " | yuan rate"] = sum(V[i] * c * RATE[h] / RATE[i] for i, c in w.items())
        for k, (x, s) in F.items():                           # zero has no past price to move from: unmoved by its share
            out[f"{n} | {k}"] = v + (sum(b * sum(c * (z[h] - z[i]) for i, c in w.items()) for b, z in zip(s, x)) if s else 0)
    return out, single

def cases():
    C = []
    for h in range(FIRST, LAST + 1):
        on = day(h)
        if on is None or h not in LINE: continue
        past = [i for i in range(hi("2010H1"), h) if i in LINE and LINE[i][1] <= on and profit(i) is not None]
        rem = lambda i: LINE[i][0] - part(i)
        if len(past) < 2: continue
        four = past[-4:]; r = rivals(h, on)
        if r is None: continue
        raw = lambda i: stake(i) * profit(i); q1 = AC[reports(h)[-1]][0] if h % 2 == 0 else None
        if h % 2: q1 = AC[f"{h // 2}M9"][0] - AC[f"{h // 2}H1"][0] if f"{h // 2}H1" in AC else None
        short = {"Air China's part alone": part(h), "remainder as year ago": part(h) + rem(h - 2) if h - 2 in past else None, "remainder as last half": part(h) + rem(past[-1]),
                 "stake of the year before": stake(h - 2) * profit(h) * RATE[h] + st.mean(map(rem, four)) if h - 2 in past else None,
                 "no currency": raw(h) + st.mean(LINE[i][0] - raw(i) for i in four),
                 "last quarter doubled": stake(h) * 2 * q1 * RATE[h] + st.mean(map(rem, four)) if q1 is not None else None}
        C.append(dict(h=h, a=LINE[h][0], on=on, lead=(LINE[h][1] - on).days, ours=part(h) + st.mean(map(rem, four)), part=part(h), rem=rem(h), simple=r[0], single=r[1], short=short))
    return C
out23 = lambda h: not 2020 <= h // 2 <= 2023
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"
def table(cs, title, key="simple", base=None, top=12, quiet=False):
    say = (lambda *a: None) if quiet else print
    if not cs: return None
    avg = st.mean(abs(r["a"]) for r in (base or cs)); l8 = {r["h"] for r in cs[-8:]}; verd = []
    say(f"\n### {title}: {len(cs)} halves, average size HK${avg:,.0f} million")
    for me in (1, 2):
        den = {r["h"]: avg if me == 1 else max(abs(r["a"]), avg / 2) for r in cs}; res = []
        def add(nm, g):
            use = [r for r in cs if g(r) is not None]
            if len(use) < .9 * len(cs): return
            o = [abs(r["ours"] - r["a"]) / den[r["h"]] for r in use]; s = [abs(g(r) - r["a"]) / den[r["h"]] for r in use]; w = [x < y for x, y in zip(o, s)]
            res.append((st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["h"] in l8), sum(r["h"] in l8 for r in use), st.mean(o)))
        for nm in dict.fromkeys(k for r in cs for k in r[key]): add(nm, lambda r: r[key].get(nm))
        if key == "simple":
            res.sort(); pool = [x[1] for x in res]; sg = [n for n in pool if n in cs[-1]["single"]]
            for t, (x, y) in (("of all", pool[:2]), ("singles", sg[:2])): add(f"mean of the two hardest {t}: {x} + {y}", lambda r: (r[key][x] + r[key][y]) / 2 if None not in (r[key].get(x), r[key].get(y)) else None)
        res.sort(); h = res[0]; g = grade(h[3], h[2], h[4], h[6], h[0]); held = g == "worth building" and grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0]) != g
        verd.append("caution" if held else g)
        say(f"  measure {me}: hardest = {h[1]}\n     ours {h[6]:.1%}, rival {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]} -> {g}" + (" but held at caution: one flipped win undoes it" if held else ""))
        for r in res[1:top] if top else []: say(f"        {r[1][:95]:95s} won {r[3]:2d}/{r[2]} last8 {r[4]}/{r[5]} ours {r[6]:6.1%} rival {r[0]:6.1%}")
        if top and key == "simple":
            say("        -- singles, unmoved")
            for r in res:
                if r[1] in cs[-1]["single"]: say(f"        {r[1]:95s} won {r[3]:2d}/{r[2]} last8 {r[4]}/{r[5]} ours {r[6]:6.1%} rival {r[0]:6.1%}")
            say(f"        rivals tried {len(res)}; by grade against ours: " + ", ".join(f"{k} {sum(grade(r[3], r[2], r[4], r[6], r[0]) == k for r in res)}" for k in RANK))
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v); return v
if __name__ == "__main__":
    A = cases(); C = [r for r in A if out23(r["h"])]
    print(f"forecast possible in {len(A)} halves, counted (outside 2020 to 2023) {len(C)}; lead {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days, middle {st.median(r['lead'] for r in C)}")
    print("\n======== GRADE A: against forecasts without Air China's profit"); V = table(C, "main")
    print("\n======== GRADE B: against shorter forms"); table(C, "shorter forms", "short")
    print("\n======== SIDE VIEWS (no effect on the verdict)")
    for t, f in (("without the five seen halves since 2024", lambda h: h < 4048), ("2011 to 2016, seen by nobody here", lambda h: h < 4034), ("2017 to 2019", lambda h: 4034 <= h < 4040), ("2024 on", lambda h: h >= 4048), ("first halves", lambda h: h % 2 == 0), ("second halves", lambda h: h % 2 == 1)):
        table([r for r in C if f(r["h"])], t, top=0)
    table([r for r in A if not out23(r["h"])], "2020 to 2023", top=0); table(A, "all halves", top=0)
    g = [table([x for x in C if x is not r], "", quiet=True) for r in C]; print(f"\nleaving out one half changes the verdict in {sum(x != V for x in g)} of {len(C)} cases")
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:        # local only
        w = csv.writer(f); w.writerow(["half", "counted", "forecast_day", "lead", "actual", "ours", "air_china_part", "remainder", *A[-1]["single"]])
        for r in A: w.writerow([hs(r["h"]), out23(r["h"]), r["on"], r["lead"], r["a"], *[round(r[k], 1) for k in ("ours", "part", "rem")], *[round(r["simple"].get(k, float("nan")), 1) for k in A[-1]["single"]]])
    print("\nVERDICT:", V)
