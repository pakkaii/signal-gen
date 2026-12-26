"""Independent review of the Contact Energy test, 26 December 2026. Own code, written from frozen_choices.json; does not import score.py.
Everything here was made after the first score, so nothing in it can raise the verdict."""
import csv, datetime as dt, html, re, statistics as st, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8"))); D = dt.date.fromisoformat

# ---- 1. six reports read again by eye (last two columns), against data/lines.csv
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_review_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
O = ["sales", "netback", "coe"]; N = ["sales", "netback", "energy_cost", "contracted", "steam", "net_rev", "spot_sales", "acquired", "output", "unit_cost", "exposed", "gwap", "lwap"]
L = rows("data/lines.csv"); bad = 0
for r, cols in EYE.items():
    for c, v in zip(("own", "year_ago"), cols):
        x = next(l for l in L if l["report"] == r and l["col"] == c); bad += sum(abs(float(x[k]) - z) > .001 for k, z in zip(O if len(v) == 3 else N, v))
print(f"1. {len(EYE)} monthly reports read again, {sum(len(a) + len(b) for a, b in EYE.values())} numbers: {bad} differ")

# ---- 2. the sum
def S(l):
    g = lambda k: float(l[k])
    if l["form"] == "old": return (g("netback") - g("coe")) * g("sales") / 1000
    return ((g("netback") - g("energy_cost")) * g("sales") + (g("contracted") + g("steam")) * g("net_rev") - g("output") * g("unit_cost") + (g("spot_sales") + g("acquired")) * g("gwap") - g("exposed") * g("lwap")) / 1000
CUM = {(l["half_end"], l["col"]): S(l) for l in L}
def tab(y, h, c): return CUM[f"{y}H1", c] if h == 1 else CUM[f"{y}H2", c] - CUM[f"{y}H1", c]
# ---- figures
EB = rows("ebitdaf.csv"); prev = lambda y, h, n=1: ((y * 2 + h - 1 - n) // 2, (y * 2 + h - 1 - n) % 2 + 1)
def newest(per, before, tag):
    c = [e for e in EB if e["period"] == per and D(e["printed"]) < before and e["tag"] in (tag, "both")]
    return float(max(c, key=lambda e: e["printed"])["value_nzd_m"]) if c else None
def past(y, h, before, tag):
    for t in (tag, "total"):
        a = newest(f"{y}H1", before, t)
        if h == 1 and a is not None: return a
        b = newest(f"{y}FY", before, t)
        if h == 2 and a is not None and b is not None: return b - a
def first(per, tag): e = next(e for e in EB if e["period"] == per and e["kind"] == "first print" and e["tag"] == tag); return float(e["value_nzd_m"]), D(e["printed"])
SAVED = {r["half"]: D(r["saved"]) for r in rows("reports.csv")}; GD = rows("guidance.csv")
ALL = [(int(k[:4]), int(k[5])) for k in SAVED]; P = [p for p in ALL if not 2020 <= p[0] - (p[1] == 1) <= 2023]
nm = lambda p: ("Jul-Dec " + str(p[0] - 1)) if p[1] == 1 else ("Jan-Jun " + str(p[0]))
A, RES, FD, M, F, G = {}, {}, {}, {}, {}, {}
for p in ALL:
    y, h = p; t = "cont" if p >= (2019, 2) else "total"; a = first(f"{y}H1", t)
    if h == 2: b = first(f"{y}FY", t); a = (b[0] - a[0], b[1])
    A[p], RES[p] = a; FD[p] = SAVED[f"{y}H{h}"] + dt.timedelta(4)
    m = lambda q, p=p, t=t: past(q[0], q[1], FD[p], t); M[p] = m
    F[p] = tab(y, h, "own") + m((y - 1, h)) - tab(y, h, "year_ago")
    g = [x for x in GD if int(x["year"]) == y and D(x["printed"]) < FD[p]]; G[p] = float(max(g, key=lambda x: x["printed"])["mid"]) if g else None
e = lambda x, p: abs(x / A[p] - 1) * 100
def word(ps, a, b):
    w = sum(e(a[p], p) < e(b[p], p) for p in ps); w8 = sum(e(a[p], p) < e(b[p], p) for p in ps[-8:]); x, z = st.mean(e(a[p], p) for p in ps), st.mean(e(b[p], p) for p in ps)
    v = "too few" if len(ps) < 12 else "worth building" if w >= .7 * len(ps) and w8 >= 5 and x < z else "caution" if x <= .9 * z and w >= .5 * len(ps) else "skip"
    return w, w8, x, z, v
def show(name, r, ps=P, a=F): w, w8, x, z, v = word(ps, a, r); print(f"   {name:62s} {x:5.2f}% v {z:5.2f}%  won {w:2d} of {len(ps)}, last 8 {w8}  {v}")
# ---- readings of the outlook
def outlook(p, kind):
    y, h = p; m = M[p]; g = G[p]
    if not g: return None
    ya, oth = m((y - 1, h)), m((y - 1, 3 - h))
    if kind == "share": return g * ya / (ya + oth)
    if kind == "rest or half": return g / 2 if h == 1 else g - m((y, 1))
    if kind == "rest or share": return g * ya / (ya + oth) if h == 1 else g - m((y, 1))
def riv(kind, other): return {p: outlook(p, kind) or other(p) for p in P}
avg = lambda k: (lambda p: st.mean(M[p](prev(*p, i)) for i in range(1, k + 1)))
two = lambda p: (M[p](prev(*p, 2)) + (M[p](prev(*p, 4)) or M[p](prev(*p, 2)))) / 2
hard, late = riv("share", two), riv("share", avg(4))
print("\n2. rebuild"); show("hardest named beforehand", hard); show("found afterwards: average of last four halves", late)
old = {r["half"]: r for r in rows("periods.csv")}
print("   largest gap to periods.csv, points:", round(max(max(abs((F[p] / A[p] - 1) * 100 - float(old[f'{p[0]}H{p[1]}']["main_miss_pct"])), abs((hard[p] / A[p] - 1) * 100 - float(old[f'{p[0]}H{p[1]}']["hardest_miss_pct"])) if p in P else 0) for p in ALL), 2))

print("\n3. rivals: smooth averages of every length, with each reading of the outlook put in where in print")
for kind in ("share", "rest or half", "rest or share"):
    for k in range(1, 9):
        if all(all(M[p](prev(*p, i)) for i in range(1, k + 1)) for p in P if not G[p]): show(f"{kind}; last {k} halves", riv(kind, avg(k)))
show("last four halves alone, no outlook", {p: avg(4)(p) for p in P if M[p](prev(*p, 4))}, [p for p in P if M[p](prev(*p, 4))])
print("   other sensible ones")
show("share; middle value of the last four", riv("share", lambda p: st.median(M[p](prev(*p, i)) for i in range(1, 5))))
show("share; 3/4 average of four + 1/4 last half", riv("share", lambda p: .75 * avg(4)(p) + .25 * M[p](prev(*p))))
r = riv("share", avg(4)); r[(2019, 2)] = 240.0; show("same, half of next year's 480 for Jan-Jun 2019", r)
mix = {p: (outlook(p, "share") + outlook(p, "rest or half")) / 2 if G[p] else avg(4)(p) for p in P}; show("mean of two outlook readings; last four halves", mix)
print("   the later rival, half by half: ours, rival, won")
for p in P: print(f"     {nm(p)}  {(F[p] / A[p] - 1) * 100:+5.1f} {(late[p] / A[p] - 1) * 100:+6.1f}  {'won' if e(F[p], p) < e(late[p], p) else 'LOST'}  {'outlook' if G[p] else 'average'}")

print("\n4. fragility")
nos = [p for p in P if p < (2024, 2)]; show("without the five partly seen, named rival", hard, nos); show("without the five partly seen, later rival", late, nos)
for lab, r in (("named", hard), ("later", late)): print(f"   {lab}: leave one out ->", {nm(x): (lambda z: f"{z[0]}/12 {z[4]}")(word([p for p in P if p != x], F, r)) for x in P})
print("\n5. carry-forward: bases that need care")
B = dict(F); B[(2025, 1)] += 8; T = dict(A)
print(f"   Jul-Dec 2024 with the 8m write-off told in the June 2024 report put back: {(B[(2025, 1)] / A[(2025, 1)] - 1) * 100:+.1f}%")
A[(2024, 2)] = 329; r2 = dict(hard); print(f"   Jan-Jun 2024 as 663 less 334 (write-offs out of both): ours {(F[(2024, 2)] / 329 - 1) * 100:+.1f}%, named rival {(hard[(2024, 2)] / 329 - 1) * 100:+.1f}%")
show("both together, named rival", hard, P, B); show("both together, later rival", late, P, B); A.update(T)
fp = dict(F); fp[(2024, 2)] = F[(2024, 2)] - M[(2024, 2)]((2023, 2)) + (573 - 246); fp[(2025, 2)] = F[(2025, 2)] - M[(2025, 2)]((2024, 2)) + (663 - 325)
fp[(2018, 1)] += 261 - 264; fp[(2018, 2)] += (494 - 261) - (501 - 264); show("first-printed year-ago figures only, named rival", hard, P, fp); show("first-printed year-ago figures only, later rival", late, P, fp)

print("\n6. what the sum leaves out: reported less plain sum, beside the company's own corporate cost (results slides), NZ$ m")
CORP = {(2019, 1): 13, (2019, 2): 26 - 13, (2024, 1): 28, (2024, 2): 51 - 28, (2025, 1): 37, (2025, 2): 73 - 37, (2026, 1): 52, (2026, 2): 93 - 52}
for p, c in CORP.items(): print(f"   {nm(p)}  gap {A[p] - tab(*p, 'own'):+6.1f}   corporate cost -{c}{'   (sum less this, +13 bottled gas)' if p == (2019, 1) else ''}")
print("   our misses, NZ$ m:", {nm(p): round(F[p] - A[p], 1) for p in P}, " mean", round(st.mean(F[p] - A[p] for p in P), 1))
print("   Jul-Dec 2025, Manawa cost printed in the report itself (19.2) in place of the year-ago 10:", f"{((F[(2026, 1)] - 19.2 + 10) / A[(2026, 1)] - 1) * 100:+.1f}%")

print("\n7. days: the PDF's stamp, the date on the company's own list page, results")
t = html.unescape(open("data/contact_oplist.html", encoding="utf-8").read()); W = {}
for d, x in re.findall(r'"date":"([^"]+)"(.{0,400}?)"links"', t):
    q = re.search(r"Operating Report for (June|December) (\d{4})", x)
    if q: W[(int(q[2]) + (q[1] == "December"), 1 if q[1] == "December" else 2)] = dt.datetime.strptime(d[:11].title(), "%d %b %Y").date()
lead, late_ = [], []
for p in ALL:
    s, w = SAVED[f"{p[0]}H{p[1]}"], W[p]; use = w if w > s else s; print(f"   {nm(p)}  stamp {s}  list {w}  ({(w - s).days:+d})  forecast {FD[p]}  results {RES[p]}  days {(RES[p] - FD[p]).days}, from the later of stamp and list + 1: {(RES[p] - use).days - 1}{'' if p in P else '  not counted'}{'   LISTED AFTER FORECAST DAY' if w > FD[p] else ''}")
    if p in P: lead.append((RES[p] - use).days - 1)
print("   counted halves: shortest", min(lead), "middle", st.median(lead))
