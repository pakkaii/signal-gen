"""Made after the first score; changes no verdict. (1) who won which half; (2) pairs of simple forecasts averaged;
(3) how much rounding of the company's early figures alone could do."""
import itertools, pathlib, random, sys
sys.stdout.reconfigure(encoding="utf-8")
SRC = (pathlib.Path(__file__).resolve().parent / "score.py").read_text(encoding="utf-8")
for name in ("company.csv", "company_alt.csv"):
    G = {"__name__": "x", "__file__": __file__}; exec(SRC.replace('rd("company.csv")', f'rd("{name}")'), G)
    T, S, REL, fc = G["T"], G["S"], G["REL"], G["forecasts"]
    Y = [y for y in range(2010, 2027) if not 2020 <= y <= 2023 and y in S and y - 1 in S and REL[y] > S[y]["oct_feb"][1] + G["ALLOW"]]
    X = {y: fc(y) for y in Y}; A = [n for n in X[Y[0]] if n[0] == "A"]
    e = lambda f, y: abs(f / T[y] - 1) * 100
    print("==", name, len(Y))
    for r in ("A2", "A16", "A31", "A32"): print(r, " ".join(f"{y}:{e(X[y][r], y):.1f}{'<' if e(X[y][r], y) <= e(X[y]['MAIN'], y) else ''}" for y in Y))
    print("MAIN", " ".join(f"{y}:{e(X[y]['MAIN'], y):.1f}" for y in Y))
    P = []
    for a, b in itertools.combinations(A, 2):
        f = {y: (X[y][a] + X[y][b]) / 2 for y in Y}
        P.append((sum(e(f[y], y) for y in Y) / len(Y), sum(e(X[y]["MAIN"], y) < e(f[y], y) for y in Y), a, b))
    P.sort(); print("best averaged pairs (miss, our wins):", [(round(m, 2), w, a, b) for m, w, a, b in P[:4]], "fewest wins:", min(P, key=lambda t: t[1])[1:], "pairs leaving us under 6 wins:", sum(p[1] < 6 for p in P), "of", len(P))
    H1, FY = G["H1"], G["FY"]; h0, f0 = dict(H1), dict(FY); random.seed(1); res = []
    for _ in range(2000):
        for y in H1: H1[y] = h0[y] + random.uniform(-1, 1) * (.05 if y <= 2014 else .005)
        for y in FY: FY[y] = f0[y] + random.uniform(-1, 1) * (.05 if y <= 2012 else .005)
        T.update({y: FY[y] - H1[y] for y in FY}); Z = {y: fc(y) for y in Y}
        m = {n: sum(e(Z[y][n], y) for y in Y) / len(Y) for n in A + ["MAIN"]}; k = min(A, key=m.get)
        w = sum(e(Z[y]["MAIN"], y) < e(Z[y][k], y) for y in Y); res.append((w, m["MAIN"], m[k]))
    print("rounding redrawn 2000 times: wins", {w: sum(r[0] == w for r in res) for w in sorted({r[0] for r in res})}, "share reaching 9 wins", sum(r[0] >= 9 for r in res) / 2000,
          "share at least 6 wins and a tenth smaller miss", sum(r[0] >= 6 and r[1] <= .9 * r[2] for r in res) / 2000)
