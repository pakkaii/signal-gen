"""Scores the frozen rule. Inputs: lines.csv (quarterly lines), matches.csv, prize.csv, guidance.csv."""
import csv, datetime as dt, statistics as st, sys
def rd(f): return list(csv.DictReader(open(f, encoding="utf-8")))
fl = lambda x: float(x) if x not in ("", None) else None
LINES = {r["q"]: {k: fl(r[k]) for k in ("total", "t_league", "t_euro", "tv_lfp", "tv_uefa")} | {"restated": fl(r.get("restated_total", ""))} for r in rd("lines.csv")}
BL = {r["q"]: float(r["half_of_the_half_year"]) for r in rd("blocks.csv")}   # amendment: half-years printed whole
SU = {int(r["season"]): float(r["tv_uefa"]) for r in rd("season_uefa.csv")}
ONE = {r["q"]: (float(r["one_off"]), r["one_off_line"]) for r in rd("lines.csv")}
if "--clean" in sys.argv:                                  # second view: one-off money taken out of both sides
    for q_, (a_, l_) in ONE.items():
        LINES[q_]["total"] -= a_
        if l_: LINES[q_][l_] -= a_
M = [r | {"d": dt.date.fromisoformat(r["date"])} for r in rd("matches.csv") if r["date"] and r["result"]]   # cancelled matches carry no date
P = {(r["season"], r["comp"], r["item"]): float(r["eur_m"]) for r in rd("prize.csv")}
G = {r["q"]: float(r["year_goal"]) for r in rd("guidance.csv")}
def qof(d): return f"{d.year}Q{(d.month - 1) // 3 + 1}"
def sh(q, n): i = int(q[:4]) * 4 + int(q[5]) - 1 + n; return f"{i // 4}Q{i % 4 + 1}"
def season(q): y = int(q[:4]); return y if q[5] in "34" else y - 1
def q0(q): return dt.date(int(q[:4]), 3 * int(q[5]) - 2, 1)
EU = ("CL", "EL", "ECL"); GROUP = "GROUP"; KO = ["KPO", "R32", "R16", "QF", "SF", "F"]
def eu(s): return sorted([m for m in M if m["comp"] in EU and season(qof(m["d"])) == s], key=lambda m: m["d"])
def nl(q, home=True): return sum(1 for m in M if m["comp"] == "L1" and qof(m["d"]) == q and (not home or m["venue"] == "H"))
def ne(q): return sum(1 for m in M if m["comp"] in EU and m["venue"] == "H" and qof(m["d"]) == q)
def events(s):
    """(quarter, amount, kind) from the prize list applied to the club's season"""
    ms, out, S = eu(s), [], f"{s}"
    g = [m for m in ms if m["round"] == GROUP]
    if g:
        c = g[0]["comp"]; out.append((qof(g[0]["d"]), P[S, c, "group"], "fee"))
        for m in g:
            if m["result"] in "WD": out.append((qof(m["d"]), P[S, c, "win" if m["result"] == "W" else "draw"], "res"))
    for i, r in enumerate(KO):
        k = [m for m in ms if m["round"] == r]
        if k:
            before = [m for m in ms if m["d"] < k[0]["d"]]
            out.append((qof(before[-1]["d"]), P[S, k[0]["comp"], r], "round"))
    po = [m for m in ms if m["round"] == "PO" and m["comp"] == "CL"]
    if po and not (g and g[0]["comp"] == "CL"): out.append((qof(po[-1]["d"]), P[S, "CL", "PO"], "po"))
    return out
def L(q): return sum(a for x, a, k in events(season(q)) if x == q)
def comp(s):
    ms = eu(s); g = [m for m in ms if m["round"] == GROUP]
    return g[0]["comp"] if g else (ms[-1]["comp"] if ms else None)
def sq(s): return [f"{s}Q3", f"{s}Q4", f"{s+1}Q1", f"{s+1}Q2"]
def kfac(q):
    s = season(q); want = comp(s) or comp(s - 1); best = None
    for t in range(s - 1, s - 9, -1):
        if t not in SU: continue
        l = sum(L(x) for x in sq(t))
        if l <= 0: continue
        k = SU[t] / l
        if comp(t) == want: return k
        best = best or k
    return best or 0
def perm(q):
    got = []; x = q
    for _ in range(20):
        x = sh(x, -1)
        if x in LINES and LINES[x]["t_euro"] is not None and ne(x) > 0: got.append(x)
        if len(got) == (1 if q in STAD else 4): break
    return sum(LINES[x]["t_euro"] for x in got) / sum(ne(x) for x in got) if got else 0
STAD = ("2016Q2", "2016Q3", "2016Q4")
def y(q):
    if q not in LINES: return BL.get(q)                     # None where nothing was found
    r = LINES[q]; return r["restated"] if r.get("restated") is not None else r["total"]
def parts(q, nhe=None, lnow=None):
    """changes of the four lines; nhe, lnow replace the European home count and L for the free-step rivals"""
    p, b, l1 = sh(q, -4), LINES[sh(q, -4)], LINES.get(sh(q, -1))
    nhe = ne(q) if nhe is None else nhe; lnow = L(q) if lnow is None else lnow
    if q in STAD: d1 = l1["t_league"] / nl(sh(q, -1)) * nl(q) - b["t_league"]; d2 = perm(q) * nhe - b["t_euro"]
    else: d1 = b["t_league"] * (nl(q) / nl(p) - 1); d2 = max(-b["t_euro"], perm(q) * (nhe - ne(p)))
    d3 = b["tv_lfp"] * (nl(q, False) / nl(p, False) - 1)
    d4 = max(-b["tv_uefa"], kfac(q) * (lnow - L(p)))
    return d1, d2, d3, d4
def free(q):
    """European home matches and prize money certain at the start of the quarter"""
    s = season(q); ms = eu(s); g = [m for m in ms if m["round"] == GROUP]; start = q0(q)
    if not ms: return 0, 0.0
    if q[5] in "34":
        if g: n = sum(1 for m in ms if qof(m["d"]) == q and m["venue"] == "H")
        else: n = ne(sh(q, -4))
        c = g[0]["comp"] if g else ms[0]["comp"]; S = f"{s}"
        gq = [m for m in g if qof(m["d"]) == q]
        fee = P.get((S, c, "group"), 0) if q[5] == "3" else 0
        if q[5] == "4" and not g: return 0, 0.0
        cnt = len(gq) if g else 1
        return n, fee + .5 * P.get((S, c, "win"), 0) * cnt
    n = 0; lf = 0.0
    for r in KO:
        k = [m for m in ms if m["round"] == r]
        if k and max(m["d"] for m in ms if m["d"] < k[0]["d"]) < start: n += sum(1 for m in k if m["venue"] == "H" and qof(m["d"]) == q)
    gq = [m for m in g if qof(m["d"]) == q]
    if gq: n += sum(1 for m in gq if m["venue"] == "H"); lf += .5 * P[f"{s}", gq[0]["comp"], "win"] * len(gq)
    return n, lf
def forecasts(q):
    v = lambda n: y(sh(q, n)); ya = v(-4)
    def A(k):                                               # average of those on file among the last k
        g = [v(-i) for i in range(1, k + 1) if v(-i) is not None]; return sum(g) / len(g) if g else ya
    o = {}; d = parts(q)
    o["MAIN"] = ya + sum(d)
    o["B1"] = ya + d[0] + d[1] + d[2]; o["B2"] = ya + d[3]; o["B4"] = ya + d[0] + d[2] + d[3]; o["B5"] = ya + d[0] + d[1] + d[3]
    o["B3"] = ya * (nl(q) + ne(q)) / (nl(sh(q, -4)) + ne(sh(q, -4)))
    l1, l5, y2, y3 = v(-1) or ya, v(-5), v(-8) or ya, v(-12)
    R = {"L1": l1, "YA": ya}
    for k in (2, 3, 4, 6, 8): R[f"A{k}"] = A(k)
    R["S2"] = (ya + y2) / 2
    if y3: R["S3"] = (ya + y2 + y3) / 3
    else: R["S3"] = R["S2"]
    R["YAG"] = ya * l1 / l5 if l5 else ya; R["SL"] = l1 * ya / l5 if l5 else ya; R["HL"] = (l1 + ya) / 2
    n, lf = free(q); f = parts(q, n, lf)
    R["F1"] = ya + d[0] + d[2]; R["F2"] = R["F1"] + f[1]; R["F3"] = R["F2"] + f[3]
    R["G"] = G[q] - sum(v(-i) for i in range(1, 4)) if q in G and q[5] == "2" else ya
    for k in (2, 3, 4, 6, 8):
        R[f"H_YA_A{k}"] = (ya + R[f"A{k}"]) / 2; R[f"H_S2_A{k}"] = (R["S2"] + R[f"A{k}"]) / 2; R[f"H_G_A{k}"] = (R["G"] + R[f"A{k}"]) / 2
    for i in "123":
        for z in ("A4", "S2", "L1"): R[f"H_F{i}_{z}"] = (R["F" + i] + R[z]) / 2
    return o, R
def verdict(w, n, l8, mm, mr):
    if n < 12: return "TOO FEW"
    if w / n >= .7 and l8 >= 5 and mm < mr: return "WORTH BUILDING"
    if mm <= .9 * mr and w / n >= .5: return "CAUTION"
    return "SKIP"
def run(qs, title, drop=(), f="MAIN", full=False):
    T = {}; act = {q: LINES[q]["total"] for q in qs}
    for q in qs:
        o, R = forecasts(q); T[q] = {k: x for k, x in R.items() if k not in drop} | {"#" + k: x for k, x in o.items()}
    avg = st.mean(act.values()); print(f"\n== {title}: {len(qs)} quarters")
    for name, w in (("share of the quarter itself", lambda q: act[q]), ("share of the average quarter", lambda q: avg)):
        ms = lambda k: 100 * st.mean(abs(T[q][k] - act[q]) / w(q) for q in qs)
        names = [k for k in T[qs[0]] if k[0] != "#"]; rk = sorted(names, key=ms)
        for q in qs: T[q]["TOP2"] = (T[q][rk[0]] + T[q][rk[1]]) / 2
        h = min(rk[0], "TOP2", key=ms); e = lambda q, k: abs(T[q][k] - act[q])
        win = [e(q, "#" + f) < e(q, h) - 1e-9 for q in qs]; tie = [abs(e(q, "#" + f) - e(q, h)) <= 1e-9 for q in qs]
        n, ww, l8 = len(qs), sum(win), sum(win[-8:])
        v = verdict(ww, n, l8, ms("#" + f), ms(h)); v1 = verdict(ww - 1, n, l8 - (1 if win[-8:].count(True) else 0), ms("#" + f), ms(h))
        print(f"  {name}: {f} {ms('#'+f):.1f}% | hardest {h} {ms(h):.1f}% | won {ww} of {n} (ties {sum(tie)}), last 8: {l8} | {v}; with one win flipped {v1}")
        r8 = qs[-8:]; m8 = lambda k: 100 * st.mean(abs(T[q][k] - act[q]) / w(q) for q in r8)
        print(f"     last 8: {m8('#'+f):.1f}% against {m8(h):.1f}% | year ago {ms('YA'):.1f}%, won {sum(e(q,'#'+f)<e(q,'YA')-1e-9 for q in qs)}")
        if full:
            print("     rivals:", ", ".join(f"{k} {ms(k):.1f}" for k in rk[:14]), "...")
            print("     F1 %.1f F2 %.1f F3 %.1f L1 %.1f A4 %.1f S2 %.1f G %.1f" % tuple(ms(k) for k in ("F1", "F2", "F3", "L1", "A4", "S2", "G")))
            for b in ("B1", "B2", "B3", "B4", "B5"): print(f"     shorter form {b}: {ms('#'+b):.1f}%, main beats it {sum(e(q,'#'+f)<e(q,'#'+b)-1e-9 for q in qs)} of {n}")
    return T, act
def main():
    allq = [q for q in sorted(LINES) if q >= "2014Q3" and sh(q, -4) in LINES]
    cnt = [q for q in allq if not "2020Q1" <= q <= "2023Q4"]
    SEEN = ("2016Q3", "2017Q3") + tuple(f"{a}" for a in ("2018Q3", "2018Q4", "2019Q1", "2019Q2")) + tuple(q for q in cnt if q >= "2024Q3")
    T, act = run(cnt, "COUNTED, outside 2020 to 2023", full=True)
    print("\nquarter  reported  main   F3    year-ago  win over F3")
    for q in allq:
        o, R = forecasts(q); a = LINES[q]["total"]
        print(f"{q}  {a:6.1f}  {o['MAIN']:6.1f} {R['F3']:6.1f} {R['YA']:6.1f}  {'tie' if abs(o['MAIN']-R['F3'])<1e-9 else abs(o['MAIN']-a)<abs(R['F3']-a)}")
    ns = [q for q in cnt if abs(forecasts(q)[0]["MAIN"] - forecasts(q)[1]["F3"]) > 1e-9]
    if ns: run(ns, "counted quarters with European news (main differs from F3)")
    run([q for q in cnt if q not in SEEN], "counted, without quarters whose total was seen")
    run([q for q in cnt if q[:4] != "2016"], "counted, without 2016 (new stadium)")
    F = tuple(k for k in T[cnt[0]] if "F1" in k or "F2" in k or "F3" in k)
    run(cnt, "counted, rivals WITHOUT the free fixture steps (not the verdict)", drop=F)
    run([q for q in cnt if q < "2020"], "2014 to 2019"); run([q for q in cnt if q > "2023"], "since 2024")
    c = [q for q in allq if q not in cnt]
    if c: run(c, "2020 to 2023, apart")
if __name__ == "__main__": main()
