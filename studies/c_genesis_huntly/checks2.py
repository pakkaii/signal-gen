"""Check added after the first score. The open file of September 2020 has no Huntly rows at all (August 404 GWh, October 435 GWh).
That quarter is not counted, but it is one of the points the rivals' fitted lines learn from. Here it is repaired or dropped, and lines with a short memory are added."""
import sys
import numpy as np
import score as s
sys.stdout.reconfigure(encoding="utf-8")
C0, R, O, V0, S, k19 = s.build(); M = O["MAIN count x last quarter's ratio"]; ts = [t for t in s.COUNTED if t in M]; B = s.I("2020Q3"); load0 = s.load


def show(name, V):
    for how in "ab":
        k, w, w8, m, r, g = s.judge(M, V, R, ts, how)
        print("%-42s %s) won %2d, last 8: %d, %.2f%% against %.2f%% -> %s; one flipped: %s (%s)" % (name, how, w, w8, m, r, g, s.grade(13, w - 1, w8 - 1, 8, m, r), k))


def variant(fix):
    def load():
        x = load0(); fix(x[0]); return x
    s.load = load
    try: return s.build()[3]
    finally: s.load = load0


def repair(C):
    d = C[B]; miss = R[B] / .99 - d["hly"]; coal = miss * .43                       # August and October: 42% and 43% from the old steam units
    d["coal"] += coal; d["gas_thrml"] += miss - coal; d["gas"] += miss - coal; d["natA"] += miss; d["natT"] += miss; d["all"] += miss


def drop(C): C.pop(B)


show("as first scored", V0); V1 = variant(repair); show("September 2020 repaired", V1)
V2 = {k: dict(v) for k, v in V0.items()}
s.load = load0; C, _, H, _, P, _ = load0(); repair(C)
for n in (8, 12, 16):                                                              # lines fitted on the last n quarters only
    for nm, ks in (("all thermal", ["natA"]), ("thermal without cogeneration", ["natT"]), ("coal and gas", ["coal", "gas"]), ("coal and gas without cogeneration", ["coal", "gas_thrml"])):
        V1["L short %d, %s" % (n, nm)] = {t: max(0.0, float(np.dot(np.linalg.lstsq(np.array([[1.0] + [C[i][k] for k in ks] for i in range(t - n, t)]), np.array([H[i] for i in range(t - n, t)]), rcond=None)[0], [1.0] + [C[t][k] for k in ks]))) for t in ts}
show("repaired, short lines added", V1)
for how in "ab": print(how, ", ".join("%s %.2f%% (won %d)" % (k, s.miss(V1[k], R, ts, how), s.wins(M, V1[k], R, ts)) for k in sorted((k for k in V1 if all(t in V1[k] for t in ts)), key=lambda k: s.miss(V1[k], R, ts, how))[:6]))
D = O["B count + last quarter's difference"]
print("\nthe shorter form 'count + last quarter's difference' against the hardest rivals of the first score (12 quarters):")
tt = [t for t in ts if t in D]
for how in "ab":
    k = s.hardest(V0, R, ts, how); print("  %s) won %d of %d, last 8: %d, %.2f%% against %.2f%%" % (how, s.wins(D, V0[k], R, tt), len(tt), s.wins(D, V0[k], R, tt[-8:]), s.miss(D, R, tt, how), s.miss(V0[k], R, tt, how)))
d = [C0[t]["hly"] - R[t] for t in ts]; print("counted less reported, GWh, counted quarters: %.1f to %.1f, average %.1f" % (min(d), max(d), sum(d) / 13))
print("our miss in GWh:", ", ".join("%s %+.1f" % (s.Q(t), M[t] - R[t]) for t in ts))
kb = s.hardest(V0, R, ts, "b"); print("quarters lost to", kb + ":", [s.Q(t) for t in ts if not s.wins(M, V0[kb], R, [t])])
ka = s.hardest(V0, R, ts, "a"); print("quarters lost to", ka + ":", [s.Q(t) for t in ts if not s.wins(M, V0[ka], R, [t])])
