"""Scorer. Rules: frozen_choices.json. Reads revenue.csv, notices.csv, prices.csv, shares.csv, budget.csv (this folder) and the World Bank
and ECB files kept in other studies' data folders. Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, io, pathlib, statistics as st, zipfile
import openpyxl
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / f, encoding="utf8")))
num = lambda x: float(x) if x not in ("", None) else None
SEEN = {qi(x) for x in "2024Q1 2024Q2 2025Q1 2025Q2 2025Q3 2026Q1 2026Q2 2026Q3".split()}
KWH = 10.45
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None
div = lambda a, b: a / b if a is not None and b else None

rev = {}                         # quarter, revenue, printed, gas, power, split_printed, upstream, upstream_printed (thousand lei)
for r in rows("revenue.csv"):
    rev[qi(r["quarter"])] = dict(R=num(r["revenue"]), on=D(r["printed"]), G=num(r["gas"]), E=num(r["power"]),
        son=D(r["split_printed"]) if r["split_printed"] else None, U=num(r["upstream"]), uon=D(r["upstream_printed"]) if r["upstream_printed"] else None)
note = {}                        # quarter, printed, unit(TWh|mcm), gas_now, gas_last, gas_year_ago, power_now, power_last, power_year_ago
for r in rows("notices.csv"):
    f = 1e6 if r["unit"] == "TWh" else KWH * 1e3          # -> MWh
    note[qi(r["quarter"])] = dict(on=D(r["printed"]), V={0: num(r["gas_now"]), 1: num(r["gas_last"]), 4: num(r["gas_year_ago"])}, f=f,
        W={0: num(r["power_now"]), 1: num(r["power_last"]), 4: num(r["power_year_ago"])})
price = [(r["from"], r["to"], float(r["price"]), D(r["printed"])) for r in rows("prices.csv")]     # months yyyy-mm, both ends included
share = sorted((D(r["printed"]), float(r["share"])) for r in rows("shares.csv"))
budget = {}                      # year, printed, operating_income (thousand lei)
for r in rows("budget.csv"): budget.setdefault(int(r["year"]), []).append((D(r["printed"]), float(r["operating_income"])))

def world_bank():
    ws = openpyxl.load_workbook(H.parent / "c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)["Monthly Prices"]
    R = list(ws.iter_rows(values_only=True)); h = next(r for r in R[:8] if any(c and "Natural gas, Europe" in str(c) for c in r))
    j = next(i for i, c in enumerate(h) if c and "Natural gas, Europe" in str(c))
    g = {str(r[0]): r[j] for r in R if r[0] and "M" in str(r[0]) and isinstance(r[j], (int, float))}
    u = {}
    for r in csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(H.parent / "c_agenus/data/eurofxref-hist-2026-12-23.zip").open("eurofxref-hist.csv"), encoding="utf8")):
        if r["RON"] not in ("N/A", ""): u.setdefault(r["Date"][:4] + "M" + r["Date"][5:7], []).append(float(r["RON"]) / float(r["USD"]))
    out = {}
    for q in range(2016 * 4, 2027 * 4):
        ks = [f"{q // 4}M{q % 4 * 3 + m:02d}" for m in (1, 2, 3)]
        if all(k in g and k in u for k in ks): out[q] = st.mean(g[k] * st.mean(u[k]) for k in ks)
    return out
WB = world_bank()

def forecasts(q, seg=False):
    """Everything an outsider could work out on the day of the notice for quarter q. seg: the gas segment's outside revenue."""
    n = note[q]; on = n["on"]; L = q - 1
    def R(k):
        r = rev.get(k)
        if not r: return None
        return (r["U"] if r["uon"] and r["uon"] <= on else None) if seg else (r["R"] if r["on"] <= on else None)
    split = lambda k: rev.get(k) and rev[k]["son"] and rev[k]["son"] <= on and rev[k]["G"] is not None
    def vol(k, key="V"):                                  # newest notice in print that shows quarter k; gas in MWh, power in GWh
        c = [(note[k + d]["on"], note[k + d][key][d] * (note[k + d]["f"] if key == "V" else 1)) for d in (0, 1, 4) if k + d in note and note[k + d]["on"] <= on and note[k + d][key][d] is not None]
        return max(c)[1] if c else None
    done = max(k for k in rev if k < q and split(k))      # newest quarter whose revenue is split in print
    p = rev[done]["E"] / vol(done, "W")                   # thousand lei per GWh
    O = rev[done]["R"] - rev[done]["G"] - rev[done]["E"]
    def parts(k):
        if split(k): return rev[k]["G"], rev[k]["E"], rev[k]["R"] - rev[k]["G"] - rev[k]["E"]
        r = rev[k]["R"]; v = vol(k, "W")
        if v is None: f = r / rev[done]["R"]; return rev[done]["G"] * f, rev[done]["E"] * f, O * f      # no count in print for that quarter
        return r - p * v - O, p * v, O
    def A(k): return parts(k)[0] * 1e3 / vol(k) if k in rev and rev[k]["on"] <= on and vol(k) else None     # lei per MWh
    def P(k, own):                                        # average fixed price of the quarter; months without one: own price
        t = []
        for m in (1, 2, 3):
            mm = f"{k // 4}-{k % 4 * 3 + m:02d}"
            c = [x for x in price if x[0] <= mm <= x[1] and x[3] <= on]
            t.append(max(c, key=lambda x: x[3])[2] if c else own)
        return st.mean(t)
    got = [x for x in share if x[0] <= on]; s = got[-1][1] if got else .5
    def step(k, s):                                       # change of the gas price from quarter k to q through the fixed price
        a = A(k)
        return s * (P(q, a) - P(k, a)) / a if a else 0
    def wb(k): return (1 - s) * (WB[q - 1] / WB[k - 1] - 1)
    w = lambda k: 1 if seg else (parts(k)[0] / rev[k]["R"])
    V, W = n["V"], n["W"]; r1, r4 = V[0] / V[1], V[0] / V[4]
    def ours(b, s_=s, power=True, store=True, extra=0.0, rate=None):   # b: 1 = built on last quarter, 4 = on the year-ago quarter
        k = q - b
        if k not in rev or rev[k]["on"] > on: return None
        r = V[0] / V[b]
        if seg: return R(k) * r * (1 + step(k, s_) + extra) if R(k) is not None else None
        g, e, o = parts(k)
        if rate is not None: g = rate * vol(k) / 1e3
        if not store: g, o = g + o, 0
        return g * r * (1 + step(k, s_) + extra) + ((e / W[b] if b == 1 and split(k) else p) * W[0] if power else e) + o
    a4 = [A(q - i) for i in (1, 2, 3, 4)]
    rate4 = st.mean(a4[i] * (1 + step(q - i - 1, s) - step(L, s)) for i in range(4)) if None not in a4 else None
    out = {"on": on, "s": s, "main": ours(1)}
    if out["main"] is None: return None
    y4 = ours(4)
    out["short"] = {"last quarter x gas sold": R(L) * r1, "year ago x gas sold": R(q - 4) * r4 if R(q - 4) else None, "ours without the fixed-price step": ours(1, 0),
        "ours, power unchanged": ours(1, power=False), "ours, all but power moves with gas": ours(1, store=False), "ours built on the year-ago quarter": y4,
        "half ours, half ours on the year-ago quarter": half(ours(1), y4), "ours, average gas price of the last 4": ours(1, rate=rate4) if rate4 and not seg else None,
        "ours, all gas at the fixed price": ours(1, 1.0), "ours, half the gas at the fixed price": ours(1, .5), "ours plus World Bank step": ours(1, extra=wb(L))}
    def bases(X):
        av = lambda ks: (lambda v: st.mean(v) if None not in v else None)([X(k) for k in ks]); b = {}
        l, y = X(L), X(q - 4); a = {m: av(range(q - m, q)) for m in (2, 3, 4, 5, 6, 8)}
        b["last quarter"], b["year ago"], b["half last, half year ago"] = l, y, half(l, y)
        for m in a: b[f"average of last {m}"] = a[m]
        g = div(l, X(q - 5)); b["year ago x last growth"] = y * g if None not in (y, g) else None
        b["year ago x half the last growth"] = y * (1 + (g - 1) / 2) if None not in (y, g) else None
        o4 = av(range(q - 8, q - 4)); b["year ago x growth of last 4"] = y * a[4] / o4 if None not in (y, a[4], o4) else None
        b["same quarter, last 2 years"] = half(y, X(q - 8))
        b["last quarter x last year's move"] = l * y / X(q - 5) if None not in (l, y, X(q - 5)) else None
        for m in (3, 4, 6, 8): b[f"half year ago, half average of last {m}"] = half(y, a[m])
        sh = []
        for j in (1, 2, 3):
            fy = av(range((q // 4 - j) * 4, (q // 4 - j) * 4 + 4))
            if fy: sh.append(X(q - 4 * j) / fy)
        b["average of last 4 x usual season"] = a[4] * st.mean(sh) if a[4] and sh else None
        v = [x for x in b.values() if x is not None]; b["average of these"], b["middle one of these"] = st.mean(v), st.median(v)
        return b
    ver = {"": lambda k: R(k), " | fixed price": lambda k: R(k) * (1 + w(k) * step(k, s)) if R(k) is not None else None,
        " | fixed price on all gas": lambda k: R(k) * (1 + w(k) * step(k, 1.0)) if R(k) is not None else None,
        " | fixed price and World Bank": lambda k: R(k) * (1 + w(k) * (step(k, s) + wb(k))) if R(k) is not None else None}
    si = {}
    for nm, X in ver.items(): si.update({b + nm: v for b, v in bases(X).items()})
    if not seg:
        y, k = divmod(q, 4); c = sorted(x for x in budget.get(y, []) if x[0] <= on); c1 = sorted(x for x in budget.get(y - 1, []) if x[0] <= on)
        B = c[-1][1] if c else None; ly = [R((y - 1) * 4 + i) for i in range(4)]
        out["has_budget"] = B is not None
        cut = sum(ly) / c1[-1][1] if c1 and None not in ly else 1.0
        dn = [R(y * 4 + i) for i in range(k)]
        S = []
        for j in (1, 2, 3):
            v = [R((y - j) * 4 + i) for i in range(4)]
            if None not in v: S.append(v)
        for tag, bb in (("", B), (" cut by last year's miss", B * cut if B else None)):
            f = {}
            if bb and None not in dn:
                left = bb - sum(dn); f["even"] = left / (4 - k)
                if S:
                    f["last year's split"] = left * S[0][k] / sum(S[0][k:]); f["usual split"] = left * st.mean(v[k] / sum(v[k:]) for v in S)
                    f["whole year x usual share"] = bb * st.mean(v[k] / sum(v) for v in S)
            for nm in ("even", "last year's split", "usual split", "whole year x usual share"):
                for fb in ("average of last 4", "year ago", "year ago | fixed price", "average of last 4 | fixed price"): si[f"budget{tag}, {nm}, else {fb}"] = f.get(nm) or si[fb]
                for fb in ("last quarter", "year ago", "average of last 3", "average of last 4", "average of last 6", "average of last 8", "last quarter | fixed price", "year ago | fixed price", "average of last 4 | fixed price"):
                    si[f"half budget{tag} ({nm}), half {fb}"] = half(f.get(nm), si[fb]) if f.get(nm) else si[fb]
    out["simple"] = si
    return out

def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def table(cs, title, key="simple", show=True, quiet=False, force=None):
    say = (lambda *a: None) if quiet else print
    if not cs: say(title, "- no quarters"); return None, None
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}; verd, hard = [], []
    say(f"\n### {title}: {len(cs)} quarters {qs(min(r['q'] for r in cs))} to {qs(max(r['q'] for r in cs))}")
    for me in ("quarter itself", "average quarter"):
        res = []
        for nm in dict.fromkeys(k for r in cs for k in r[key]):
            use = [r for r in cs if r[key].get(nm) is not None]
            if len(use) < .9 * len(cs): continue
            den = [r["a"] if me == "quarter itself" else avg for r in use]
            o = [abs(r["main"] - r["a"]) / d for r, d in zip(use, den)]; s = [abs(r[key][nm] - r["a"]) / d for r, d in zip(use, den)]; w = [x < y for x, y in zip(o, s)]
            res.append((st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["q"] in last8), st.mean(o), st.median(o), st.median(s), [qs(r["q"]) for x, r in zip(w, use) if not x],
                        st.mean([x for x, r in zip(o, use) if r["q"] in last8]), st.mean([x for x, r in zip(s, use) if r["q"] in last8])))
        res.sort(key=lambda r: r[:2]); h = next(r for r in res if r[1] == force) if force else res[0]
        g = grade(h[3], h[2], h[4], h[5], h[0]); g1 = grade(h[3] - 1, h[2], h[4] - 1, h[5], h[0]); held = g == "worth building" and g1 != g
        verd.append("caution" if held else g); hard.append(h[1])
        say(f"  miss as % of the {me}: hardest = {h[1]}; ours {h[5]:.1%} / rival {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: won {h[4]}, {h[9]:.1%} / {h[10]:.1%}; medians {h[6]:.1%} / {h[7]:.1%} -> {g}{' but one more lost quarter undoes it: caution' if held else ''}; lost {h[8]}")
        if show:
            for r in res[:show if show is not True else None]: say(f"      {r[1]:72s} n={r[2]} won {r[3]:2d} last8 {r[4]} rival {r[0]:.1%} (ours {r[5]:.1%})")
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v); return v, hard

def cases(seg=False):
    out = []
    for q in sorted(note):
        r = rev.get(q)
        if not r or 2020 <= q // 4 <= 2023 or q < 2019 * 4: continue
        a, rd = (r["U"], r["uon"]) if seg else (r["R"], r["on"])
        if a is None or note[q]["on"] >= rd: continue
        f = forecasts(q, seg)
        if f and f["main"] is not None: out.append(dict(q=q, a=a, lead=(rd - f["on"]).days, **f))
    return out

if __name__ == "__main__":
    C = cases()
    print(f"counted quarters: {len(C)}; days from notice to results: {[r['lead'] for r in C]}")
    print("\n===== GRADE A: against forecasts that do not use the notice"); V, hard = table(C, "Romgaz, group revenue")
    print("\n===== GRADE B: against shorter forms of our own formula"); table(C, "Romgaz, group revenue", "short")
    print("\n===== SIDE VIEWS (no effect on the verdict except the rule on blind quarters)")
    for h in dict.fromkeys(hard):
        print(f"\n## against {h}, the hardest over all")
        table([r for r in C if r["q"] not in SEEN], "blind quarters", show=False, force=h)
        table([r for r in C if r["q"] in SEEN], "quarters the scout had seen", show=False, force=h)
        table([r for r in C if r["q"] < 2020 * 4], "2019", show=False, force=h); table([r for r in C if r["q"] >= 2024 * 4], "2024 on", show=False, force=h)
        table([r for r in C if qs(r["q"]) not in ("2019Q2", "2024Q2", "2026Q2")], "without the three quarters in which the fixed price changed", show=False, force=h)
    table([r for r in C if r["q"] not in SEEN], "blind quarters, their own hardest", show=5)
    table([r for r in C if r["q"] >= 2024 * 4], "2024 on, their own hardest", show=5)
    print("\nleaving out one quarter changes the grade:", [f"{qs(r['q'])} -> {g}" for r in C for g in [table([x for x in C if x is not r], "", quiet=True)[0]] if g != V] or "never")
    S = cases(True); print(f"\n===== SECOND LINE: outside revenue of the gas segment ({len(S)} quarters)")
    if S: table(S, "gas segment", show=8); table(S, "gas segment, shorter forms", "short"); table([r for r in S if r["q"] not in SEEN], "gas segment, blind quarters", show=3)
    print("\nquarter  notice      lead share  actual  ours   miss   " + " | ".join(dict.fromkeys(hard)))
    for r in C: print(qs(r["q"]), "", r["on"], f"{r['lead']:4d}  {r['s']:.2f} {r['a']/1e3:8.0f} {r['main']/1e3:6.0f} {r['main']/r['a']-1:+7.1%}  ", " ".join(f"{r['simple'][h]/1e3:6.0f} {r['simple'][h]/r['a']-1:+.1%}" for h in dict.fromkeys(hard)), "" if r["q"] in SEEN else "  blind")
