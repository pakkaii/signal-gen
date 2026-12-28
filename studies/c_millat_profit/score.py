"""Scorer, written and committed before any gross profit was tabled. Reads frozen_choices.json, data/profit.csv
(quarter, sales, gross_profit, authorised; Rs thousand) and ../c_millat/units_monthly.csv."""
import csv, datetime as dt, json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
F = json.loads((H / "frozen_choices.json").read_text("utf8"))
D = dt.date.fromisoformat
def shift(q, n):
    k = int(q[:4]) * 4 + int(q[5]) - 1 + n
    return f"{k // 4}Q{k % 4 + 1}"
def start(q): return dt.date(int(q[:4]), int(q[5]) * 3 - 2, 1)
def cutoff(q, day): return start(shift(q, 1)).replace(day=day)
def months(q): return [f"{q[:4]}-{m:02d}" for m in range(int(q[5]) * 3 - 2, int(q[5]) * 3 + 1)]
def open_share(q):
    n = (start(shift(q, 1)) - start(q)).days; shut = set()
    for a, b in F["plant_stops"]: shut |= {i for i in range(n) if D(a) <= start(q) + dt.timedelta(i) <= D(b)}
    return 1 - len(shut) / n
def price(q):
    p = 1.0
    for k, v in F["price_index_steps"].items(): p *= v if q >= k else 1
    return p


def load():
    fig = {r["quarter"]: (float(r["gross_profit"]), float(r["sales"]), D(r["authorised"])) for r in csv.DictReader(open(H / "data/profit.csv"))}
    u = {r["month"]: int(r["units"]) for r in csv.DictReader(open(H / "../c_millat/units_monthly.csv", encoding="utf8"))}
    return fig, {q: sum(u[m] for m in months(q)) for q in fig if all(m in u for m in months(q))}


def bases(q, fig, fd, stops, steps):
    """rivals without the count; stops / steps switch the open-day and list-price steps on"""
    adj = lambda p: (open_share(q) / open_share(p) if stops else 1) * (price(q) / price(p) if steps else 1)
    def get(n, i):
        p = shift(q, n)
        return fig[p][i] * adj(p) if p in fig and fig[p][2] < fd else None
    a, s = (lambda n: get(n, 0)), (lambda n: get(n, 1))
    mean = lambda n, k=0, f=a: sum(f(-i - k) for i in range(1, n + 1)) / n
    m4 = lambda: mean(4) / mean(4, 0, s)
    seas = lambda n: st.median([a(-4 * y) / mean(n, 4 * y) for y in (1, 2)])
    B = {"last": lambda: a(-1), "yearago": lambda: a(-4), "yearago_x_growth": lambda: a(-4) * a(-1) / a(-5),
         "last_x_season": lambda: a(-1) * st.median([a(-4 * y) / a(-4 * y - 1) for y in (1, 2)]),
         "avg2y": lambda: (a(-4) + a(-8)) / 2, "yearago_x_growth4": lambda: a(-4) * mean(4) / mean(4, 4),
         "half_last_yearago": lambda: (a(-1) + a(-4)) / 2, "half_avg4_avg2y": lambda: (mean(4) + (a(-4) + a(-8)) / 2) / 2,
         "lastsales_x_margin4": lambda: s(-1) * m4(), "yearagosales_x_margin4": lambda: s(-4) * m4(),
         "avg4sales_x_lastmargin": lambda: mean(4, 0, s) * a(-1) / s(-1), "yearagosales_x_lastmargin": lambda: s(-4) * a(-1) / s(-1),
         "halfsales_x_margin4": lambda: (s(-1) + s(-4)) / 2 * m4(), "yearagosales_x_growth_x_margin4": lambda: s(-4) * s(-1) / s(-5) * m4()}
    for n in (3, 4, 6, 8):
        B[f"avg{n}"] = lambda n=n: mean(n)
        B[f"half_yearago_avg{n}"] = lambda n=n: (a(-4) + mean(n)) / 2
        B[f"half_last_avg{n}"] = lambda n=n: (a(-1) + mean(n)) / 2
        if n < 8: B[f"avg{n}_x_season"] = lambda n=n: mean(n) * seas(n)
    out = {}
    for k, f in B.items():
        try: out[k] = f()
        except (TypeError, ZeroDivisionError): out[k] = None
    return out


def build(day=None):
    day = day or F["count_day"]; fig, U = load(); rows = []; T = F["sales_tax_changes"]; past = {}
    for q in sorted(fig):
        fd = cutoff(q, day); f = {}
        for tag, a, b in (("", 0, 0), ("|open", 1, 0), ("|price", 0, 1), ("|all", 1, 1)):
            for k, v in bases(q, fig, fd, a, b).items():
                tax = 1.0
                if q in T:
                    old = [x for d, x, seen in past.get((k, tag), []) if d == T[q] and seen < fd]
                    tax = st.median(old) if old else 1.0
                    if v: past.setdefault((k, tag), []).append((T[q], fig[q][0] / v, fig[q][2]))
                if tag == "|all": v = v * tax if v is not None else None
                f["A_" + k + tag] = v
                if tag == "": f["A_" + k + "|tax"] = v * tax if v is not None else None
        A = lambda n, i=0: fig[shift(q, n)][i] if shift(q, n) in fig and fig[shift(q, n)][2] < fd else None
        u = lambda n: U.get(shift(q, n)); L = (-1, -2, -3, -4)
        def put(k, g):
            try: f[k] = g()
            except (TypeError, ZeroDivisionError): f[k] = None
        put("MAIN", lambda: u(0) * sum(A(i) for i in L) / sum(u(i) for i in L))
        put("B_last", lambda: u(0) * A(-1) / u(-1)); put("B_yearago", lambda: A(-4) * u(0) / u(-4))
        m = lambda: sum(A(i) for i in L) / sum(A(i, 1) for i in L)
        put("B_sales_margin", lambda: u(0) * A(-1, 1) / u(-1) * m())
        put("B_yearago_margin", lambda: A(-4) + (u(0) - u(-4)) * A(-1, 1) / u(-1) * m())
        if any(v is None for v in f.values()): continue
        rows.append(dict(q=q, act=fig[q][0], lead=(fig[q][2] - fd).days, f=f))
    return rows


def counted(R): return [r for r in R if r["lead"] >= F["least_lead_days"] and not 2020 <= int(r["q"][:4]) <= 2023]
err = lambda r, k: abs(r["f"][k] - r["act"])
def avg(R, k, m, base=None):
    if m == "main": return 100 * sum(err(r, k) for r in R) / sum(r["act"] for r in (base or R)) * (len(base or R) / len(R))
    return 100 * sum(err(r, k) / abs(r["act"]) for r in R) / len(R)
wins = lambda R, k, h: sum(err(r, k) < err(r, h) for r in R)
def grade(R, k, h, m):
    n, w, w8 = len(R), wins(R, k, h), wins(R[-8:], k, h); a, b = avg(R, k, m), avg(R, h, m)
    if n < 12: return "too few quarters"
    if w / n >= .7 and w8 >= 5 and a < b: return "worth building"
    if w / n >= .5 and a <= .9 * b: return "build with caution"
    return "skip"
def names(R, c): return [k for k in R[0]["f"] if k[0] == c]
def hardest(R, m, c="A"): return min(names(R, c), key=lambda k: avg(R, k, m))
def line(t, R, h, m, k="MAIN"):
    if R: print(f"  {t:42} {wins(R, k, h):2d} of {len(R):2d}  miss {avg(R, k, m):5.1f}% v {avg(R, h, m):5.1f}%")


def main():
    R = build(); C = counted(R)
    print(f"{len(R)} quarters with every forecast, {len(C)} counted, {C[0]['q']} to {C[-1]['q']}; lead {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days, middle {st.median(r['lead'] for r in C)}")
    print(len(names(C, "A")), "rivals; last 8:", C[-8]["q"], "to", C[-1]["q"])
    seen = set(F["seen_before"]["partly_seen_quarters"]); heads = set(F["seen_before"]["direction_of_net_profit_from_masked_headlines"])
    order = ["skip", "build with caution", "worth building"]; G = []
    for m in ("main", "second"):
        h, b = hardest(C, m), hardest(C, m, "B"); G.append(grade(C, "MAIN", h, m))
        print(f"\n=== {m} measure: {F['measures'][m]}\nGRADE A: {G[-1]}   hardest rival {h}")
        line("counted", C, h, m); line("last 8", C[-8:], h, m); line("before the last 8", C[:-8], h, m); line("all, 2020-2023 too", R, h, m)
        line("without partly seen", [r for r in C if r["q"] not in seen], h, m); line("without those and masked headlines", [r for r in C if r["q"] not in seen | heads], h, m)
        line("2010 to 2016 (day of count assumed)", [r for r in C if r["q"] < "2017"], h, m); line("2017 to 2019", [r for r in C if "2017" <= r["q"] < "2020"], h, m); line("2024 on", [r for r in C if r["q"] >= "2024"], h, m)
        for n in "1234": line("calendar quarter " + n, [r for r in C if r["q"][5] == n], h, m)
        print(f"GRADE B: {grade(C, 'MAIN', b, m)}   hardest own form {b}"); line("counted", C, b, m)
        for k in names(C, "B"): line(k + " against hardest rival", C, h, m, k)
        print("ten hardest rivals: name, their miss, our wins, last 8, grade if it were the judge")
        for k in sorted(names(C, "A"), key=lambda k: avg(C, k, m))[:10]: print(f"  {k:40} {avg(C, k, m):5.1f}%  {wins(C, 'MAIN', k)}/{len(C)}  {wins(C[-8:], 'MAIN', k)}/8  {grade(C, 'MAIN', k, m)}")
        g = {}
        for k in names(C, "A"): g[grade(C, "MAIN", k, m)] = g.get(grade(C, "MAIN", k, m), 0) + 1
        print("grade against each rival:", g); g = {}
        for i, r in enumerate(C):
            X = C[:i] + C[i + 1:]; g.setdefault(grade(X, "MAIN", hardest(X, m), m), []).append(r["q"])
        print("one quarter left out:", {k: (len(v), v if len(v) < 9 else "") for k, v in g.items()})
        w, w8 = wins(C, "MAIN", h), wins(C[-8:], "MAIN", h); print(f"one win flipped: {w - 1}/{len(C)} = {(w - 1) / len(C):.1%}, last 8 {w8 - 1}/8")
    print("\nVERDICT (lower of the two):", min(G, key=order.index) if all(g in order for g in G) else "too few quarters")
    print("bias of our forecast, share of average quarter:", round(100 * sum(r["f"]["MAIN"] - r["act"] for r in C) / sum(r["act"] for r in C), 1), "%")
    h = hardest(C, "main"); print("\nquarter lead  our miss %  hardest rival's miss % (of the quarter itself, signed)")
    for r in R: print(f"{r['q']} {r['lead']:4d} {100 * (r['f']['MAIN'] / r['act'] - 1):+8.1f} {100 * (r['f'][h] / r['act'] - 1):+8.1f}  {'' if r in C else 'not counted'}")


if __name__ == "__main__": main()
