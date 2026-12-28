"""Independent review of the Bonava test, 28 December 2026. Written from frozen_choices.json and its two amendments, not from score.py.
Reads the private tables in data/. Prints revenue, forecasts and scores only, never a count of homes.
Run: python -I -X utf8 review.py > out_review.txt"""
import json, pathlib
from statistics import mean
D = pathlib.Path(__file__).resolve().parent / "data"
J = json.loads((D / "inputs.json").read_text(encoding="utf8"))
def back(q, n):
    y, k = int(q[:4]), int(q[5]) - 1 - n
    return f"{y + k // 4}Q{k % 4 + 1}"
act = J["actual"]; CAL = J["calendar"]
ERA = lambda q: "old" if q < "2020" else "new"
def T(name, q):
    return {a: b for a, b in J[name][ERA(q)].items() if a < q and b is not None}
quarters = [q for q in sorted(act) if q in CAL]

# ---- revenue per home, and the bar in money
def per_home(q, land, kind):
    S = J["country"][J["scheme"][q]]
    if land not in S: land = J["alias"].get(land, land)
    last4 = sorted({a for t in S.values() for a in t if a < q})[-4:]
    tot = lambda l, f: sum(S[l].get(a, {}).get(f, 0) or 0 for a in last4)
    if land in S:
        split = "sales_cons" in S[land][last4[-1]]
        if split and tot(land, "homes_" + kind) >= 20: return tot(land, "sales_" + kind) / tot(land, "homes_" + kind)
        if tot(land, "homes") >= 20: return tot(land, "sales") / tot(land, "homes")
    return sum(tot(l, "sales") for l in S) / sum(tot(l, "homes") for l in S)
def rev_home(q, n):
    r, h = T("revenue", q), T("homes", q); ks = [back(q, i) for i in range(1, n + 1)]
    return sum(r[x] for x in ks) / sum(h[x] for x in ks) if all(x in r and x in h for x in ks) else None
def bar_money(q, sold=True, land=True, cal=CAL):
    c = cal[q]; money = 0
    everything = sum(c["cons"].values()) + sum(c["inv"].values())
    for kind in ("cons", "inv"):
        part = c[kind]; n = sum(part.values())
        if n == 0: continue
        share = c["sold_all"] / everything if "sold_all" in c else c["sold_" + kind] / n
        v = 0
        for l, h in part.items():
            if not land: v += h * rev_home(q, 4)
            elif l == "ALL":
                w = c["inv_weights"]; v += h * sum(w[x] * per_home(q, x, "inv") for x in w) / sum(w.values())
            else: v += h * per_home(q, l, kind)
        money += v * (min(1, share) if sold else 1)
    return money
def slip(q, **kw):
    r = T("revenue", q)
    ks = [x for x in (back(q, i) for i in range(1, 9)) if x in CAL and x in r][:4]
    if not ks: return 1
    xs = [bar_money(x, **kw) for x in ks]; pad = (4 - len(ks)) * mean(xs)
    return (sum(r[x] for x in ks) + pad) / (sum(xs) + pad)

# ---- rivals
def rivals(q):
    R, H, P, M, ST, SO = (T(n, q) for n in ("revenue", "homes", "sold_in_production", "order_book", "starts", "homes_sold"))
    r = lambda n: R.get(back(q, n))
    A = {m: mean(r(i) for i in range(1, m + 1)) if all(r(i) is not None for i in range(1, m + 1)) else None for m in (3, 4, 6, 8)}
    def safe(f):
        try: return f()
        except (TypeError, KeyError, ZeroDivisionError): return None
    ya, two = r(4), safe(lambda: (r(4) + r(8)) / 2)
    a = {"last": r(1), "year ago": ya, "half last/year ago": safe(lambda: (r(1) + ya) / 2), "ya x growth": safe(lambda: ya * r(1) / r(5)),
         "ya x half growth": safe(lambda: ya * (1 + r(1) / r(5)) / 2), "ya x growth of 4": safe(lambda: ya * A[4] / mean(r(i) for i in range(5, 9))),
         "ya + change": safe(lambda: ya + r(1) - r(5)), "same quarter 2 years": two}
    for m in A:
        a[f"avg {m}"] = A[m]; a[f"half ya, avg {m}"] = safe(lambda: (ya + A[m]) / 2); a[f"half 2 years, avg {m}"] = safe(lambda: (two + A[m]) / 2)
    b1, b5 = back(q, 1), back(q, 5)
    for nm, seq in (("order book", (M, P)), ("sold homes in production", (P,))):
        g = next((t[b1] / t[b5] for t in seq if b1 in t and b5 in t), None)
        a[f"ya x {nm} growth"] = safe(lambda: ya * g); a[f"ya x half {nm} growth"] = safe(lambda: ya * (1 + g) / 2)
        for lab, ks in (("last 4", (1, 2, 3, 4)), ("same quarter 2 years", (4, 8))):
            t = next((t for t in seq if b1 in t and all(back(q, i + 1) in t for i in ks)), None)
            a[f"{nm} x conversion {lab}"] = safe(lambda: t[b1] * sum(r(i) for i in ks) / sum(t[back(q, i + 1)] for i in ks))
        for m in A: a[f"half ya x {nm} growth, avg {m}"] = safe(lambda: (ya * g + A[m]) / 2)
    a["starts 4-7 quarters ago"] = safe(lambda: mean(ST[back(q, i)] for i in (4, 5, 6, 7)) * rev_home(q, 4))
    a["ya x growth in homes sold"] = safe(lambda: ya * sum(SO[back(q, i)] for i in range(1, 5)) / sum(SO[back(q, i)] for i in range(5, 9)))
    G = [o for o in J["outlook"] if o["in_report"] < q and str(o["year"]) == q[:4]]
    n = int(q[5]) - 1
    for lab in ("even", "last year"):
        e = None
        if G:
            ly = [R[f"{int(q[:4]) - 1}Q{i}"] for i in (1, 2, 3, 4)]
            left = max(0, sum(ly) * (1 + G[-1]["growth"]) - sum(R[f"{q[:4]}Q{i + 1}"] for i in range(n)))
            e = left / (4 - n) if lab == "even" else left * ly[n] / sum(ly[n:])
        for fl, fv in (("ya", ya), ("avg 4", A[4]), ("2 years", two)): a[f"outlook {lab}/{fl}"] = e if e is not None else fv
    due = lambda x: sum(CAL[x]["cons"].values()) + sum(CAL[x]["inv"].values())
    c = {"due x rev/home 4": safe(lambda: due(q) * rev_home(q, 4)), "due x rev/home 8": safe(lambda: due(q) * rev_home(q, 8)), "due x rev/home last": safe(lambda: due(q) * r(1) / H[b1]),
         "due x rev/home year ago": safe(lambda: due(q) * ya / H[back(q, 4)]), "ya x growth in due": safe(lambda: ya * due(q) / due(back(q, 4))),
         "half due, year ago": safe(lambda: (due(q) * rev_home(q, 4) + ya) / 2)}
    for m in A: c[f"half due, avg {m}"] = safe(lambda: (due(q) * rev_home(q, 4) + A[m]) / 2)
    b = {"country only": bar_money(q, sold=False), "country + slippage": bar_money(q, sold=False) * slip(q, sold=False), "sold share + country": bar_money(q)}
    stand = (ya + A[4]) / 2
    return [{x: (y if y is not None else stand) for x, y in d.items()} for d in (a, c, b)]

def miss(f, how, ks): 
    base = mean(act[q] for q in ks)
    return [100 * abs(f[q] - act[q]) / (base if how == 1 else act[q]) for q in ks]
def show(title, ks, mine, pools):
    print(title)
    for how in (1, 2):
        o = miss(mine, how, ks); best = min(pools, key=lambda n: mean(miss(pools[n], how, ks))); e = miss(pools[best], how, ks)
        w = [x < y for x, y in zip(o, e)]; n = len(ks); mo, me = mean(o), mean(e)
        word = "too few" if n < 12 else "worth building" if sum(w) >= .7 * n and sum(w[-8:]) >= 5 and mo < me else "caution" if mo <= .9 * me and sum(w) >= .5 * n else "skip"
        print(f"  measure {how}: ours {mo:.1f}%, hardest '{best}' {me:.1f}%, won {sum(w)} of {n}, last 8 {sum(w[-8:])} (ours {mean(o[-8:]):.1f}%, it {mean(e[-8:]):.1f}%) -> {word}")
ours = {q: bar_money(q) * slip(q) for q in quarters}
RV = {q: rivals(q) for q in quarters}
pool = lambda *g: {n: {q: RV[q][i][n] for q in quarters} for i in g for n in RV[quarters[0]][i]}
if __name__ == "__main__":
    print("quarter: reported, our forecast"); print("  " + "; ".join(f"{q} {act[q]:.0f} {ours[q]:.0f}" for q in quarters))
    print("rivals:", len(pool(0)), "without the calendar,", len(pool(1)), "with it")
    show("READING 1", quarters, ours, pool(0)); show("READING 2", quarters, ours, pool(0, 1)); show("GRADE B", quarters, ours, pool(1, 2))
    for lab, g in (("reading 1", (0,)), ("reading 2", (0, 1))):
        show(f"2016 to 2019, {lab}", [q for q in quarters if q < "2020"], ours, pool(*g)); show(f"2024 on, {lab}", [q for q in quarters if q > "2020"], ours, pool(*g))

    # ---- finding: the past figures of 2022 and January-March 2023 still held Norway. Put right from the reports' own comparison columns.
    fix = json.loads((D / "review_restated.json").read_text(encoding="utf8"))
    print("\nFINDING. Past group revenue used, and the same quarters without Norway as printed before 2024:")
    print("  " + "; ".join(f"{q} {J['revenue']['new'][q]:.0f} -> {v}" for q, v in fix["revenue"].items()))
    def run(names, tag):
        keep = {n: dict(J[n]["new"]) for n in names}
        for n in names: J[n]["new"].update(fix[n])
        o = {q: bar_money(q) * slip(q) for q in quarters}; r = {q: rivals(q) for q in quarters}
        p = lambda *g: {n: {q: r[q][i][n] for q in quarters} for i in g for n in r[quarters[0]][i]}
        print("  our forecasts that move: " + "; ".join(f"{q} {ours[q]:.0f} -> {o[q]:.0f}" for q in quarters if abs(o[q] - ours[q]) > .5))
        show(f"{tag}: READING 1", quarters, o, p(0)); show(f"{tag}: READING 2", quarters, o, p(0, 1)); show(f"{tag}: GRADE B", quarters, o, p(1, 2))
        for n in names: J[n]["new"] = keep[n]
        return o, r
    run(["revenue", "homes"], "revenue and homes booked put right")
    o2, r2 = run([n for n in fix if n != "note"], "ALL PUT RIGHT")
    p2 = lambda *g: {n: {q: r2[q][i][n] for q in quarters} for i in g for n in r2[quarters[0]][i]}
    show("ALL PUT RIGHT, country only against rivals without the calendar (looked at afterwards, does not count)", quarters, p2(2)["country only"], p2(0))
    def word(ks, mine, pools):
        W = []
        for how in (1, 2):
            o = miss(mine, how, ks); e = min((miss(p, how, ks) for p in pools.values()), key=mean); w = [x < y for x, y in zip(o, e)]
            W.append(2 if sum(w) >= .7 * len(ks) and sum(w[-8:]) >= 5 and mean(o) < mean(e) else 1 if mean(o) <= .9 * mean(e) and sum(w) >= .5 * len(ks) else 0)
        return ("skip", "caution", "worth building")[min(W)]
    for lab, g in (("reading 1", (0,)), ("reading 2", (0, 1))):
        print(f"  all put right, one quarter left out, {lab}: words seen", sorted({word([x for x in quarters if x != q], o2, p2(*g)) for q in quarters}))
    # ---- which date does the removed calendar belong to? Totals of all rows against homes in production, from the same company file. Only gaps in % are printed.
    import openpyxl, re
    wb = openpyxl.load_workbook(D / "excel" / "finstat.xlsx", data_only=True); s, c = wb["Segments-Q"], wb["Estimated_completions-Q"]
    col = {x.value: x.column for x in s[6] if x.value in ("2026 Q2", "2026 Q3")}; txt = lambda w, r: " ".join(str(w.cell(r, k).value) for k in range(1, 8) if isinstance(w.cell(r, k).value, str))
    group = False; prod = []
    for r in range(7, s.max_row + 1):
        t = txt(s, r)
        if t.startswith("Heading3"): group = "Bonava Group" in t
        if group and re.search(r"Housing units in ongoing production, (consumers|investors)", t): prod.append({q: s.cell(r, k).value for q, k in col.items()})
    tot = [max(v for k in range(5, c.max_column + 1) if isinstance(v := c.cell(r, k).value, (int, float))) for r in range(8, c.max_row + 1) if txt(c, r).startswith("total antal")][:2]
    print("\nREMOVED CALENDAR: its total (homes for consumers, for investors) against homes in production in the company's own table")
    for q in ("2026 Q2", "2026 Q3"): print(f"  end of {q}: " + ", ".join(f"{100 * (a / p[q] - 1):+.1f}%" for a, p in zip(tot, prod)))
