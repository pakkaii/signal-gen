"""Second, separate calculation of the surprise F and of the main forecast, written differently. Prints only the largest difference."""
import json, math, pathlib, csv
from datetime import date, timedelta
H = pathlib.Path(__file__).resolve().parent
al = json.loads((H / "aliases.json").read_text(encoding="utf-8"))
acc = {}
for lg in ("en", "es", "de", "it", "fr"):
    elo, seen, prev = {}, {}, None
    for y in range(2014, 2027):
        ms = []
        for m in json.loads((H / "data" / "of" / f"{y}-{(y + 1) % 100:02d}_{lg}.1.json").read_text(encoding="utf-8"))["matches"]:
            sc = m.get("score")
            if sc:
                sc = sc if isinstance(sc, list) else sc["ft"]
                ms.append((m["date"], al[lg].get(m["team1"], m["team1"]), al[lg].get(m["team2"], m["team2"]), sc))
        now = {t for m in ms for t in m[1:3]}
        out = [elo[t] for t in elo if t not in now]
        st = sum(out) / len(out) if out else 1500
        elo = {t: elo.get(t, st) for t in now}
        seen = {t: seen[t] if t in seen and y > 2014 else 0 for t in now}
        for d in sorted({m[0] for m in ms}):
            up = []
            for _, h, a, (x, z) in (m for m in ms if m[0] == d):
                g = elo[h] + 65 - elo[a]
                s = math.exp(math.log(10) * g / 800)
                w = {"h": s / (s + 1 / s + .75), "a": 1 / s / (s + 1 / s + .75)}
                f = "h" if w["h"] >= w["a"] else "a"
                won = (x > z) if f == "h" else (z > x)
                if seen[h] >= 10 and seen[a] >= 10:
                    q = f"{d[:4]}Q{(int(d[5:7]) + 2) // 3}"
                    acc.setdefault(q, []).append(w[f] - won)
                up.append((h, a, 20 * ((x > z) + .5 * (x == z) - 1 / (1 + 10 ** (-g / 400)))))
            for h, a, u in up:
                elo[h] += u; elo[a] -= u; seen[h] += 1; seen[a] += 1
F = {q: 100 * sum(v) / len(v) for q, v in acc.items() if len(v) >= 100}
sig = {r["quarter"]: float(r["F"]) for r in csv.DictReader(open(H / "data" / "signal.csv", encoding="utf-8"))}
print("quarters", len(F), len(sig), "largest difference of F", max(abs(F[q] - sig[q]) for q in sig))
import sys
if "--forecast" in sys.argv:
    M = {r["quarter"]: float(r["margin"]) for r in csv.DictReader(open(H / "data" / "margins.csv", encoding="utf-8"))}
    Q = sorted(M)
    X, Y = {}, {}
    for i, q in enumerate(Q):
        b = [F[p] for p in Q[max(0, i - 4):i] if p in F]
        if i >= 4 and b and q in F:
            X[q], Y[q] = F[q] - sum(b) / len(b), M[q] - sum(M[p] for p in Q[i - 4:i]) / 4
    import score
    m, r, s = score.read()
    worst = 0
    for i, q in enumerate(Q):
        if q >= "2017Q1":
            tr = [p for p in X if p < q]
            k = min(1, max(0, sum(X[p] * Y[p] for p in tr) / sum(X[p] ** 2 for p in tr)))
            worst = max(worst, abs(sum(M[p] for p in Q[i - 4:i]) / 4 + k * X[q] - score.ours(m, s, score.idx(q))[0]))
    print("largest difference of the forecast", worst)
