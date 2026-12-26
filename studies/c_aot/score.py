"""score.py: rules in frozen_choices.json. Reads psc.csv, pax.csv, emb.csv, guidance.csv; prints the scores."""
import csv, datetime as dt, math, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
def rows(n): return list(csv.DictReader(open(H / n, encoding="utf-8"))) if (H / n).exists() else []
INTL = [(D("2007-02-01"), 700), (D("2024-04-01"), 730), (D("2026-06-20"), 1120)]
DOM = [(D("2007-02-01"), 100), (D("2024-04-01"), 130)]
def pe(p, k):                       # quarter end k quarters earlier
    y, m = p.year, p.month - 3 * k
    while m < 1: y -= 1; m += 12
    n = dt.date(y + (m == 12), m % 12 + 1, 1); return n - dt.timedelta(1)
def days(p):
    a = pe(p, 1) + dt.timedelta(1); return [a + dt.timedelta(i) for i in range((p - a).days + 1)]
def rate(tab, d, phase=False):
    r = [x for x in tab if x[0] <= d]; new = r[-1][1]
    if phase and len(r) > 1:
        w = math.exp(-(d - r[-1][0]).days / 30); return w * r[-2][1] + (1 - w) * new
    return new
def avg(tab, p, phase=False): x = [rate(tab, d, phase) for d in days(p)]; return sum(x) / len(x)

psc = {D(r["period_end"]): r for r in rows("psc.csv")}
pax = {D(r["period_end"]): r for r in rows("pax.csv")}
emb = {(D(r["period_end"]), r["workbook"]): r for r in rows("emb.csv")}
gd = rows("guidance.csv")
R = {p: float(r["psc_m"]) for p, r in psc.items()}
I = {p: float(r["intl"]) for p, r in pax.items()}; O = {p: float(r["dom"]) for p, r in pax.items()}
T = {p: I[p] + O[p] for p in I}
def C(p, i=None, o=None, phase=False):
    return (I[p] if i is None else i) / 2 * avg(INTL, p, phase) + (O[p] if o is None else o) / 2 * avg(DOM, p, phase)
def mixcharge(p, base): return (I[base] * avg(INTL, p) + O[base] * avg(DOM, p)) / (I[base] * avg(INTL, base) + O[base] * avg(DOM, base))
def fy(p): return p.year + (p.month > 9)
def fyq(y): return [dt.date(y - 1, 12, 31), dt.date(y, 3, 31), dt.date(y, 6, 30), dt.date(y, 9, 30)]

def forecasts(p):
    a, b, e, z = pe(p, 1), pe(p, 4), pe(p, 5), pe(p, 8); f = {}
    def put(k, fn):
        try: f[k] = fn()
        except (KeyError, ValueError): f[k] = None
    put("M", lambda: R[a] * C(p) / C(a))
    put("S1", lambda: R[a] * C(p, phase=True) / C(a, phase=True))
    put("S2", lambda: R[b] * C(p) / C(b))
    def s3():
        w = str(fy(p)); q, l = emb[(p, w)], emb[(a, w)]
        return R[a] * C(p, 2 * float(q["intl_emb"]), 2 * float(q["dom_emb"])) / C(a, 2 * float(l["intl_emb"]), 2 * float(l["dom_emb"]))
    put("S3", s3)
    put("L1", lambda: R[a] * I[p] / I[a])
    put("L2", lambda: R[a] * (I[p] * avg(INTL, a) + O[p] * avg(DOM, a)) / (I[a] * avg(INTL, a) + O[a] * avg(DOM, a)))
    put("R1", lambda: R[a]); put("R2", lambda: R[b]); put("R3", lambda: R[b] * R[a] / R[e]); put("R4", lambda: (R[a] + R[b]) / 2)
    put("R5", lambda: R[b] * T[p] / T[b]); put("R6", lambda: R[b] * T[p] / T[b] * mixcharge(p, b))
    put("R6b", lambda: R[b] * T[p] / T[b] * avg(INTL, p) / avg(INTL, b))
    put("R7", lambda: R[a] * T[p] / T[a]); put("R7b", lambda: R[a] * T[p] / T[a] * mixcharge(p, a))
    put("R8", lambda: R[a] * R[b] / R[e]); put("R9", lambda: (R[b] + R[z]) / 2); put("R10", lambda: (f["R5"] + f["R7"]) / 2 if f["R5"] and f["R7"] else R[None])
    # company forecasts: newest in print on the forecast date for this fiscal year
    fd = D(pax[p]["forecast_date"]); y = fy(p)
    g = {}
    for r in sorted((r for r in gd if int(r["fiscal_year"]) == y and D(r["published"]) <= fd), key=lambda r: r["published"]): g[r["kind"]] = r
    Y, P = fyq(y), fyq(y - 1); done = [q for q in Y if q < p]; left = [q for q in Y if q >= p]
    def tot(X, q4): return sum(X[q] for q in q4)
    num = lambda k: float(g[k]["value"])
    ti = lambda: num("pax_total") if "pax_total" in g else num("pax_intl") + num("pax_dom")
    put("G1", lambda: R[b] * ti() / tot(T, P)); put("G2", lambda: f["G1"] * mixcharge(p, b) if f["G1"] else R[None])
    def rest(X, k):
        l = tot(X, [pe(q, 4) for q in left]); return (num(k) - tot(X, done)) * X[b] / l
    put("G3", lambda: R[a] * C(p, rest(I, "pax_intl"), rest(O, "pax_dom")) / C(a))
    def g4(k): return R[b] * (1 + num(k))
    for k in ("psc_growth", "aero_growth", "sales_growth"): put("G4_" + k, lambda k=k: g4(k))
    put("G4_left", lambda: (num("psc_total") - tot(R, done)) * R[b] / tot(R, [pe(q, 4) for q in left]))
    def g5():
        t0 = D(g["extra_income"]["from_day"]); n = sum(d >= t0 and dt.date(d.year - 1, d.month, min(d.day, 28)) < t0 for d in days(p))
        return R[b] * T[p] / T[b] + num("extra_income") * n / 365
    put("G5", g5)
    return f

RIV = ["R1", "R2", "R3", "R4", "R5", "R6", "R6b", "R7", "R7b", "R8", "R9", "R10"]
GUI = ["G1", "G2", "G3", "G4_psc_growth", "G4_aero_growth", "G4_sales_growth", "G4_left", "G5"]
NAMES = ["M", "S1", "S2", "S3", "L1", "L2"] + RIV + GUI
def main():
    ps = [p for p in sorted(R) if p >= D("2013-12-31") and not 2020 <= p.year <= 2023]
    res, bad = [], []
    for p in ps:
        if p not in pax or not pax[p]["forecast_date"]: bad.append((p, "no traffic")); continue
        fd, rel, prev = D(pax[p]["forecast_date"]), D(psc[p]["results_date"]), D(psc[pe(p, 1)]["results_date"])
        f = forecasts(p); lead = (rel - fd).days
        if f["M"] is None or lead < 5 or prev >= fd: bad.append((p, f"lead {lead}, previous results {prev}, M {f['M']}")); continue
        res.append((p, lead, {k: (abs(v / R[p] - 1) * 100 if v else None) for k, v in f.items()}, f))
    print("counted", len(res), "| dropped", bad)
    with open(H / "data" / "scores.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["period_end", "lead_days", "actual"] + ["f_" + k for k in NAMES] + ["miss_" + k for k in NAMES])
        for p, l, m, f in res: w.writerow([p, l, R[p]] + [f[k] for k in NAMES] + [m[k] for k in NAMES])
    leads = sorted(x[1] for x in res); print("lead days: min", leads[0], "middle", leads[len(leads) // 2], "max", leads[-1])
    def mean(k, S): v = [x[2][k] for x in S if x[2][k] is not None]; return (sum(v) / len(v), len(v)) if v else (None, 0)
    def wins(a, b, S): v = [(x[2][a], x[2][b]) for x in S if x[2][a] is not None and x[2][b] is not None]; return sum(i < j for i, j in v), len(v)
    full = [k for k in RIV if mean(k, res)[1] == len(res)] + [k for k in GUI if mean(k, res)[1] >= 12]
    hard = min(full, key=lambda k: mean(k, res)[0]); print("rivals missing somewhere:", [k for k in RIV if k not in full]); print("HARDEST", hard)
    old, new = [x for x in res if x[0].year < 2020], [x for x in res if x[0].year > 2023]; last = res[-8:]
    step = {D("2024-06-30"), D("2026-06-30"), D("2026-09-30")}
    views = {"all counted": res, "to 2019": old, "from 2024": new, "last 8": last, "no charge-step quarters": [x for x in res if x[0] not in step], "without assumed timing": [x for x in res if x[0] < D("2025-12-31")]}
    print(f"{'':6}" + "".join(f"{v[:24]:>26}" for v in views))
    for k in NAMES:
        s = ""
        for S in views.values():
            a, n = mean(k, S); w, t = wins("M", k, S)
            s += f"{'-' if a is None else f'{a:6.2f}% n{n}  M {w}/{t}':>26}"
        print(f"{k:6}"[:16] + s)
    for v, S in views.items(): w = wins("M", hard, S); print(f"{v}: M closer than {hard} in {w[0]} of {w[1]}; M {mean('M', S)[0]:.2f}% v {mean(hard, S)[0]:.2f}%")
    h8 = min(full, key=lambda k: mean(k, last)[0]); print("hardest on the last 8:", h8, wins("M", h8, last))
    w, n = 0, len(res); mm, mh = mean("M", res)[0], mean(hard, res)[0]; w = wins("M", hard, res)[0]; w8 = wins("M", hard, last)[0]
    print("VERDICT", "too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and mm < mh else "caution" if mm <= .9 * mh and w >= n / 2 else "skip")
    for g in GUI:
        S = [x for x in res if x[2][g] is not None]
        if S:
            w2 = sum(x[2]["M"] < (x[2][g] if x[2][g] is not None else x[2][hard]) for x in res); m2 = sum(x[2][g] if x[2][g] is not None else x[2][hard] for x in res) / n
            print(f"company forecast {g}: {len(S)} quarters, M closer in {wins('M', g, S)[0]}, M {mean('M', S)[0]:.2f}% v {mean(g, S)[0]:.2f}%; put in place of {hard}: {w2} of {n}, {m2:.2f}%")
if __name__ == "__main__": main()
