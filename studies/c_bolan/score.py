"""Scorer, written and committed before any Bolan sales figure was tabled. Reads frozen_choices.json,
data/revenue.csv (quarter, net_sales_000, authorised) and data/units.csv (month, made, sold)."""
import csv, datetime as dt, json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
F = json.loads((H / "frozen_choices.json").read_text("utf8"))
D = dt.date.fromisoformat


def shift(q, n):
    k = int(q[:4]) * 4 + int(q[5]) - 1 + n
    return f"{k // 4}Q{k % 4 + 1}"


def months(q): return [f"{q[:4]}-{m:02d}" for m in range(int(q[5]) * 3 - 2, int(q[5]) * 3 + 1)]
def start(q): return dt.date(int(q[:4]), int(q[5]) * 3 - 2, 1)
def end(q): return start(shift(q, 1)) - dt.timedelta(1)
def cutoff(q, day): return start(shift(q, 1)).replace(day=day)


def share_open(q, who):
    """share of the quarter's calendar days with no public stop, for the named companies"""
    if not who: return 1.0
    n = (end(q) - start(q)).days + 1; shut = set()
    for s in F["public_stops"]:
        if s["who"] in who:
            a, b = D(s["first_day"]), D(s["last_day"])
            shut |= {i for i in range(n) if a <= start(q) + dt.timedelta(i) <= b}
    return 1 - len(shut) / n


def load():
    rev = {r["quarter"]: (float(r["net_sales_000"]), D(r["authorised"])) for r in csv.DictReader(open(H / "data/revenue.csv"))}
    u = {r["month"]: (int(r["made"]), int(r["sold"])) for r in csv.DictReader(open(H / "data/units.csv"))}
    U = lambda q, k: sum(u[m][k] for m in months(q)) if all(m in u for m in months(q)) else None
    return rev, U


def forecasts(q, rev, U, day):
    fd = cutoff(q, day)
    A = lambda n: rev[shift(q, n)][0] if shift(q, n) in rev and rev[shift(q, n)][1] < fd else None
    out = {}

    def put(name, f):
        try: out[name] = f()
        except (TypeError, ZeroDivisionError, st.StatisticsError): out[name] = None
    m = lambda n: U(shift(q, n), 0)
    s = lambda n: U(shift(q, n), 1)
    put("MAIN", lambda: sum(A(-i) for i in (1, 2, 3, 4)) / sum(m(-i) for i in (1, 2, 3, 4)) * m(0))
    put("B_yearago_x_made", lambda: A(-4) * m(0) / m(-4))
    put("B_last_x_made", lambda: A(-1) * m(0) / m(-1))
    put("B_main_sold", lambda: sum(A(-i) for i in (1, 2, 3, 4)) / sum(s(-i) for i in (1, 2, 3, 4)) * s(0))
    for tag, who in (("", ()), ("|open_either", ("Bolan", "Millat")), ("|open_bolan", ("Bolan",))):
        o = lambda n: share_open(shift(q, n), who)
        a = lambda n: A(n) / o(n)                      # sales at a full quarter's worth of open days
        mean = lambda n, k=0: sum(a(-i - k) for i in range(1, n + 1)) / n
        four = lambda k=0: mean(4, k)
        def seas_last():                                # this quarter over the one before, median of the last three years
            return st.median([a(-4 * y) / a(-4 * y - 1) for y in (1, 2, 3)])
        def seas_mean(n):                               # this quarter over the average of the n before it, middle of the last two years
            return st.median([a(-4 * y) / mean(n, 4 * y) for y in (1, 2)])
        R = {
            "last": lambda: a(-1),
            "yearago": lambda: a(-4),
            "yearago_x_lastgrowth": lambda: a(-4) * a(-1) / a(-5),
            "last_x_season": lambda: a(-1) * seas_last(),
            "avg2y": lambda: (a(-4) + a(-8)) / 2,
            "avg4": lambda: four(),
            "avg4_x_season": lambda: four() * seas_mean(4),
            "avg3": lambda: mean(3),
            "avg3_x_season": lambda: mean(3) * seas_mean(3),
            "avg6": lambda: mean(6),
            "avg6_x_season": lambda: mean(6) * seas_mean(6),
            "avg2y_x_lastgrowth": lambda: (a(-4) + a(-8)) / 2 * a(-1) / a(-5),
            "yearago_x_growth4": lambda: a(-4) * four() / four(4),
            "half_last_yearago": lambda: (a(-1) + a(-4)) / 2,
            "half_avg4_yearago": lambda: (four() + a(-4)) / 2,
            "half_avg4_last": lambda: (four() + a(-1)) / 2,
            "half_avg4_avg2y": lambda: (four() + (a(-4) + a(-8)) / 2) / 2,
        }
        for k, f in R.items(): put("A_" + k + tag, lambda f=f: f() * o(0))
    return out


def build(day):
    rev, U = load(); rows = []
    for q in sorted(rev):
        f = forecasts(q, rev, U, day)
        if any(v is None for v in f.values()): continue
        rows.append(dict(q=q, act=rev[q][0], lead=(rev[q][1] - cutoff(q, day)).days, f=f))
    return rows


miss = lambda r, k: abs(r["f"][k] / r["act"] - 1) * 100
avg = lambda R, k: sum(miss(r, k) for r in R) / len(R)
wins = lambda R, k, h: sum(miss(r, k) < miss(r, h) for r in R)


def grade(R, k, h):
    n, w, w8 = len(R), wins(R, k, h), wins(R[-8:], k, h); a, b = avg(R, k), avg(R, h)
    if n < 12: return "too few quarters"
    if w / n >= .7 and w8 >= 5 and a < b: return "worth building"
    if w / n >= .5 and a <= .9 * b: return "build with caution"
    return "skip"


def line(t, R, h, k="MAIN"):
    if R: print(f"{t:46} {wins(R, k, h):2d} of {len(R):2d}  miss {avg(R, k):5.1f}% v {avg(R, h):5.1f}%  median {st.median(miss(r, k) for r in R):5.1f} v {st.median(miss(r, h) for r in R):5.1f}  [{h}]")


def main(day):
    allr = build(day); C = [r for r in allr if r["lead"] >= F["least_lead_days"] and not 2020 <= int(r["q"][:4]) <= 2023]
    print(f"\n===== count assumed posted on the {day}th; {len(allr)} quarters with every forecast, {len(C)} counted; lead {min(r['lead'] for r in C)} to {max(r['lead'] for r in C)} days")
    A = sorted((k for k in C[0]["f"] if k[0] == "A"), key=lambda k: avg(C, k)); B = sorted((k for k in C[0]["f"] if k[0] == "B"), key=lambda k: avg(C, k))
    h, b = A[0], B[0]
    print("GRADE A:", grade(C, "MAIN", h), "| capped at build with caution by the frozen file"); line("counted", C, h)
    line("last 8", C[-8:], h); line("before the last 8", C[:-8], h); line("all, 2020-2023 included", allr, h)
    print("GRADE B:", grade(C, "MAIN", b)); line("counted", C, b); line("last 8", C[-8:], b)
    line("best shorter form v hardest rival, counted", C, h, b); line("same, last 8", C[-8:], h, b)
    seen = set(F["lined_up_on_22_December"])
    line("without the 12 lined-up quarters", [r for r in C if r["q"] not in seen], h); line("only the lined-up quarters", [r for r in C if r["q"] in seen], h)
    line("without lined-up and last 8", [r for r in C[:-8] if r["q"] not in seen], h)
    line("without 2011Q2 and 2012Q2 (Millat reported first)", [r for r in C if r["q"] not in ("2011Q2", "2012Q2")], h)
    for n in "1234": line("quarter " + n, [r for r in C if r["q"][5] == n], h)
    line("to 2013", [r for r in C if r["q"] < "2014"], h); line("2014 to 2019", [r for r in C if "2014" <= r["q"] < "2020"], h); line("2024 on", [r for r in C if r["q"] >= "2024"], h)
    print("every rival, counted (wins of MAIN, rival's miss) and last 8")
    for k in A + B: print(f"  {k:36} {wins(C, 'MAIN', k):2d}/{len(C)} {avg(C, k):6.1f}   {wins(C[-8:], 'MAIN', k)}/8 {avg(C[-8:], k):6.1f}")
    g = {}
    for i, r in enumerate(C):
        R = C[:i] + C[i + 1:]; hh = min(A, key=lambda k: avg(R, k)); g.setdefault((grade(R, "MAIN", hh), hh), []).append(r["q"])
    print("one quarter left out at a time, hardest picked again:"); [print("  ", k, len(v), v if len(v) < 8 else "") for k, v in g.items()]
    n, w, w8 = len(C), wins(C, "MAIN", h), wins(C[-8:], "MAIN", h)
    print(f"one win flipped: {w - 1}/{n} = {(w - 1) / n:.1%}; last 8 {w8 - 1}/8")
    if day == F["count_posted_day"]:
        print("\nquarter  lead  MAIN miss  hardest miss  signed MAIN")
        for r in allr: print(f"{r['q']}  {r['lead']:3d}  {miss(r, 'MAIN'):6.1f}  {miss(r, h):6.1f}  {(r['f']['MAIN'] / r['act'] - 1) * 100:+6.1f} {'' if r in C else 'not counted'}")


if __name__ == "__main__":
    for d in (F["count_posted_day"], F["check_day"]): main(d)
