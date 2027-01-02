"""After the first score. Averages and wins only. Other readings of the inputs are in data/alt.csv (local)."""
import csv, sys
import score as S
sys.stdout.reconfigure(encoding="utf-8")
A = list(csv.DictReader(open(S.H / "data/alt.csv")))
names = list(dict.fromkeys(a["check"] for a in A))
T0 = {q: dict(r) for q, r in S.TON.items()}; R0 = dict(S.REV)


def run(tag, use=(), qs=S.COUNT):
    S.TON.clear(); S.TON.update({q: dict(r) for q, r in T0.items()}); S.REV.clear(); S.REV.update(R0)
    for a in A:
        if a["check"] in use:
            if a["field"] == "ratio": S.TON[a["q"]].update(t=a["value"], t_prev=1)
            else: S.REV[a["q"]] = (float(a["value"]), S.REV[a["q"]][1])
    act, F, O = S.table(qs); print(tag)
    for own, nm in ((False, "share of average"), (True, "share of itself ")):
        S.line(nm, S.judge(act, F, {q: O[q]["main"] for q in qs}, own))
    return act, F, O


run("as first scored")
for n in names: run(n, (n,))
run("all three", names)
run("first quarter of 2026 added", (), S.COUNT[:12] + ["2026Q1"] + S.COUNT[12:])
act, F, O = run("again as first scored, for the lines below")
qs = S.COUNT
t = {q: float(T0[q]["t"]) / float(T0[q]["t_prev"]) - 1 for q in qs}; r = {q: act[q] / S.REV[S.back(q, 1)][0] - 1 for q in qs}
m = lambda x: sum(x) / len(x); tm, rm = m(t.values()), m(r.values())
c = sum((t[q] - tm) * (r[q] - rm) for q in qs) / (sum((t[q] - tm) ** 2 for q in qs) * sum((r[q] - rm) ** 2 for q in qs)) ** .5
print(f"change in tonnes and change in revenue: same direction in {sum(t[q] * r[q] > 0 for q in qs)} of {len(qs)}, correlation {c:.2f}; average size {m([abs(x) for x in t.values()]):.1%} and {m([abs(x) for x in r.values()]):.1%}")
for own in (False, True):
    V = S.judge(act, F, {q: O[q]["main"] for q in qs}, own); R = V["R"]; W = {}
    me = S.miss(act, {q: O[q]["main"] for q in qs}, own)
    for k in R:
        h = S.miss(act, R[k], own); w = [x < y for x, y in zip(me, h)]; x = S.word(14, sum(w), sum(w[-8:]), m(me), m(h)); W[x] = W.get(x, 0) + 1
    print("against each simple forecast alone,", "share of itself:" if own else "share of average:", W)
    half = {q: (O[q]["main"] + F[q]["last quarter"]) / 2 for q in qs}; S.line("half the change in tonnes (seen after the score)", S.judge(act, F, half, own))
lead = [(S.REV[q][1] - S.day(T0[q]["notice"])).days for q in qs]; print("lead under 10 days:", sum(x < 10 for x in lead), "of", len(lead))
