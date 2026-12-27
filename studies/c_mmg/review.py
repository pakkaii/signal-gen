"""Independent review of the MMG test. Own code: score.py is not imported. Tonnes are taken from tonnes.csv
after review_read.py read the reports again and compared them; revenue from revenue.csv after section 1 did the same. Run: python -X utf8 review.py"""
import csv, datetime as dt, pathlib, re, statistics as st, sys
import openpyxl
import review_read as rr
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
rows = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
f = lambda x: float(x) if x not in ("", None) else 0.0
# ------------------------------------------------ half-years and prices
SEQ = ["2010"] + [f"{y}H{h}" for y in range(2011, 2027) for h in (1, 2)][:-1]
back = lambda t, j=1: SEQ[SEQ.index(t) - j] if SEQ.index(t) >= j else None
P5 = ["copper", "zinc", "lead", "gold", "silver"]; ALL = P5 + ["molybdenum", "cobalt"]
sh = openpyxl.load_workbook(H / "data/CMO-Historical-Data-Monthly.xlsx", data_only=True)["Monthly Prices"]
hd = next(r for r in sh.iter_rows(min_row=1, max_row=12) if any(str(c.value).strip().lower() == "copper" for c in r))
C = {str(c.value).strip().lower(): c.column for c in hd if c.value}
PX = {}
for r in range(hd[0].row + 1, sh.max_row + 1):
    m = re.fullmatch(r"(\d{4})M(\d\d)", str(sh.cell(r, 1).value or ""))
    if m: PX[int(m[1]), int(m[2])] = {x: sh.cell(r, C[x]).value for x in P5}
ms = lambda h: [(int(h[:4]), m) for m in (range(1, 13) if len(h) == 4 else range(1, 7) if h[-1] == "1" else range(7, 13))]
def price(m, h): return st.mean(PX[x][m] for x in ms(h)) if m in P5 else 1.0
# ------------------------------------------------ tonnes: SOLD[report][half][mine][metal]
SOLD, MADE = {}, {}
for r in rows("tonnes.csv"):
    h = r["half"].replace("FY", ""); SOLD.setdefault((r["report"], h), {})[r["mine"], r["metal"]] = f(r["sold"]); MADE.setdefault((r["report"], h), {})[r["mine"], r["metal"]] = f(r["produced"])
def in_rev(n, h): return not (n == "Las Bambas" and h < "2016H2" or n == "Dugald River" and h < "2018H2" or n == "Sepon" and h >= "2018H1")
def tonnes(rep, h):
    out = {}
    for (n, m), v in SOLD.get((rep, h), {}).items():
        if in_rev(n, h): out[n, m] = v * (.2 if (n, m) == ("Khoemacau", "silver") else 1)
    return out
def by_metal(d): return {m: sum(v for (n, x), v in d.items() if x == m) for m in ALL}
ACC = {r["metal"]: f(r["sold"]) for r in rows("accounts_tonnes.csv")}
def base(t): return {**dict.fromkeys(ALL, 0.0), **ACC} if back(t) == "2018H1" and FROZEN_BASE else by_metal(tonnes(t, back(t)))
FROZEN_BASE = True
# ------------------------------------------------ revenue read again from the results documents
def results(n):
    L = [re.sub(r"\s+", " ", l).strip() for l in (H / f"data/docs/{n}.tab").read_text(encoding="utf-8", errors="replace").split("\n")]; D = {}
    num = r"\(?([\d,]+\.\d)\)?"
    i = next((i for i, l in enumerate(L) if "REVENUE BY COMMODITY" in l), None)
    if i:
        for l in L[i:i + 25]:
            m = re.match(rf"(Copper|Zinc|Lead|Gold|Silver|Molybdenum|Cobalt|Total)(?: \(US\$ ?million\))?\d? {num}", l)
            if m and m[1].lower() not in D: D[m[1].lower()] = f(m[2].replace(",", ""))
    if "total" not in D:
        for l in L:
            m = re.match(rf"Revenue(?: \d)? {num} {num}(?: \(?[\d.]+\)?%?)?$", l)
            if m: D["total"] = f(m[1].replace(",", "")); break
    return D
STUDY = {}
for r in rows("revenue.csv"): STUDY.setdefault(r["doc"], {})[r["item"]] = f(r["value"])
DOCS = {n: results(n) for n in STUDY}
def pick(h, get):                                              # second half = year less first half, first prints
    y = h[:4]
    if len(h) == 4: return get(f"r_{y}FY")
    a = get(f"r_{y}H1")
    if h[-1] == "1": return a
    b = get(f"r_{y}FY"); return None if a is None or b is None else b - a
tot = lambda n: STUDY[n]["total"]
REV = {h: pick(h, tot) for h in SEQ}
def metal_rev(h):
    if any("metal:copper" not in STUDY[n] for n in ([f"r_{h}"] if h[-2:] == "H1" else [f"r_{h[:4]}FY"] + ([f"r_{h[:4]}H1"] if len(h) > 4 else []))): return None
    return {m: pick(h, lambda n: STUDY[n].get("metal:" + m, 0.0)) for m in ALL}
NM = ["Century", "Sepon", "Golden Grove", "Rosebery", "Kinsevere", "Las Bambas", "Dugald River", "Khoemacau"]
mine_rev = lambda h: {n: pick(h, lambda d: STUDY[d].get("mine:" + n, 0.0)) for n in NM}
HR = {}
for r in rows("hedge_in_revenue.csv"): HR[r["doc"], r["metal"]] = f(r["value"])
hedge_booked = lambda h, m: pick(h, lambda n: HR.get((n, m), 0.0))
def hedge_public(t, m=None):
    g = 0.0
    for r in rows("hedges.csv"):
        if r["half"] != t or m and r["metal"] != m: continue
        p = PX[int(r["month"][:4]), int(r["month"][5:])][r["metal"]]
        d = f(r["fixed"]) - p if r["type"] == "swap" else max(f(r["put"]) - p, 0) + min(f(r["call"]) - p, 0)
        g += d * f(r["tonnes"]) / 1e6
    return g
# ------------------------------------------------ the main formula, written from frozen_choices.json
val = lambda q, h: sum(q.get(m, 0) * price(m, h) for m in P5) / 1e6
def basket_ratio(t): k = back(t); return (REV[k] - sum(hedge_booked(k, m) for m in ALL)) / val(base(t), k)
def ours(t, hedges=True):
    k = back(t); R = metal_rev(k); new = by_metal(tonnes(t, t))
    if R:
        old = base(t); s = 0.0
        for m in ALL:
            if old[m] > 0 and R[m] > 0: s += (R[m] - hedges * hedge_booked(k, m)) / old[m] / price(m, k) * new[m] * price(m, t)
            elif m in P5: s += new[m] * price(m, t) / 1e6 * basket_ratio(t)
        return s + hedges * hedge_public(t)
    N = mine_rev(k); a, b = tonnes(t, k), tonnes(t, t); s = 0.0
    q = lambda d, n: {m: v for (x, m), v in d.items() if x == n}
    for n in sorted({x for x, _ in b}):
        src = n if N[n] > 0 and val(q(a, n), k) > 0 else "Sepon" if n == "Kinsevere" else None
        s += (N[src] / val(q(a, src), k) if src else basket_ratio(t)) * val(q(b, n), t)
    return s
def one_ratio(t): k = back(t); return REV[k] * val(by_metal(tonnes(t, t)), t) / val(base(t), k)
# ------------------------------------------------ forecasts without this half's tonnes
CLOSED = {"Century": "2016H2", "Golden Grove": "2017H1", "Sepon": "2018H1"}
gone = lambda n, t: n in CLOSED and t >= CLOSED[n]
own = lambda k: tonnes("2011H1" if k == "2010" else k, k)
def moved(k, t, hedges=True, parts=False):
    """half k's revenue at the prices of half t, closed mines out"""
    half = .5 if k == "2010" else 1; R = metal_rev(k) if k != "2010" else None; d = own(k)
    if R:
        o = {}
        for m in ALL:
            a = sum(v for (n, x), v in d.items() if x == m); g = sum(v for (n, x), v in d.items() if x == m and gone(n, t))
            o[m] = (R[m] - hedges * hedge_booked(k, m)) * price(m, t) / price(m, k) * (1 - g / a if a else 1)
        return o if parts else sum(o.values()) + hedges * hedge_public(t)
    o = {}
    for n, r in mine_rev(k).items():
        q = {m: v for (x, m), v in d.items() if x == n}; b = val(q, k)
        if r > 0 and not gone(n, t): o[n] = half * r * (val(q, t) / b if b else 1)
    return o if parts else sum(o.values())
GD = {(r["half"], r["mine"], r["metal"]): (f(r["low"]) + f(r["high"])) / 2 for r in rows("guidance.csv")}
made = lambda h, n, m: MADE.get(("2011H1" if h == "2010" else h, h), {}).get((n, m), 0.0)
MAIN = {"Sepon": "copper", "Kinsevere": "copper", "Century": "zinc", "Rosebery": "zinc", "Golden Grove": "copper", "Las Bambas": "copper", "Khoemacau": "copper", "Dugald River": "zinc"}
def expected(t, split):
    e = {}; y = int(t[:4])
    for (h, n, m), g in GD.items():
        if h != t or gone(n, t) or not in_rev(n, t): continue
        if t[-1] == "2": e[n, m] = max(g - made(f"{y}H1", n, m), 0)
        else:
            a, b = made(f"{y-1}H1", n, m), made(f"{y-1}H2", n, m); e[n, m] = g * (a / (a + b) if split and a and b else .5)
    return e
HOST = {"gold": "copper", "silver": "copper", "molybdenum": "copper", "lead": "zinc"}
def guided(t, split=False, hedges=True, byprod=False):
    k = back(t); e = expected(t, split); o = moved(k, t, hedges, parts=True)
    if metal_rev(k) and k != "2010":
        full = {m: (metal_rev(k)[m] - hedges * hedge_booked(k, m)) * price(m, t) / price(m, k) for m in ALL}; sc = {}
        for x in ("copper", "zinc"):
            q0 = sum(made(k, n, x) for n in NM if in_rev(n, k)); q1 = sum(e.get((n, x), made(k, n, x)) for n in NM if in_rev(n, t) and not gone(n, t))
            sc[x] = q1 / q0 if q0 else 1
        return sum(v * (sc.get(m) or (sc[HOST[m]] if byprod and m in HOST else 1)) for m, v in full.items()) + hedges * hedge_public(t)
    s = 0.0
    for n, x in MAIN.items():
        if gone(n, t) or not in_rev(n, t): continue
        q0 = made(k, n, x) * (.5 if k == "2010" else 1)
        if n in o: s += o[n] * (e[n, x] / q0 if (n, x) in e and q0 else 1)
        elif (n, x) in e and x == "copper": s += e[n, x] * price(x, t) / 1e6
    return s
def year_ago_guided(t):
    y = back(t, 2); e = expected(t, True)                      # guided output of this half v the same half a year ago, valued at one price
    if y is None or y == "2010": return moved(back(t), t)
    a = sum(q * price(x, t) for (n, x), q in e.items() if made(y, n, x)); b = sum(made(y, n, x) * price(x, t) for (n, x) in e if made(y, n, x))
    return moved(y, t) * (a / b if b else 1)
def index_moved(t):                                            # whole revenue times one price index, last half's sales as weights
    k = back(t); q = by_metal({a: v for a, v in own(k).items() if not gone(a[0], t)}); b = by_metal(own(k))
    return (.5 if k == "2010" else 1) * REV[k] * val(q, t) / val(b, k)
def plain(k): return REV[k] * (.5 if k == "2010" else 1)
def frozen(t):
    F = {}
    for tag, g in (("", lambda k: plain(k)), (", new prices", lambda k: moved(k, t))):
        ok = lambda j: back(t, j) and (back(t, j) != "2010" or j == 1); L = g(back(t))
        av = lambda js: st.mean(g(back(t, j)) for j in js) if all(ok(j) for j in js) else L
        F["last half" + tag] = L; F["year ago" + tag] = av([2]); F["last half and year ago" + tag] = av([1, 2]); F["same half, two years" + tag] = av([2, 4])
        for n in (3, 4, 6): F[f"average of {n}" + tag] = av(range(1, n + 1))
    F["guidance, even"] = guided(t); F["guidance, last year's split"] = guided(t, True)
    F["guidance even + last half"] = (guided(t) + moved(back(t), t)) / 2; F["guidance even + year ago"] = (guided(t) + F["year ago, new prices"]) / 2
    return F
def added(t):
    L, Y, G, S = moved(back(t), t), frozen(t)["year ago, new prices"], guided(t), guided(t, True); B = guided(t, byprod=True); Z = year_ago_guided(t)
    L0, G0 = moved(back(t), t, False), guided(t, hedges=False)
    return {"1 guidance (split) + last half": (S + L) / 2, "2 guidance (split) + year ago": (S + Y) / 2, "3 mean of guidance, last half, year ago": (G + L + Y) / 3,
            "4 middle of the same three": st.median((G, L, Y)), "5 year ago x guided growth": Z, "6 mean of 5 and last half": (Z + L) / 2,
            "7 guidance, by-products moved too": B, "8 mean of 7 and last half": (B + L) / 2, "9 last half x one price index": index_moved(t),
            "10a last half, no hedge step": L0, "10b guidance, no hedge step": G0, "10c mean of 10a and 10b": (L0 + G0) / 2,
            "11 guided output x market price": sum(q * price(x, t) for (n, x), q in expected(t, False).items()) / 1e6}
def mixes(t):
    L, G, S = moved(back(t), t), guided(t), guided(t, True); return {"mix 2:1 guidance and last half": (2 * G + L) / 3, "mix both guidance forms, last half": (G + S + L) / 3}
Q1 = {}
def first_quarter(t):
    """this half as twice its first quarter's sales (as printed again in the report used), market prices, one ratio"""
    n = f"p_{t[:4]}Q{2 if t[-1] == '1' else 4}"
    if t < "2012H1": return None
    q = {}
    for mine, m, u, v, l in rr.read(n):
        if len(v) == 7 and in_rev(mine, t): q[mine, m] = q.get((mine, m), 0) + 2 * v[3] * (.2 if mine == "Khoemacau" and m == "silver" else 1)
    k = back(t); x = {m: sum(v for (a, b), v in q.items() if b == m) for m in ("copper", "zinc", "lead")}; b = base(t)
    g = lambda d, h: sum(d[m] * price(m, h) for m in x)
    return REV[k] * g(x, t) / g(b, k)
# ------------------------------------------------ scoring
def word(M, X):
    n = len(M); w = sum(a < b for a, b in zip(M, X)); w8 = sum(a < b for a, b in zip(M[-8:], X[-8:])); a, b = st.mean(M), st.mean(X)
    s = "too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= .5 * n else "skip"
    if s == "worth building" and not ((w - 1) >= .7 * n and w8 - 1 >= 5): s = "caution (70% reached, lost if one win flips: frozen rule holds it at caution)"
    return w, w8, a, b, s
LEFT = {"2016H1", "2016H2", "2018H1"}; T = [t for t in SEQ[1:] if t not in LEFT]
CNT = [t for t in T if t != "2011H1" and not "2020" <= t[:4] <= "2023"]
er = lambda x, t: abs(x / REV[t] - 1) * 100
def show(nm, per, fn, main=None):
    M = [er((main or MAINF)[t], t) for t in per]; X = [er(fn(t), t) for t in per]; w, w8, a, b, s = word(M, X)
    print(f"  {nm:42s} miss {b:6.2f} (middle {st.median(X):5.2f}) | ours {a:.2f}, won {w}/{len(per)}, last 8 {w8} | {s}"); return b
if __name__ == "__main__":
    MAINF = {t: ours(t) for t in SEQ[1:]}
    print("1. REVENUE READ AGAIN"); bad = n = 0
    for d in STUDY:
        for a, b in STUDY[d].items():
            k = a.replace("metal:", "")
            if a.startswith("mine"): continue
            n += 1; v = DOCS[d].get(k)
            if v is None or abs(v - b) > .05: bad += 1; print("  ", d, a, "study", b, "my reader", v)
    print(f"  {n} totals and metals compared, {bad} not the same or not found by my reader")
    print("\n2. MAIN SCORE"); FR = {t: frozen(t) for t in SEQ[1:]}
    res = {k: show(k, CNT, lambda t, k=k: FR[t][k]) for k in FR[CNT[0]]}; hard = min(res, key=res.get); print("  hardest:", hard)
    show("second grade: one ratio for all metals", CNT, one_ratio)
    F1 = re.findall(r"^(\d{4}H\d)\s+(?:yes|no)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)", (H / "out_first.txt").read_text(encoding="utf-8"), re.M)
    off = [(h, a, round((MAINF[h] / REV[h] - 1) * 100, 1), b, round((FR[h][hard] / REV[h] - 1) * 100, 1)) for h, a, b, c in F1 if abs(f(a) - (MAINF[h] / REV[h] - 1) * 100) > .06 or abs(f(b) - (FR[h][hard] / REV[h] - 1) * 100) > .06]
    print("  half-years that differ from out_first.txt (study, mine; rival study, mine):", off or "none of", len(F1))
    print("\n3. RIVALS ADDED IN REVIEW (list committed first)"); AD = {t: added(t) for t in SEQ[1:]}; MX = {t: mixes(t) for t in SEQ[1:]}
    r2 = {k: show(k, CNT, lambda t, k=k: AD[t][k]) for k in AD[CNT[0]]}
    print("  mixtures, not counted"); [show(k, CNT, lambda t, k=k: MX[t][k]) for k in MX[CNT[0]]]
    best = min({**res, **r2}, key=lambda k: {**res, **r2}[k]); print("  hardest of all natural ones:", best)
    ANY = {t: {**FR[t], **AD[t]} for t in SEQ[1:]}
    print("  signal, information only: first quarter doubled, from 2012")
    c2 = [t for t in CNT if t >= "2012H1"]; show("first quarter's tonnes x 2", c2, first_quarter); show("the same with last half", c2, lambda t: (first_quarter(t) + FR[t]["last half, new prices"]) / 2)
    print("\n4. LEFT-OUT HALF-YEARS (ours, frozen hardest; per cent)")
    for t in ("2011H1", "2016H1", "2016H2", "2018H1"): print(f"  {t}: ours {(MAINF[t]/REV[t]-1)*100:+.1f}, rival {(FR[t][hard]/REV[t]-1)*100:+.1f}, last half as it was {(plain(back(t))/REV[t]-1)*100:+.1f}, won {er(MAINF[t],t) < er(FR[t][hard],t)}")
    sets = {"counted": CNT, "with the first half of 2011": ["2011H1"] + CNT, "with all four left out": [t for t in SEQ[1:] if not "2020" <= t[:4] <= "2023"], "with 2011H1 and 2018H1": [t for t in SEQ[1:] if not "2020" <= t[:4] <= "2023" and t[:4] != "2016"],
            "with 2020 to 2023": [t for t in T if t != "2011H1"], "before 2020": [t for t in CNT if t < "2020"], "since 2024": [t for t in CNT if t > "2024"],
            "without 2015H2, 2017H1": [t for t in CNT if t not in ("2015H2", "2017H1")]}
    gain = sorted(CNT, key=lambda t: er(MAINF[t], t) - er(FR[t][hard], t)); sets["without the two best (" + ", ".join(gain[:2]) + ")"] = [t for t in CNT if t not in gain[:2]]
    print("\n5. ROBUSTNESS: against the frozen hardest, then against the hardest of all natural ones chosen again for that set")
    for nm, per in sets.items():
        show(nm, per, lambda t: FR[t][hard]); b = min(ANY[per[0]], key=lambda k: st.mean(er(ANY[t][k], t) for t in per)); show("   -> " + b, per, lambda t: ANY[t][b])
    print("  one half-year left out at a time:", {s: [x for x in CNT if word([er(MAINF[t], t) for t in CNT if t != x], [er(FR[t][hard], t) for t in CNT if t != x])[4][:7] == s] for s in ("worth b", "caution", "skip")})
    d = [er(FR[t][hard], t) - er(MAINF[t], t) for t in CNT]; print(f"  mean gain {st.mean(d):.2f} points, standard error {st.stdev(d)/len(d)**.5:.2f}")
    w = sum(x > 0 for x in d); print(f"  wins {w}; one more {w+1}/19 = {100*(w+1)/19:.0f}%, one fewer {w-1}/19")
    print("\n6. SECOND HALF OF 2018, base tonnes put right"); FROZEN_BASE = False; q = tonnes("2018H2", "2018H1")
    # Dugald River counts from 1 May 2018: May and June taken as two thirds of the June quarter (28,737 t zinc, 4,533 t lead)
    good = by_metal(q); good["zinc"] += 28737 * 2 / 3; good["lead"] += 4533 * 2 / 3
    o = base; base = lambda t: good if t == "2018H2" else o(t); fix = {**MAINF, "2018H2": ours("2018H2")}; one = one_ratio("2018H2"); base = o; FROZEN_BASE = True
    print(f"  first score {(MAINF['2018H2']/REV['2018H2']-1)*100:+.1f}%, repaired {(fix['2018H2']/REV['2018H2']-1)*100:+.1f}%, one ratio {(one/REV['2018H2']-1)*100:+.1f}%")
    show("all 19 with the repair", CNT, lambda t: FR[t][hard], fix); show("one ratio, with the repair", CNT, lambda t: one if t == "2018H2" else one_ratio(t), fix)
    print("\n7. HEDGES"); nh = {t: ours(t, False) for t in SEQ[1:]}; show("ours without hedges v 10c", CNT, lambda t: AD[t]["10c mean of 10a and 10b"], nh); show("ours without hedges v frozen hardest", CNT, lambda t: FR[t][hard], nh)
    print("  2024 to 2026, with and without:", [(t, round((MAINF[t] / REV[t] - 1) * 100, 1), round((nh[t] / REV[t] - 1) * 100, 1)) for t in CNT[-5:]])
    print("\n8. OTHER GRADES"); 
    show("one ratio itself v frozen hardest", CNT, lambda t: FR[t][hard], {t: one_ratio(t) for t in SEQ[1:]})
    print("\n9. DATES"); D = {r["name"]: r["filed_hk_time"] for r in rows("documents.csv")}; day = lambda n: dt.datetime.strptime(D[n][:10], "%d/%m/%Y").date()
    al = sorted((day(n), n) for n in D if n.startswith("o_"))
    for t in CNT:
        p, r = day(f"p_{t[:4]}Q{2 if t[-1] == '1' else 4}"), day("r_" + (t if t[-1] == "1" else t[:4] + "FY")); e = dt.date(int(t[:4]), 6, 30) if t[-1] == "1" else dt.date(int(t[:4]), 12, 31)
        u = re.search(r"/(\d{4})/(\d{4})/", next(x["url"] for x in rows("documents.csv") if x["name"] == f"p_{t[:4]}Q{2 if t[-1] == '1' else 4}"))
        print(f"  {t}: report {p} ({(p-e).days} days after the half; web address {u[1]}-{u[2]}), results {r}, lead {(r-p).days}; other notices from the half's end to the results: {[(str(a), 'before' if a < p else 'after') for a, _ in al if e < a < r]}")
    print("\n10. CHECKS ADDED AFTER THE FIRST RUN (information only)")
    rv = "guidance even + last half"; keep = {k: dict(v) for k, v in PX.items()}; X, Y = {}, {}
    for t in CNT:
        a, b = ms(t)[-1]; PX[a, b] = keep[a, b - 1]; X[t] = ours(t); Y[t] = frozen(t)[rv]; PX[a, b] = keep[a, b]
    show("last month's price not out yet (month before used)", CNT, lambda t: Y[t], X)
    show("mean of 11 and last half", CNT, lambda t: (AD[t]["11 guided output x market price"] + FR[t]["last half, new prices"]) / 2)
    up = lambda F: sum((F(t) > REV[back(t)]) == (REV[t] > REV[back(t)]) for t in CNT)
    print("  direction right, of 19: ours", up(lambda t: MAINF[t]), "frozen hardest", up(lambda t: FR[t][rv]), "one ratio", up(one_ratio))
    old = H.parent / "3_gas_storage/data/CMO-Historical-Data-Monthly.xlsx"
    if old.exists():
        s2 = openpyxl.load_workbook(old, data_only=True)["Monthly Prices"]; d = []
        c2 = {str(c.value).strip().lower(): c.column for c in s2[hd[0].row] if c.value}
        for r in range(hd[0].row + 1, s2.max_row + 1):
            m = re.fullmatch(r"(\d{4})M(\d\d)", str(s2.cell(r, 1).value or ""))
            if m and m[1] >= "2010": d += [(abs(s2.cell(r, c2[x]).value / PX[int(m[1]), int(m[2])][x] - 1) * 100, m[0], x) for x in P5]
        print("  price file:", sh.cell(4, 1).value, "| older copy:", s2.cell(4, 1).value, "| prices since 2010 compared", len(d), "changed by more than 0.1%:", [(a, x, round(q, 2)) for q, a, x in d if q > .1])
