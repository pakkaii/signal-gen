"""Scorer for c_austevoll_pelagia. Rules: frozen_choices.json. Reads data/landings.csv, reported.csv, estimates.csv, quotas.csv.
Run: python -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, pathlib, statistics as st
import numpy as np
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
LAN = {qi(r["quarter"]): {k: float(v) for k, v in r.items() if k != "quarter"} for r in rows("landings.csv")}
REP = {qi(r["quarter"]): (float(r["value"]), D(r["released"])) for r in rows("reported.csv")}           # quarter,value,released,seen,source
UNSEEN = {qi(r["quarter"]) for r in rows("reported.csv") if r["seen"] == "no"}
EST = [(int(r["year"]), float(r["value"]), D(r["printed"])) for r in rows("estimates.csv")]             # year,value,printed,source
QUO = {int(r["year"]): {k: float(v) for k, v in r.items() if k != "year"} for r in rows("quotas.csv")}  # year,mac_adv,mac_sum,nvg_adv,nvg_sum
qend = lambda q: dt.date(q // 4 + (q % 4 == 3), (q % 4 + 1) * 3 % 12 + 1, 1) - dt.timedelta(1)

def forecasts(q, own="own"):
    on = qend(q) + dt.timedelta(10)
    R = lambda k: REP[k][0] if k in REP and (REP[k][1] <= on or k // 4 == 2014) else None
    G = lambda k, c: LAN[k][c]
    if q not in LAN or any(R(q - i) is None for i in range(1, 5)): return None
    tot = lambda f, a, b: (lambda v: None if None in v else sum(v))([f(q - i) for i in range(a, b)])
    ratio = lambda c, m=4: (lambda r, l: r / l if r is not None and l else None)(tot(R, 1, m + 1), sum(G(q - i, c) for i in range(1, m + 1)) if q - m in LAN else 0)
    avg = lambda m: (lambda v: v / m if v is not None else None)(tot(R, 1, m + 1))
    mix = lambda a, b: (a + b) / 2 if None not in (a, b) else None
    ya, la = R(q - 4), R(q - 1)
    L = G(q, own)
    s = {"last quarter": la, "year ago": ya, "half year ago, half last quarter": mix(ya, la)}
    s["year ago x latest growth"] = ya * la / R(q - 5) if R(q - 5) else None
    p4, a4 = tot(R, 5, 9), avg(4)
    s["year ago x growth of last four"] = ya * 4 * a4 / p4 if p4 else ya
    for m in (3, 4, 6, 8):
        s[f"average of last {m}"] = avg(m) if avg(m) else a4
        s[f"half year ago, half average of last {m}"] = mix(ya, avg(m) or a4)
    for m in (2, 3):
        v = [R(q - 4 * j) for j in range(1, m + 1)]; v = [x for x in v if x is not None]
        s[f"same quarter, average of {m} years"] = st.mean(v)
    y, k = divmod(q, 4)
    def share(j, rest):                                   # part of the season in year y-j: of the whole year, or of what was left from this quarter on
        v = [R((y - j) * 4 + i) for i in range(4)]
        return None if None in v else v[k] / sum(v[k:] if rest else v)
    sh = lambda m, rest: (lambda v: st.mean(v) if v else None)([x for x in (share(j, rest) for j in range(1, m + 1)) if x is not None])
    s["average of last four x usual season"] = 4 * a4 * sh(3, False)
    e = sorted((d, v) for yy, v, d in EST if yy == y and d <= on)
    E = {}
    if e:
        left = max(e[-1][1] - sum(R(y * 4 + i) for i in range(k)), 0)
        for m in (1, 2, 3): E[f"estimate less reported, split by seasons of {m} year(s)"] = left * sh(m, True)
        E["estimate less reported, split evenly"] = left / (4 - k)
        E["estimate x last year's share of the season"] = e[-1][1] * share(1, False)
        E["estimate x three-year share of the season"] = e[-1][1] * sh(3, False)
    en = [f"estimate less reported, split by seasons of {m} year(s)" for m in (1, 2, 3)] + ["estimate less reported, split evenly", "estimate x last year's share of the season", "estimate x three-year share of the season"]
    for nm in en:
        b = E.get(nm); s[nm + ", else year ago"] = ya if b is None else b
        for t, z in [("year ago", ya)] + [(f"average of last {m}", avg(m) or a4) for m in (3, 4, 6, 8)]:
            s[f"half {nm}, half {t}"] = z if b is None else mix(b, z)
    e1 = s[en[0] + ", else year ago"]
    N = {}
    for c, t in (("nat", "all food landings in Norway"), ("natmain", "mackerel, herring and capelin in Norway"), ("natall", "food landings in Norway and abroad")):
        N[f"national: {t} x share of last four"] = G(q, c) * ratio(c)
        N[f"national: {t} x share a year ago"] = G(q, c) * ya / G(q - 4, c)
    N["national: year ago + share x change"] = max(ya + ratio("nat") * (G(q, "nat") - G(q - 4, "nat")), 0)
    ks = [i for i in REP if i < q and R(i) is not None]
    if len(ks) >= 8:
        X = np.array([[G(i, "natmac"), G(i, "nat") - G(i, "natmac")] for i in ks]); b = np.linalg.lstsq(X, np.array([R(i) for i in ks]), rcond=None)[0]
        N["national: mackerel and the rest, fitted weights"] = max(float(b[0] * G(q, "natmac") + b[1] * (G(q, "nat") - G(q, "natmac"))), 0)
    else: N["national: mackerel and the rest, fitted weights"] = G(q, "nat") * ratio("nat")
    for nm, v in list(N.items()):
        s[nm] = v; s[f"half {nm}, half estimate by last year's seasons"] = mix(v, e1); s[f"half {nm}, half year ago"] = mix(v, ya)
    for c in ("adv", "sum"):
        g = lambda f: QUO[y][f + c] / QUO[y - 1][f + c]
        m, h, n = G(q - 4, "natmac"), G(q - 4, "natnvg"), G(q - 4, "nat")
        v = ya * (m * g("mac_") + h * g("nvg_") + n - m - h) / n
        t = "year ago x quota growth " + ("(ICES advice)" if c == "adv" else "(declared quotas)")
        s[t] = v; s["half " + t + ", half estimate by last year's seasons"] = mix(v, e1)
    B = {"landed tonnes as they are": L, "landed x last quarter's ratio": L * la / G(q - 1, own), "landed x same quarter's ratio a year ago": L * ya / G(q - 4, own),
         "year ago + change in landed tonnes": max(ya + L - G(q - 4, own), 0), "landed x eight-quarter ratio": L * (ratio(own, 8) or ratio(own))}
    return dict(q=q, a=REP[q][0], lead=(REP[q][1] - on).days, ours=L * ratio(own), simple=s, short=B)

cases = lambda own="own": [r for r in (forecasts(q, own) for q in sorted(REP)) if r]
out23 = lambda q: not 2020 <= q // 4 <= 2023
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"

def table(cs, title, key="simple", show=False, quiet=False):
    say = (lambda *a: None) if quiet else print
    if not cs: say("\n###", title, "- no quarters"); return None
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}
    say(f"\n### {title}: {len(cs)} quarters, lead {min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)} days, middle {st.median(r['lead'] for r in cs)}")
    verd = []
    for me in ("average quarter", "quarter itself"):
        res = []
        for nm in cs[-1][key]:
            use = [r for r in cs if r[key].get(nm) is not None]
            if len(use) < .9 * len(cs): continue
            den = [avg if me == "average quarter" else r["a"] for r in use]
            o = [abs(r["ours"] - r["a"]) / d for r, d in zip(use, den)]; x = [abs(r[key][nm] - r["a"]) / d for r, d in zip(use, den)]
            w = [i < j for i, j in zip(o, x)]
            res.append((st.mean(x), nm, len(use), sum(w), sum(i for i, r in zip(w, use) if r["q"] in last8), st.mean(o), st.median(o), st.median(x), [qs(r["q"]) for i, r in zip(w, use) if not i]))
        res.sort(key=lambda r: r[:2]); h = res[0]
        g = grade(h[3], h[2], h[4], h[5], h[0]); g1 = grade(h[3] - 1, h[2], h[4] - 1, h[5], h[0])
        held = g == "worth building" and g1 != g; verd.append("caution" if held else g)
        say(f"  % of the {me}: hardest = {h[1]}; ours {h[5]:.1%}, it {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]}; middle miss {h[6]:.1%} / {h[7]:.1%} -> {g}" + (" (held at caution: one more loss undoes it)" if held else ""))
        if show:
            say("     lost:", ", ".join(h[8]))
            for r in res: say(f"      {r[1][:108]:108s} won {r[3]:2d}/{r[2]} last8 {r[4]} miss {r[0]:7.1%}")
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v); return v

if __name__ == "__main__":
    A = cases(); C = [r for r in A if out23(r["q"])]
    print(f"forecast possible in {len(A)} quarters, counted {len(C)}")
    print("\n======== GRADE A: rivals without named plants"); V = table(C, "all counted", show=True)
    if V == "worth building": print("  capped at caution: the last 8 were all seen beforehand")
    print("\n======== GRADE B: shorter forms with named plants"); table(C, "all counted", "short", show=True)
    print("\n======== SIDE VIEWS (never change the verdict)")
    for k in range(4): table([r for r in C if r["q"] % 4 == k], f"quarter {k + 1} only")
    table([r for r in C if r["q"] % 4 != 3], "without fourth quarters")
    table([r for r in C if r["q"] < 8080], "2015 to 2019"); table([r for r in C if r["q"] >= 8096], "2024 on")
    table([r for r in C if r["q"] >= 8064], "without 2015"); table([r for r in A if r["q"] in UNSEEN], "only quarters not seen beforehand, any year")
    table(A, "all, 2020 to 2023 too")
    for c, t in (("own3", 3), ("own10", 10)): table([r for r in cases(c) if out23(r["q"])], f"last {t} days of every quarter left out")
    ch = [f"{qs(r['q'])} -> {g}" for r in C for g in [table([x for x in C if x is not r], "", quiet=True)] if g != V]
    print("\nleaving out one quarter changes the grade:", ch or "never")
    u = [LAN[r["q"]] for r in C]; print("weight on slips last changed after the forecast day, % of ours, middle and most:", *(f"{x:.1%}" for x in (st.median(a["ownlate"] / a["own"] for a in u), max(a["ownlate"] / a["own"] for a in u))))
