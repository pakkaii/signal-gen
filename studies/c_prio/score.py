"""Scorer for c_prio. Rules: frozen_choices.json. Reads data/barrels.csv, revenue.csv, prices.csv, plan.csv (all local).
Run: python -I -X utf8 score.py > out_first.txt   (figures by quarter are written to data/ only)"""
import calendar, csv, datetime as dt, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
mean = lambda v: sum(v) / len(v)
num = lambda x: float(x) if x not in ("", None) else None
MB = lambda x: num(x) / 1e6 if num(x) is not None else None      # barrels -> million barrels, so that barrels x dollars is in millions like revenue

sold, made, months, note, kind, rev, cur, rday, brent, fx, plan = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
for r in rows("barrels.csv"):            # quarter,kind(note|part|report),printed,m1,m2,m3,sold,oil_per_day (barrels; own share),source
    q = qi(r["quarter"]); kind[q] = r["kind"]; note[q] = D(r["printed"])
    months[q] = [MB(r[m]) for m in ("m1", "m2", "m3")]
    sold[q] = MB(r["sold"]) if r["kind"] != "part" else 1.5 * (months[q][0] + months[q][1])
    d = [calendar.monthrange(q // 4, q % 4 * 3 + m)[1] for m in (1, 2, 3)]
    if num(r["oil_per_day"]) is not None: made[q] = MB(r["oil_per_day"]) * sum(d)
    if r.get("sold_final"): months[q].append(MB(r["sold_final"]))          # what a part quarter's full count turned out to be (past use only)
for r in rows("revenue.csv"):            # quarter,revenue(millions),currency(BRL|USD),results_date,source
    q = qi(r["quarter"]); rev[q], cur[q], rday[q] = float(r["revenue"]), r["currency"], D(r["results_date"])
for r in rows("prices.csv"):             # quarter,b1,b2,b3,f1,f2,f3 (Brent dollars; reais per dollar, monthly averages)
    q = qi(r["quarter"]); brent[q] = [num(r[x]) for x in ("b1", "b2", "b3")]; fx[q] = [num(r[x]) for x in ("f1", "f2", "f3")]
for r in rows("plan.csv"): plan[(qi(r["quarter"]))] = (D(r["printed"]), MB(r["barrels"]))       # quarter,printed,barrels,source

def price(k, c):                         # oil price of quarter k in currency c
    return mean(brent[k]) * (mean(fx[k]) if c == "BRL" else 1)
def day(q):                              # forecast day: the note, but not before the 7th of the month after the quarter (price file)
    y, m = divmod(q + 1, 4); return max(note[q], dt.date(y, m * 3 + 1, 7))
past = lambda k: months[k][3] if len(months[k]) > 3 else sold[k]
div = lambda a, b: a / b if a is not None and b else None
half = lambda a, b, w=.5: a * w + b * (1 - w) if None not in (a, b) else None

def forecasts(q, on, s_now, c):
    """Everything an outsider could work out on the day `on` in currency c; s_now = barrels sold in quarter q (ours and shorter forms only)."""
    ok = lambda k: k in rev and rday[k] < on
    L = max((k for k in rev if k < q and ok(k)), default=None)
    if L is None: return None
    pq = price(q, c)
    R = lambda k: (rev[k] if cur[k] == c else rev[k] * mean(fx[k]) if c == "BRL" else rev[k] / mean(fx[k])) if ok(k) else None      # revenue as printed, in currency c
    P = lambda k: rev[k] * pq / price(k, cur[k]) if ok(k) else None                                # moved to quarter q's oil price
    vol = lambda k: rev[k] / price(k, cur[k])                                                       # revenue in "barrels at full Brent"
    def ratio(u, ks): return sum(vol(k) for k in ks) / sum(u(k) for k in ks) if all(ok(k) and k in sold and u(k) for k in ks) else None
    S = lambda k: past(k) if k in sold else None
    MK = lambda k: made.get(k)
    r4, r1, r8 = (ratio(S, range(L - m + 1, L + 1)) for m in (4, 1, 8))
    if r4 is None or s_now is None: return None
    av = lambda f, ks: (lambda v: mean(v) if None not in v else None)([f(k) for k in ks])
    out = {"L": L, "ours": s_now * pq * r4}
    s = {}
    for nm, f in (("", R), (" x Brent", P)):
        last, ya, a = f(L), f(q - 4), {m: av(f, range(L - m + 1, L + 1)) for m in (2, 3, 4, 5, 6, 8)}
        s["last quarter" + nm], s["year ago" + nm], s["half last, half year ago" + nm] = last, ya, half(last, ya)
        s["same quarter, last 2 years" + nm] = half(ya, f(q - 8))
        for m in a: s[f"average of last {m}{nm}"] = a[m]
        for m in (3, 4, 6, 8):
            s[f"half year ago, half average of last {m}{nm}"] = half(ya, a[m]); s[f"half last quarter, half average of last {m}{nm}"] = half(last, a[m])
        g = div(last, f(L - 4)); s["year ago x latest yearly growth" + nm] = ya * g if None not in (ya, g) else None
        g = div(last, f(L - 1)); s["last quarter x its own growth" + nm] = last * g if g else None
        b4 = av(f, range(L - 7, L - 3)); s["year ago x growth of last 4" + nm] = ya * a[4] / b4 if None not in (ya, a[4], b4) else None
        s["last quarter x half its own growth" + nm] = half(last, last * g) if g else None
        s["average of last 4 x growth of last 4 over a quarter" + nm] = a[4] * (a[4] / b4) ** .625 if None not in (a[4], b4) else None     # centre of last 4 lies 2.5 quarters back
        idx = [f((q // 4 - j) * 4 + q % 4) / fy for j in (1, 2, 3) for fy in [av(f, range((q // 4 - j) * 4, (q // 4 - j) * 4 + 4))] if fy]
        s["average of last 4 x usual season" + nm] = a[4] * mean(idx) if len(idx) >= 2 and a[4] else a[4]
        w = [f(L - i) for i in range(6)]
        s["weighted average, half as much weight each quarter back" + nm] = sum(x * .5 ** (i + 1) for i, x in enumerate(w)) / (1 - .5 ** 6) if None not in w else a[4]
    # past barrels sold, in print before; no word on quarter q
    for m in (1, 2, 3, 4, 6, 8):
        b = av(S, range(L - m + 1, L + 1))
        s[f"past barrels sold, average of last {m}, x Brent x 4-quarter ratio"] = b * pq * r4 if b else None
    g = plan.get(q); g = g[1] * pq * r4 if g and g[0] <= on else None
    for m in (3, 4, 6, 8):
        b = s[f"average of last {m} x Brent"]; s[f"company's own plan for the quarter where printed, else average of last {m} x Brent"] = g or b
        s[f"half company's plan where printed, half average of last {m} x Brent"] = half(g, b) if g else b
    # barrels taken out of the ground last quarter, and the part not yet sold
    if MK(L) and S(L):
        m4 = ratio(MK, range(L - 3, L + 1))
        s["last quarter's production x Brent x 4-quarter ratio to production"] = MK(L) * pq * m4 if m4 else None
        for w in (.5, 1):
            s[f"last quarter's production + {w:g} x what it did not sell, x Brent x 4-quarter ratio"] = max(MK(L) + w * (MK(L) - S(L)), 0) * pq * r4
            s[f"average barrels sold of last 4 + {w:g} x what last quarter did not sell, x Brent x 4-quarter ratio"] = max(av(S, range(L - 3, L + 1)) + w * (MK(L) - S(L)), 0) * pq * r4
    nn = [x for x in s.values() if x is not None]
    s["average of all the above"], s["middle one of all the above"] = st.mean(nn), st.median(nn)
    out["free"] = dict(s)
    # PRODUCTION of quarter q itself (same notes, or the regulator): counted as a rival, shown apart
    p = {}
    m4, m1 = ratio(MK, range(L - 3, L + 1)), ratio(MK, [L])
    if MK(q) and m4 and kind[q] != "part":
        A = MK(q) * pq * m4
        p["PRODUCTION x Brent x 4-quarter ratio"] = A; p["PRODUCTION x Brent x last quarter's ratio"] = MK(q) * pq * m1; p["PRODUCTION x Brent x ratio of barrels sold"] = MK(q) * pq * r4
        for w in (.5, 1): p[f"(PRODUCTION + {w:g} x what last quarter did not sell) x Brent x ratio of barrels sold"] = max(MK(q) + w * (MK(L) - S(L)), 0) * pq * r4
        u4 = sum(MK(k) - S(k) for k in range(L - 3, L + 1))
        p["(PRODUCTION + what the last 4 quarters did not sell) x Brent x ratio of barrels sold"] = max(MK(q) + u4, 0) * pq * r4
        for m in (3, 4, 6, 8): p[f"half PRODUCTION x Brent x ratio, half average of last {m} x Brent"] = half(A, s[f"average of last {m} x Brent"])
        p["half PRODUCTION x Brent x ratio, half last quarter x Brent"] = half(A, s["last quarter x Brent"]); p["half PRODUCTION x Brent x ratio, half year ago x Brent"] = half(A, s["year ago x Brent"])
        p["last quarter x Brent x growth of PRODUCTION"] = s["last quarter x Brent"] * MK(q) / MK(L)
        p["year ago x Brent x growth of PRODUCTION"] = s["year ago x Brent"] * MK(q) / MK(q - 4) if s["year ago x Brent"] and MK(q - 4) else None
    out["prod"] = p; out["simple"] = {**s, **p}
    mm = months[q]; full = kind[q] != "part" and None not in mm[:3]
    lastdisc = mean(brent[L]) - R(L) / past(L) / (mean(fx[L]) if c == "BRL" else 1)               # last quarter's gap to Brent, dollars a barrel
    out["short"] = {"barrels sold x Brent, nothing else": s_now * pq, "barrels sold x Brent x last quarter's ratio": s_now * pq * r1,
        "barrels sold x Brent x 8-quarter ratio": s_now * pq * r8 if r8 else None,
        "barrels sold x Brent x year-ago ratio": s_now * pq * vol(q - 4) / S(q - 4) if ok(q - 4) and S(q - 4) else None,
        "barrels sold x last quarter's revenue per barrel": s_now * R(L) / S(L),
        "barrels sold x revenue per barrel of last 4": s_now * sum(R(k) for k in range(L - 3, L + 1)) / sum(S(k) for k in range(L - 3, L + 1)),
        "each month's barrels x that month's Brent x 4-quarter ratio": sum(b * x * (y if c == "BRL" else 1) for b, x, y in zip(mm, brent[q], fx[q])) * r4 if full else None,
        "barrels sold x (Brent less last quarter's gap)": s_now * (mean(brent[q]) - lastdisc) * (mean(fx[q]) if c == "BRL" else 1)}
    return out

def cases():
    out = []
    for q in sorted(rev):
        if q not in sold or kind[q] == "report" or q not in brent: continue
        on = day(q)
        if (rday[q] - on).days < 5: continue
        f = forecasts(q, on, sold[q], cur[q])
        if f: out.append(dict(q=q, a=rev[q], us=1 / mean(fx[q]) if cur[q] == "BRL" else 1, part=kind[q] == "part", on=on, lead=(rday[q] - on).days, **f))
    return out

era = lambda q: 0 if q < 2020 * 4 else 1 if q < 2024 * 4 else 2
outside = lambda q: era(q) != 1
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def table(cs, title, key="simple", fc=lambda r: r["ours"], show=True, quiet=False):
    """Three ways of measuring the miss; the grade is the lowest. A pass that one more lost quarter would undo is held at caution."""
    say = (lambda *a: None) if quiet else print
    if not cs: say(title, "- no quarters"); return None
    allavg = mean([r["a"] * r["us"] for r in cs]); eav = {e: mean([r["a"] for r in cs if era(r["q"]) == e]) for e in {era(r["q"]) for r in cs}}
    last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}; ql = sorted(r["q"] for r in cs)
    say(f"\n### {title}: {len(cs)} quarters {qs(ql[0])} to {qs(ql[-1])}, median lead {st.median(r['lead'] for r in cs)} days ({min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)})")
    verd = []
    for me, label in (("own", "the quarter itself"), ("era", "the average quarter of its own years"), ("all", "the average quarter, all in dollars")):
        den = lambda r: r["a"] if me == "own" else eav[era(r["q"])] if me == "era" else allavg / r["us"]
        res = []
        for nm in dict.fromkeys(k for r in cs for k in r[key]):
            use = [r for r in cs if r[key].get(nm) is not None and fc(r) is not None]
            if len(use) < .9 * len(cs): continue
            o = [abs(fc(r) - r["a"]) / den(r) for r in use]; s = [abs(r[key][nm] - r["a"]) / den(r) for r in use]; w = [x < y for x, y in zip(o, s)]
            e8 = [i for i, r in enumerate(use) if r["q"] in last8]
            res.append((mean(s), nm, len(use), sum(w), sum(w[i] for i in e8), len(e8), mean(o), st.median(o), st.median(s), [qs(r["q"]) for x, r in zip(w, use) if not x], mean([o[i] for i in e8]), mean([s[i] for i in e8])))
        if not res: continue
        res.sort(key=lambda r: r[:2]); h = res[0]
        g, g1 = grade(h[3], h[2], h[4], h[6], h[0]), grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0]); held = g == "worth building" and g1 != g
        verd.append("caution" if held else g)
        say(f"  miss as % of {label}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]}, misses {h[10]:.1%} / {h[11]:.1%}; medians {h[7]:.1%} / {h[8]:.1%} -> {g}"
            + (" but held at caution: one more lost quarter undoes it" if held else "") + (f"; lost: {h[9]}" if show else ""))
        if show:
            for r in res: say(f"      {r[1]:100s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}")
    if not verd: say("  nothing to compare"); return None
    v = min(verd, key=RANK.get); say("  GRADE (lowest):", v); return v

if __name__ == "__main__":
    ALL = cases(); FULL = [r for r in ALL if not r["part"]]; C = [r for r in FULL if outside(r["q"])]
    print(f"forecast possible in {len(FULL)} full and {len(ALL) - len(FULL)} part quarters; counted (full, outside 2020 to 2023) {len(C)}; rivals named {len(C[0]['simple'])}, of which {len(C[0]['prod'])} use production")
    print("\n================ GRADE A: against forecasts that do not use this quarter's barrels sold (production counted as a rival)"); V = table(C, "PRIO, total revenue")
    print("\n================ GRADE A without the production rivals"); VF = table(C, "PRIO", "free", show=False)
    print("\n================ Production x Brent alone as the rival"); table(C, "PRIO", "prod")
    print("\n================ GRADE B: against other forms with barrels sold"); table(C, "PRIO", "short")
    print("\n================ SIDE VIEWS (they never raise the verdict)")
    side = lambda x, t, **k: table(x, t, show=False, **k)
    side([r for r in ALL if outside(r["q"])], "with the part quarters of 2019 (two months x 1.5)")
    side([r for r in C if era(r["q"]) == 0], "2017 and 2018"); side([r for r in C if era(r["q"]) == 2], "2024 on")
    side([r for r in C if era(r["q"]) == 2], "2024 on, other forms with barrels sold", key="short")
    side(FULL, "all full quarters, 2020 to 2023 too"); side([r for r in FULL if not outside(r["q"])], "2020 to 2023 only")
    ch = [f"{qs(r['q'])} -> {g}" for r in C for g in [table([x for x in C if x is not r], "", quiet=True)] if g != V]
    print("\nleaving out one quarter changes the grade:", ch or "never")
    e = sorted(((r["ours"] / r["a"] - 1, qs(r["q"])) for r in C), key=lambda x: -abs(x[0]))
    print("average signed miss", f"{mean([x for x, _ in e]):+.1%}", "; largest misses:", [f"{q} {x:+.1%}" for x, q in e[:5]], "; within 5%:", sum(abs(x) <= .05 for x, _ in e), "within 10%:", sum(abs(x) <= .1 for x, _ in e))
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:   # local only
        w = csv.writer(f); names = list(dict.fromkeys(k for r in ALL for k in r["simple"])); shorts = list(C[0]["short"])
        w.writerow(["quarter", "part", "day", "lead", "actual", "ours", *names, *shorts])
        for r in ALL: w.writerow([qs(r["q"]), r["part"], r["on"], r["lead"], r["a"], round(r["ours"], 3), *[(x := {**r["simple"], **r["short"]}.get(k)) and round(x, 3) for k in names + shorts]])
    cap = "caution" if V == "worth building" else V
    print("\nWORD BY THE BAR:", V, "| without production rivals:", VF, "\nVERDICT (capped at caution, because the finders had seen the revenue of all of the last 8 quarters):", cap)
