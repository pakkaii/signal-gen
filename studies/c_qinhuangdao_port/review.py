"""Independent review, written from frozen_choices.json and not from score.py. Prints counts, averages and words only, nothing by period.
Part A reads the papers again with another PDF reader. Part B rebuilds the score. Part C: harder easy guesses nobody named; the list below was committed before it was scored.
Such a guess may lower the word, never raise it. Part D: fragility and luck. Part E: the associate's tonnes.
LIST OF PART C (none uses the notice of the quarter being forecast)
 averages: last 5, 7, 10, 12; middle value of the last 4, 6, 8; smoothed level with weight 0.2, 0.3, 0.5, 0.7
 season: same quarter over 4 and 5 years; last quarter x usual season over 3, 4, 5 years; half the season step over 1, 2, 3 years; average of the last 4 x season share of 1, 2, 3 years
 trend: last quarter plus half of the last step; straight line through the last 8
 within-group halves the frozen list leaves out: every pair of the first six, every pair of the other six
 blends without choosing: plain average and middle value of the 12 named bases, of the first six, of the other six
 tonnes of the quarter before, without the associate's port (Qinhuangdao + Huanghua), moving each of the 48 named bases; half of the old-tonnes move on each of the 48 (all tonnes)
 fee per tonne of the last quarter, and of the last four, x tonnes of the same quarter a year ago, over 2 and over 3 years
 yearly plan or half guidance: only if a yearly report prints a number"""
import csv, datetime as dt, itertools, math, pathlib, random, re, statistics as st, sys
import pypdfium2
H = pathlib.Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
C5 = ("coal", "ore", "oil", "container", "general"); PO = ("Qinhuangdao", "Caofeidian", "Huanghua")
ix = lambda y, k: 4 * int(y) + int(k) - 1
DAY = {(r["kind"], ix(r["year"], r["quarter"])): dt.date.fromisoformat(r["date"]) for r in rd("documents.csv")}
num = lambda s: float(s.replace(",", ""))


def pdf(p):
    d = pypdfium2.PdfDocument(str(p)); return "\n".join(d[i].get_textpage().get_text_range() for i in range(len(d))).replace("\r", "")


def part_a():
    print("== A. papers read again with another reader ==")
    ok = bad = q3 = 0; R = {ix(r["year"], r["quarter"]): r for r in rd("data/revenue.csv")}
    for z, r in R.items():
        t = pdf(H / f"data/docs/report_{z // 4}Q{z % 4 + 1}.pdf"); hit = False
        for l in t.split("\n"):
            if re.match(r"\s*(?:I\.|1\.)?\s*(?:Total |Operating )?revenue\b", l, re.I):
                v = [num(x) for x in re.findall(r"\d[\d,]{8,}\.\d\d", l)]
                if len(v) in (2, 4) and abs(v[-2] - float(r["ytd"])) < .01 and abs(v[-1] - float(r["comp"])) < .01: hit = True
                if z % 4 == 2 and v and abs(v[0] - (float(r["ytd"]) - float(R[z - 1]["ytd"]) if z - 1 in R else -1)) < .01 and not hit: q3 += 1
        ok += hit; bad += not hit
    print(f"revenue, year to date and year-ago column: {ok} of {ok + bad} papers agree to the last digit")
    T = {ix(r["year"], r["quarter"]): r for r in rd("data/tonnes.csv")}; P = {ix(r["year"], r["quarter"]): r for r in rd("data/ports.csv")}; g = tot = loose = 0
    for z, r in T.items():
        t = pdf(H / f"data/docs/notice_{z // 4}Q{z % 4 + 1}.pdf")
        want = [(r[k], r[k + "_c"]) for k in C5 + ("total",)] + [(P[z][k], P[z][k + "_c"]) for k in PO]
        flat = re.sub(r"\s+", " ", t); tot += 1
        f = lambda x: rf"{float(x):,.2f}".replace(".", r"\.") if not float(x) * 10 % 1 == 0 else rf"{float(x):,.1f}0?".replace(".", r"\.", 1)
        row = all(re.search(rf"(?<![\d.]){f(a)} {f(b)}(?![\d])", flat) for a, b in want); g += row
        loose += not row and all(re.search(rf"(?<![\d.]){f(a)}(?![\d])", flat) for w in want for a in w)
    print(f"tonnes by cargo, total and by port, both columns: {g} of {tot} notices agree side by side, {loose} more with the columns printed apart")
    # the December quarter as the yearly reports print it
    n = m = 0
    for y in range(2016, 2026):
        p = H / f"data/side/annual_report_{y}.pdf"; p = p if p.exists() else H / f"data/review/annual_report_{y}.pdf"
        if not p.exists(): continue
        t = pdf(p)
        for l in re.findall(r"Operating revenue((?: \d[\d,]{8,}\.\d\d){4})\s*\n", t):
            v = [num(x) for x in l.split()]; q = [float(R[ix(y, k)]["ytd"]) - (float(R[ix(y, k - 1)]["ytd"]) if k > 1 else 0) for k in (1, 2, 3, 4)]
            n += 1; m += all(abs(a - b) < .02 for a, b in zip(v, q)); break
    print(f"yearly reports that print all four quarters themselves: {n}; December quarter and the other three agree with year less nine months in {m}")
    dr = [abs(float(R[z + 4]["comp"]) / float(R[z]["ytd"]) - 1) for z in R if z + 4 in R]; dt_ = [abs(float(T[z + 4]["total_c"]) / float(T[z]["total"]) - 1) for z in T if z + 4 in T]
    print(f"year-ago figure differs from first print: revenue {sum(x > 1e-9 for x in dr)} papers, largest {max(dr):.3%}; total tonnes {sum(x > 1e-9 for x in dt_)}, largest {max(dt_):.3%}")


class Book:
    """year-to-date table seen on a day; quarters by subtraction, first print; half-years halved where a quarter is not in print"""
    def __init__(s, kind, rows, early=()):
        s.kind, s.rows, s.early = kind, rows, dict(early)          # rows: z -> (own, year-ago), each a tuple of numbers

    def ytd(s, z, D):
        o = []
        if z in s.rows and DAY[(s.kind, z)] <= D: o.append((s.rows[z][0], 0))
        elif z in s.early and s.early[z][1] <= D: o.append((s.early[z][0], 0))
        if z + 4 in s.rows and DAY[(s.kind, z + 4)] <= D: o.append((s.rows[z + 4][1], 1))
        return {k: v for v, k in o}

    def q(s, z, D):
        a = s.ytd(z, D); b = {0: None, 1: None} if z % 4 == 0 else s.ytd(z - 1, D)
        res = {k: a[k] if z % 4 == 0 else tuple(i - j for i, j in zip(a[k], b[k])) for k in a if k in b}
        if z in s.early and s.early[z][1] <= D: return s.early[z][0], False
        if res: 
            if len(res) == 2 and abs(a[1][-1] / a[0][-1] - 1) > .05: return res[1], False
            return res.get(0, res.get(1)), False
        e = z // 2 * 2 + 1; a = s.ytd(e, D); b = s.ytd(e - 2, D) if e % 4 == 3 else None
        for k in (0, 1):
            if k in a and (b is None or k in b): return tuple((i - (b[k][n] if b else 0)) / 2 for n, i in enumerate(a[k])), True
        return None, True

    def four(s, z, D):
        p = z - 1; a = s.rows[p][0]
        return a if p % 4 == 3 else tuple(i + f - c for i, f, c in zip(a, s.rows[p // 4 * 4 - 1][0], s.rows[p][1]))


REV = Book("report", {ix(r["year"], r["quarter"]): ((float(r["ytd"]),), (float(r["comp"]),)) for r in rd("data/revenue.csv")}, {ix(r["year"], r["quarter"]): ((float(r["value"]),), dt.date.fromisoformat(r["printed"])) for r in rd("data/early.csv")})
TON = Book("notice", {ix(r["year"], r["quarter"]): (tuple(float(r[k]) for k in C5 + ("total",)), tuple(float(r[k + "_c"]) for k in C5 + ("total",))) for r in rd("data/tonnes.csv")})
POR = Book("notice", {ix(r["year"], r["quarter"]): (tuple(float(r[k]) for k in PO) + (1.0,), tuple(float(r[k + "_c"]) for k in PO) + (1.0,)) for r in rd("data/ports.csv")})
FEE = {int(r["year"]): r for r in rd("data/fees.csv")}
PX = {ix(r["quarter"][:4], r["quarter"][-1]): (float(r["power"]) if int(r["power_months"]) >= 2 else None, float(r["wb_usd"]) * float(r["usdcny"])) for r in rd("../c_yankuang_coal/data/prices_q.csv")}
av = lambda v: sum(v) / len(v)
AN = ["last", "a2", "a3", "a4", "a6", "a8"]; BN = ["ya", "s2", "s3", "ya x growth", "last x step", "last x 2 steps"]


def twelve(X, z):
    g = lambda *i: [X[z - k] for k in i if z - k in X]; L = X[z - 1]; ya = X.get(z - 4, L); has = z - 5 in X
    a = [L] + [av(g(*range(1, n + 1))) for n in (2, 3, 4, 6, 8)]; stp = [X[z - i] / X[z - i - 1] for i in (4, 8) if z - i in X and z - i - 1 in X]
    b = [ya, av(g(4, 8) or [L]), av(g(4, 8, 12) or [L]), ya * L / X[z - 5] if has else ya, L * ya / X[z - 5] if has else L, L * av(stp) if stp else L]
    return dict(zip(AN, a)), dict(zip(BN, b))


mix = lambda a, b: {**a, **b, **{f"half {i}, half {j}": (a[i] + b[j]) / 2 for i in a for j in b}}


def case(z):
    D = DAY["notice", z]; now = TON.rows[z][0] if z % 4 == 0 else tuple(i - j for i, j in zip(TON.rows[z][0], TON.rows[z - 1][0])); R, T, P, lean = {}, {}, {}, set()
    for r in range(z - 21, z):
        v, s = REV.q(r, D); t, _ = TON.q(r, D); p, _ = POR.q(r, D)
        if v is None or t is None: continue
        if s:
            e = r // 2 * 2; u, w = TON.q(e, D)[0], TON.q(e + 1, D)[0]
            if u is None or w is None: continue
            t = tuple((i + j) / 2 for i, j in zip(u, w)); lean.add(r)
        R[r], T[r] = v[0], t
        if p: P[r] = p[0] + p[2]
    y = max(y for y in FEE if DAY["report", ix(y, 4)] <= D); yt = TON.rows[ix(y, 4)][0]; fee = [float(FEE[y][k]) / yt[i] for i, k in enumerate(C5)]
    W = lambda t: sum(f * x for f, x in zip(fee, t)); act = REV.rows[z][0][0] - (REV.rows[z - 1][0][0] if z % 4 else 0)
    r4, t4 = REV.four(z, D)[0], TON.four(z, D); o = dict(z=z, act=act, D=D, R=R, T=T, P=P, now=now, W=W, r4=r4, t4=t4, y=y, ours=r4 * W(now) / W(t4), lead=(DAY["report", z] - D).days, lean=any(z - i in lean for i in range(1, 6)))
    short = {k: R[k] for k in R if k >= z - 13}; A, B = twelve(short, z); G = {(n, "plain"): v for n, v in mix(A, B).items()}
    for nm, X in (("all", {k: T[k][-1] for k in short}), ("weighted", {k: W(T[k]) for k in short})):
        a, b = twelve(X, z); ya = X.get(z - 4, X[z - 1])
        for mv, t in (("quarter before", X[z - 1]), ("last year x growth", ya * X[z - 1] / X.get(z - 5, X[z - 1])), ("average of four", av([X[z - i] for i in (1, 2, 3, 4)]))):
            for n, v in mix({k: A[k] * t / a[k] for k in A}, {k: B[k] * t / b[k] for k in B}).items(): G[n, nm + " tonnes " + mv] = v
    i = 0 if PX[z][0] and all(PX[k][0] for k in short) else 1; a, b = twelve({k: PX[k][i] for k in short}, z)
    for w in (1, .5):
        mvd = lambda U, u: {k: U[k] * (1 + w * (PX[z][i] / u[k] - 1)) for k in U}
        for n, v in mix(mvd(A, a), mvd(B, b)).items(): G[n, f"coal price {w}"] = v
    o["G"] = G; o["A"], o["B"] = A, B
    return o


def extra(o):
    z, R = o["z"], o["R"]; L = R[z - 1]; g = lambda ks: [R[z - k] for k in ks if z - k in R]; E = {}
    for n in (5, 7, 10, 12): E[f"average of last {n}"] = av(g(range(1, n + 1)))
    for n in (4, 6, 8): E[f"middle of last {n}"] = st.median(g(range(1, n + 1)))
    for w in (.2, .3, .5, .7):
        s = None
        for k in sorted(R): s = R[k] if s is None else w * R[k] + (1 - w) * s
        E[f"smoothed {w}"] = s
    for n in (4, 5): E[f"same quarter of {n} years"] = av(g(range(4, 4 * n + 1, 4)) or [L])
    stp = [R[z - i] / R[z - i - 1] for i in (4, 8, 12, 16, 20) if z - i in R and z - i - 1 in R]
    for n in (3, 4, 5): E[f"last x season of {n} years"] = L * av(stp[:n] or [1])
    for n in (1, 2, 3): E[f"last x half season of {n} years"] = L * (1 + (av(stp[:n] or [1]) - 1) / 2)
    sh = [R[z - i] / av([R[z - i - k] for k in (1, 2, 3, 4)]) for i in (4, 8, 12) if all(z - i - k in R for k in (0, 1, 2, 3, 4))]
    for n in (1, 2, 3): E[f"average of four x season share of {n} years"] = av(g((1, 2, 3, 4))) * av(sh[:n] or [1])
    E["last plus half step"] = L + (L - R[z - 2]) / 2
    v = [(k, R[z - k]) for k in range(1, 9) if z - k in R]; mx = av([-k for k, _ in v]); my = av([x for _, x in v]); E["line through last 8"] = my - mx * sum((-k - mx) * (x - my) for k, x in v) / sum((-k - mx) ** 2 for k, _ in v)
    for U in (o["A"], o["B"]):
        for i, j in itertools.combinations(U, 2): E[f"half {i}, half {j}"] = (U[i] + U[j]) / 2
    for nm, U in (("12 bases", {**o["A"], **o["B"]}), ("first six", o["A"]), ("other six", o["B"])): E["plain average of " + nm] = av(list(U.values())); E["middle of " + nm] = st.median(U.values())
    X = {k: o["P"][k] for k in o["P"] if k >= z - 13 and k in R}
    if z - 1 in X:
        a, b = twelve(X, z)
        for n, v in mix({k: o["A"][k] * X[z - 1] / a[k] for k in a}, {k: o["B"][k] * X[z - 1] / b[k] for k in b}).items(): E[n + " | own two ports' tonnes of the quarter before"] = v
    for n in mix(o["A"], o["B"]): E[n + " | half move, tonnes of the quarter before"] = (o["G"][n, "plain"] + o["G"][n, "all tonnes quarter before"]) / 2
    T = {k: o["W"](t) for k, t in o["T"].items()}
    for nm, f in (("last", L / T[z - 1]), ("last four", sum(g((1, 2, 3, 4))) / sum(T[z - k] for k in (1, 2, 3, 4)))):
        for n in (1, 2, 3): E[f"fee of {nm} x tonnes of same quarter over {n}"] = f * av([T[z - 4 * i] for i in range(1, n + 1) if z - 4 * i in T] or [T[z - 1]])
    return E


def miss(S, f, m): return av([abs(f(o) - o["act"]) / (o["act"] if m == 1 else 1) for o in S]) / (1 if m == 1 else av([o["act"] for o in S]))
def wins(S, f, g): return [abs(f(o) - o["act"]) < abs(g(o) - o["act"]) for o in S]


def word(w, a, b):
    n, k, l = len(w), sum(w), sum(w[-8:])
    if n < 12: return "too few"
    if k >= .7 * n and l >= 5 and a < b: return "worth building" if k - 1 >= .7 * n and l - 1 >= 5 else "caution (one flip)"
    return "caution" if a <= .9 * b and k >= n / 2 else "skip"


def line(t, S, g, f=lambda o: o["ours"]):
    w = wins(S, f, g); x = [(miss(S, f, m), miss(S, g, m)) for m in (1, 2)]; s = [word(w, *v) for v in x]
    print(f"  {t:<62} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])} | {x[0][0]:.2%} v {x[0][1]:.2%} {s[0]} | {x[1][0]:.2%} v {x[1][1]:.2%} {s[1]}"); return s


def main():
    part_a()
    ALL = [case(z) for z in range(ix(2017, 3), ix(2026, 3) + 1)]; C = [o for o in ALL if not 2020 <= o["z"] // 4 <= 2023]; n = len(C); ours = lambda o: o["ours"]
    print(f"\n== B. rebuild ==\ncounted {n}, shown apart {len(ALL) - n}, lead {min(o['lead'] for o in C)} to {max(o['lead'] for o in C)} days, leaning on a stand-in {sum(o['lean'] for o in C)}, easy guesses {len(C[0]['G'])}")
    old = {r["quarter"]: r for r in rd("data/out_periods.csv")}; print("largest gap to the tester's own file:", f"ours {max(abs(o['ours'] / float(old[str(o['z'] // 4) + 'Q' + str(o['z'] % 4 + 1)]['OURS']) - 1) for o in ALL):.1e}", end="; ")
    rk = sorted(C[0]["G"], key=lambda k: miss(C, lambda o: o["G"][k], 1)); a = rk[0]; b = next(k for k in rk if k[0] != a[0]); hard = lambda o: (o["G"][a] + o["G"][b]) / 2
    rk2 = sorted(rk, key=lambda k: miss(C, lambda o: o["G"][k], 2)); print("hardest two the same by both measures:", {rk2[0], next(k for k in rk2 if k[0] != rk2[0][0])} == {a, b})
    print("hardest two:", a, "+", b, f"| alone {miss(C, lambda o: o['G'][a], 1):.2%}, {miss(C, lambda o: o['G'][b], 1):.2%}")
    line("VERDICT LINE: ours v average of the two hardest", C, hard); line("ours v hardest single", C, lambda o: o["G"][a]); line("ours v average of last 2", C, lambda o: o["G"]["a2", "plain"])
    cut = sum(any(s in ("skip",) for s in [word(wins(C, ours, lambda o: o["G"][k]), miss(C, ours, m), miss(C, lambda o: o["G"][k], m)) for m in (1, 2)]) for k in rk); print(f"  of the {len(rk)} named guesses, one by one, ours would be a skip against {cut}")
    print("\n== C. harder easy guesses nobody named =="); X = {o["z"]: extra(o) for o in ALL}; N = [k for k in X[C[0]["z"]] if all(k in X[o["z"]] for o in C)]
    r = sorted(N, key=lambda k: miss(C, lambda o: X[o["z"]][k], 1)); print("tried", len(N), "| hardest first:")
    for k in r[:8]: line(k[:60], C, lambda o: X[o["z"]][k])
    print(" the plain ones:")
    for k in ("plain average of 12 bases", "middle of 12 bases", "plain average of first six", "plain average of other six", "average of last 12", "smoothed 0.5", "same quarter of 4 years", "last x season of 3 years", "average of four x season share of 2 years", "fee of last x tonnes of same quarter over 1"): line(k, C, lambda o: X[o["z"]][k])
    low = [k for k in N if "skip" in [word(wins(C, ours, lambda o: X[o["z"]][k]), miss(C, ours, m), miss(C, lambda o: X[o["z"]][k], m)) for m in (1, 2)]]; print(f" new guesses against which ours is a skip: {len(low)}", low[:12])
    nw = [sum(wins(C, ours, lambda o: X[o["z"]][k])) for k in N]; print(f" wins against the new guesses: {min(nw)} to {max(nw)}, middle {st.median(nw)}")
    line("average of the hardest new one and the frozen hardest", C, lambda o: (X[o["z"]][r[0]] + hard(o)) / 2); line("average of the two hardest new ones", C, lambda o: (X[o["z"]][r[0]] + X[o["z"]][r[1]]) / 2)
    print(" the frozen procedure carried further (the k hardest with different bases, all 594 guesses together):")
    val = lambda k: (lambda o: o["G"][k]) if isinstance(k, tuple) else (lambda o: X[o["z"]][k]); pool = sorted(rk + N, key=lambda k: miss(C, val(k), 1)); seen, pick = set(), []
    for k in pool:
        u = k[0] if isinstance(k, tuple) else k.split(" | ")[0]
        if u not in seen: seen.add(u); pick.append(k)
    for k in (2, 3, 4, 5, 8, 10, 20): line(f"average of the {k} hardest", C, lambda o: av([val(i)(o) for i in pick[:k]]))
    act = [o["act"] for o in C]; eo = [abs(ours(o) / o["act"] - 1) for o in C]; m0 = av(eo); V = [[val(k)(o) for o in C] for k in pool]; sk = tot = 0
    for p, q in itertools.combinations(V, 2):
        e = [abs((i + j) / 2 / a - 1) for i, j, a in zip(p, q, act)]; tot += 1; sk += not (m0 <= .9 * av(e) and 2 * sum(i < j for i, j in zip(eo, e)) >= n)
    print(f"  all {tot:,} pairs of guesses, picked with hindsight: ours would be a skip against {sk / tot:.1%} of them")
    print("\n== D. fragility and luck ==")
    c = {}
    for i in range(n): S = C[:i] + C[i + 1:]; s = word(wins(S, ours, hard), miss(S, ours, 1), miss(S, hard, 1)); c[s] = c.get(s, 0) + 1
    print("one quarter out:", c); c = {}
    for i, j in itertools.combinations(range(n), 2): S = [o for k, o in enumerate(C) if k not in (i, j)]; s = {word(wins(S, ours, hard), miss(S, ours, m), miss(S, hard, m)) for m in (1, 2)}; s = "skip" if "skip" in s else "caution"; c[s] = c.get(s, 0) + 1
    print("any two out (of 210 pairs):", c)
    d = lambda o: (abs(hard(o) - o["act"]) - abs(ours(o) - o["act"])) / o["act"]; best = sorted(C, key=d, reverse=True)
    for k in (1, 2, 3): line(f"the best {k} out", [o for o in C if o not in best[:k]], hard)
    for t, S in (("October-December, counted", [o for o in C if o["z"] % 4 == 3]), ("October-December, 2020 to 2023", [o for o in ALL if o["z"] % 4 == 3 and o not in C]), ("the other three seasons, counted", [o for o in C if o["z"] % 4 != 3]), ("2017 to 2019", [o for o in C if o["z"] < ix(2020, 1)]), ("2024 on", [o for o in C if o["z"] >= ix(2024, 1)]), ("2020 to 2023", [o for o in ALL if o not in C]), ("all 37", ALL)): line(t, S, hard)
    S = [o for o in C if o["z"] % 4 == 3]; print(f"  October-December: ours too high in {sum(ours(o) > o['act'] for o in S)} of {len(S)}; 2020 to 2023 too high in {sum(ours(o) > o['act'] for o in ALL if o['z'] % 4 == 3 and o not in C)} of 4")
    tail = lambda k, m: sum(math.comb(m, i) for i in range(k, m + 1)) / 2 ** m; D = [d(o) for o in C]; rnd = random.Random(1); big = 20000
    print(f"luck: coin toss gives {sum(wins(C, ours, hard))} or more of {n} in {tail(sum(wins(C, ours, hard)), n):.0%}; swapping the two at random gives a lead this large in {sum(av([x * rnd.choice((1, -1)) for x in D]) >= av(D) for _ in range(big)) / big:.0%}")
    k = sum(wins(ALL, ours, hard)); print(f"all 37 quarters, 2020 to 2023 included: coin toss gives {k} or more of 37 in {tail(k, 37):.1%} (looked at after the score)")
    gs = [(o["W"](o["now"]) / (o["W"](o["t4"]) / 4)) for o in C]; base = [o["r4"] / 4 for o in C]; act = [o["act"] for o in C]; hs = [abs(hard(o) / o["act"] - 1) for o in C]; m0 = miss(C, ours, 1); k1 = k2 = 0
    for _ in range(big):
        p = gs[:]; rnd.shuffle(p); e = [abs(x * y / z - 1) for x, y, z in zip(base, p, act)]; k1 += av(e) <= m0; k2 += sum(i < j for i, j in zip(e, hs)) * 2 >= n and av(e) <= .9 * av(hs)
    print(f"tonnes moves handed to the wrong quarters: as small a miss in {k1 / big:.2%}, at least caution in {k2 / big:.2%}")
    print("\n== E. the associate's tonnes (second grade, after the score, cannot change the word) ==")
    sub = lambda t: t[0] + t[2]
    def own(o, kind):
        z = o["z"]; D = o["D"]; pn = POR.rows[z][0] if z % 4 == 0 else tuple(i - j for i, j in zip(POR.rows[z][0], POR.rows[z - 1][0])); p4 = POR.four(z, D); py = POR.rows[ix(o["y"], 4)][0]; ty = TON.rows[ix(o["y"], 4)][0]
        if kind == "two ports": return o["r4"] * (pn[0] + pn[2]) / (p4[0] + p4[2])
        f = [float(FEE[o["y"]][k]) / ty[i] for i, k in enumerate(C5)]; f[1] = float(FEE[o["y"]]["ore"]) / py[2]
        V = lambda t, p: sum(f[i] * (p[2] if i == 1 else t[i]) for i in range(5))
        return o["r4"] * V(o["now"], pn) / V(o["t4"], p4) if kind == "ore by Huanghua" else o["R"][z - 1] * V(o["now"], pn) / V(TON.q(z - 1, D)[0], POR.q(z - 1, D)[0])
    print("associate's port as a share of all tonnes, middle:", f"{st.median(r[0][1] / sum(r[0][:3]) for r in POR.rows.values()):.0%}")
    line("whole Caofeidian port left out, no weights", C, hard, lambda o: own(o, "two ports")); line("ore counted by Huanghua's tonnes, weights by cargo", C, hard, lambda o: own(o, "ore by Huanghua")); line("same, from last quarter's revenue", C, hard, lambda o: own(o, "last"))
    for t, S in (("2017 to 2019", [o for o in C if o["z"] < ix(2020, 1)]), ("2024 on", [o for o in C if o["z"] >= ix(2024, 1)])): line("ore counted by Huanghua's tonnes, " + t, S, hard, lambda o: own(o, "ore by Huanghua"))


if __name__ == "__main__": main()
