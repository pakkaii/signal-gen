"""Scores the frozen rules once. Prints averages, wins and verdicts only: nothing by quarter."""
import json, pathlib, re, sys
import openpyxl
from inputs import cattle, company, OWN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent; S = H.parent
prev = lambda q, n=1: ((q[0] * 4 + q[1] - 1 - n) // 4, (q[0] * 4 + q[1] - 1 - n) % 4 + 1)
mq = lambda y, m: (y, (m - 1) // 3 + 1)
mean = lambda x: sum(x) / len(x)


def build():
    C = cattle(); own, nat, months = {}, {}, {}
    for y, m, n, h in C:
        q = mq(y, m); nat[q] = nat.get(q, 0) + h / 1000; months.setdefault(q, set()).add(m)
        if any(re.search(p, n, re.I) and (y, m) >= st for p, st in OWN): own[q] = own.get(q, 0) + h / 1000
    extra = H / "data" / "inac2026.json"            # only if the weekly PDF gives whole months or quarters by company
    if extra.exists():
        for k, v in json.load(open(extra)).items():
            q = (int(k[:4]), int(k[-1])); own[q], nat[q] = v["own"] / 1000, v["nat"] / 1000; months[q] = {1, 2, 3}
    full = {q for q in months if len(months[q]) == 3 and q <= (2026, 3)}
    co = company(); first = lambda k: {q: l[0][1] for q, l in co[k].items()}
    return own, nat, full, first(("heads", "Uruguay")), first(("rev", "Uruguay")), first(("heads", "Paraguay"))


def money():
    fx, beef = {}, {}
    for r in json.load(open(S / "f_brazil_exporters/data/bcb_usd_monthly_3698.json")):
        d, m, y = r["data"].split("/"); fx.setdefault(mq(int(y), int(m)), []).append(float(r["valor"]))
    s = openpyxl.load_workbook(S / "c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", data_only=True, read_only=True)["Monthly Prices"]
    rows = list(s.iter_rows(values_only=True)); c = next(i for r in rows[:8] for i, v in enumerate(r) if isinstance(v, str) and v.strip().startswith("Beef"))
    for r in rows:
        if isinstance(r[0], str) and re.fullmatch(r"\d{4}M\d\d", r[0]) and isinstance(r[c], (int, float)):
            beef.setdefault(mq(int(r[0][:4]), int(r[0][5:])), []).append(r[c])
    return {q: mean(v) for q, v in fx.items() if len(v) == 3}, {q: mean(v) for q, v in beef.items() if len(v) == 3}


def rivals(A, q, scale=None, move=None):
    """all simple forecasts for q from figures before q. scale: lift for purchases; move(q0,q): price step"""
    a = {k: v * (scale(k, q) if scale else 1) * (move(k, q) if move else 1) for k, v in A.items() if k < q}
    L = a[prev(q)]; Y = a.get(prev(q, 4), L); R = {"last": L, "year_ago": Y}
    for n in range(2, 9): R[f"avg_{n}"] = mean([a[prev(q, i)] for i in range(1, n + 1) if prev(q, i) in a])
    for n in (2, 3): R[f"same_q_{n}"] = mean([a[prev(q, 4 * i)] for i in range(1, n + 1) if prev(q, 4 * i) in a] or [L])
    R["growth"] = Y * L / a[prev(q, 5)] if prev(q, 5) in a and prev(q, 4) in a else L
    R["mix_year_last"] = (Y + L) / 2
    for n in range(2, 9): R[f"mix_year_avg_{n}"] = (Y + R[f"avg_{n}"]) / 2; R[f"mix_last_avg_{n}"] = (L + R[f"avg_{n}"]) / 2
    return R


def report(name, A, F, riv, sides, qs, verdict=True):
    """F main forecasts, riv {name:{q:f}} without signal, sides {name:{q:f}} with signal"""
    M = mean([A[q] for q in qs]); V = []; picked = []
    print(f"\n## {name}: {len(qs)} quarters")
    for lab, den in (("share of the quarter itself", lambda q: A[q]), ("share of the average quarter", lambda q: M)):
        e = lambda f, Q=qs: [100 * abs(f[q] - A[q]) / den(q) for q in Q]
        rk = sorted(riv, key=lambda r: mean(e(riv[r]))); pool = dict(riv)
        pool["top2"] = {q: (riv[rk[0]][q] + riv[rk[1]][q]) / 2 for q in qs}
        for grade, P in (("A, no signal", pool), ("with the national total among the rivals", {**pool, **{k: v for k, v in sides.items() if k.startswith("national")}})):
            h = min(P, key=lambda r: mean(e(P[r]))); a, b = e(F), e(P[h]); w = [x < y for x, y in zip(a, b)]; n = len(w)
            word = lambda w, a=a, b=b: "too few" if n < 12 else "worth building" if sum(w) >= .7 * n and sum(w[-8:]) >= 5 and mean(a) < mean(b) else "caution" if mean(a) <= .9 * mean(b) and sum(w) >= n / 2 else "skip"
            v = word(w); fl = w[:]
            if True in fl: fl[max(i for i, x in enumerate(fl) if x)] = False
            v2 = word(fl)
            loo = [(mean([x for j, x in enumerate(a) if j != i]), mean([x for j, x in enumerate(b) if j != i])) for i in range(n)]
            print(f"{lab} | {grade}: hardest '{h}' | ours {mean(a):.1f}% v {mean(b):.1f}% | won {sum(w)}/{n} | last 8: {sum(w[-8:])}/8, {mean(a[-8:]):.1f}% v {mean(b[-8:]):.1f}% | {v}; one win turned: {v2} | leaving out any one quarter, ours is {min(x / y for x, y in loo):.2f} to {max(x / y for x, y in loo):.2f} of theirs")
            if grade[0] == "A": V.append(v if v == v2 else {"worth building": "caution", "caution": "skip"}.get(v, v)); picked.append(h)
        print("   simple forecasts:", ", ".join(f"{r} {mean(e(pool[r])):.1f}" for r in sorted(pool, key=lambda r: mean(e(pool[r])))[:8]), "| last", f"{mean(e(riv['last'])):.1f}", "year_ago", f"{mean(e(riv['year_ago'])):.1f}")
        for s in sides: print(f"   with the signal, '{s}': {mean(e(sides[s])):.1f}% | ours closer in {sum(x < y for x, y in zip(e(F), e(sides[s])))}/{len(qs)}")
    if verdict: print("VERDICT (lower of the two measures):", min(V, key=["too few", "skip", "caution", "worth building"].index).upper())
    return picked


def main():
    own, nat, full, A, R, PY = build()
    allq = [q for q in sorted(full) if (2019, 2) <= q <= (2026, 3) and q in A]
    cnt = [q for q in allq if not 2020 <= q[0] <= 2023]; mid = [q for q in allq if 2020 <= q[0] <= 2023]
    print("Gate 1, counted quarters:", len(cnt), "(at least 12 needed)")
    if len(cnt) < 12: print("STOP: too few periods to judge"); return
    nf = {q: nat[q] * A[prev(q)] / nat[prev(q)] for q in allq}
    g = mean([100 * abs(nf[q] / A[q] - 1) for q in cnt]); print(f"Gate 2, national total x last share misses by {g:.1f}% on the counted quarters:", "under 4%, plants have almost nothing to add" if g < 4 else "not under 4%")
    lift = lambda k, q: (1 if k >= (2023, 4) or q < (2023, 3) else 1 if k == (2023, 3) and q <= (2023, 3) else 3700 / 3100 if k == (2023, 3) else 3700 / 2500 if q >= (2023, 4) else 3100 / 2500)
    def table(X, Q, moves):
        T = {}
        for q in Q:
            for st, sc in (("", None), ("stepped ", lift)):
                for mn, mv in moves.items():
                    for k, v in rivals(X, q, sc, mv).items(): T.setdefault(st + k + mn, {})[q] = v
        return T
    F = {q: own[q] * A[prev(q)] / own[prev(q)] for q in allq}
    ratio = {q: A[q] / own[q] for q in A if q in own and q in full | {(2019, 1)}}
    sides = {"national total x last share": nf, "plain sum": {q: own[q] for q in allq},
             "sum x average of four ratios": {q: own[q] * mean([ratio[prev(q, i)] for i in range(1, 5) if prev(q, i) in ratio]) for q in allq},
             "year ago x yearly growth of the sum": {q: (own[q] * A[prev(q, 4)] / own[prev(q, 4)] if prev(q, 4) in A else F[q]) for q in allq}}
    print(f"Company count / state count of its plants: average {mean([ratio[q] for q in cnt]):.3f}, range {min(ratio[q] for q in cnt):.2f} to {max(ratio[q] for q in cnt):.2f}")
    report("HEADS in Uruguay, counted quarters", A, F, table(A, allq, {"": None}), sides, cnt)
    report("HEADS in Uruguay, 2020 to 2023, apart", A, F, table(A, allq, {"": None}), sides, mid, False)
    fx, beef = money(); cr = [q for q in cnt if q in fx and q in beef]
    mv = {"": None, " x dollar": lambda k, q: fx[q] / fx[k], " x dollar x beef price": lambda k, q: fx[q] * beef[q] / fx[k] / beef[k]}
    G = {q: R[prev(q)] * own[q] / own[prev(q)] * fx[q] / fx[prev(q)] for q in cr}
    sr = {"national total instead of plants": {q: R[prev(q)] * nat[q] / nat[prev(q)] * fx[q] / fx[prev(q)] for q in cr}, "without the dollar": {q: R[prev(q)] * own[q] / own[prev(q)] for q in cr},
          "with the beef price": {q: G[q] * beef[q] / beef[prev(q)] for q in cr}}
    report("GROSS REVENUE in Uruguay, counted quarters (second figure)", R, G, table(R, cr, mv), sr, cr)
    p = H / "data" / "paraguay_national.json"
    if p.exists():
        N = {(int(k[:4]), int(k[-1])): v / 1000 for k, v in json.load(open(p)).items()}
        pq = [q for q in sorted(N) if q >= (2024, 1) and prev(q) in N and q in PY]
        report("PARAGUAY, national total of export plants x last share (side table, no verdict)", PY, {q: N[q] * PY[prev(q)] / N[prev(q)] for q in pq}, {k: v for k, v in table(PY, pq, {"": None}).items() if not k.startswith("stepped")}, {}, pq, False)


if __name__ == "__main__": main()
