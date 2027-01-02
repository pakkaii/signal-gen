"""Independent review, 2 January 2027. Written from frozen_choices.json and frozen_amendment.json, not from score.py.
Starts from cum.csv, matches.csv and prize.csv. Run in this folder: python -X utf8 review.py > out_review.txt"""
import csv, collections, statistics as st
KEYS = ("total", "t_league", "t_euro", "tv_lfp", "tv_uefa")
rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
num = lambda x: float(x) if x else None
idx = lambda season, k: season * 4 + 2 + k                       # quarter number: year*4 + (0..3); k = 0 is July to September
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
Qn = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
sea = lambda i: (i - 2) // 4

# ---------- quarters out of cumulative figures
def build(clean):
    cum = {(int(r["season"]), int(r["months"]) // 3): {k: num(r[k]) for k in KEYS} for r in rows("cum.csv")}
    q, half = {}, {}
    for s in sorted({a for a, _ in cum}):
        prev, pk = dict.fromkeys(KEYS, 0.0), 0
        for k in (1, 2, 3, 4):
            if (s, k) not in cum: continue
            c = cum[s, k]; gap = k - pk
            if gap == 1:
                if c["t_euro"] is None or prev["t_euro"] is None:    # no split in one of the two: whole lines
                    w = lambda z: {"total": z["total"], "t_league": z["t_league"] + (z["t_euro"] or 0), "t_euro": 0.0, "tv_lfp": z["tv_lfp"] + (z["tv_uefa"] or 0), "tv_uefa": 0.0}
                    a, b = w(c), w(prev)
                else: a, b = c, prev
                q[idx(s, k - 1)] = {z: round(a[z] - b[z], 1) for z in KEYS}
            elif gap == 2:
                for j in (k - 1, k - 2): half[idx(s, j)] = (c["total"] - prev["total"]) / 2
            prev, pk = c, k
    if clean:
        for n, a, l in (("2022Q3", 16.5, "tv_lfp"), ("2023Q2", 23.5, "tv_lfp"), ("2024Q1", 26.9, None), ("2024Q2", 50.0, "tv_lfp")):
            q[Qn(n)]["total"] -= a
            if l: q[Qn(n)][l] -= a
    return q, half, {s: c["tv_uefa"] for (s, k), c in cum.items() if k == 4 and c["tv_uefa"] is not None}

# ---------- matches
MT = []
for r in rows("matches.csv"):
    if not r["date"] or not r["result"]: continue
    y, m, d = map(int, r["date"].split("-")); MT.append((y * 4 + (m - 1) // 3, r["date"], r["comp"], r["round"], r["venue"] == "H", r["result"], r["attendance"]))
MT.sort(key=lambda m: m[1])
EUR = ("CL", "EL", "ECL")
lig = lambda i, home: sum(m[0] == i and m[2] == "L1" and (m[4] or not home) for m in MT)
eh = lambda i: sum(m[0] == i and m[2] in EUR and m[4] for m in MT)
def prizes(change=None):
    p = {(int(r["season"]), r["comp"], r["item"]): float(r["eur_m"]) for r in rows("prize.csv")}
    p.update(change or {}); return p
ORDER = ("KPO", "R32", "R16", "QF", "SF", "F")
def money(s, P, smooth=False):
    """prize list applied to one season: {quarter: EUR m}"""
    E = [m for m in MT if m[2] in EUR and sea(m[0]) == s]; out = collections.Counter(); G = [m for m in E if m[3] == "GROUP"]
    if G:
        fee = P[s, G[0][2], "group"]
        if smooth:
            for m in G: out[m[0]] += fee / len(G)
        else: out[G[0][0]] += fee
        for m in G:
            if m[5] == "W": out[m[0]] += P[s, m[2], "win"]
            if m[5] == "D": out[m[0]] += P[s, m[2], "draw"]
    for r in ORDER:
        k = [m for m in E if m[3] == r]
        if k: out[[m for m in E if m[1] < k[0][1]][-1][0]] += P[s, k[0][2], r]
    po = [m for m in E if m[3] == "PO" and m[2] == "CL"]
    if po and (not G or G[0][2] != "CL"): out[po[-1][0]] += P[s, "CL", "PO"]
    return out
def cup(s):
    E = [m for m in MT if m[2] in EUR and sea(m[0]) == s]; G = [m for m in E if m[3] == "GROUP"]
    return G[0][2] if G else E[-1][2] if E else None

class Model:
    def __init__(s, clean=False, prize=None, smooth=False, kmode="same", tn=4, hide=(), lastk=None, halves=True, behind=False):
        s.q, s.half, s.su = build(clean); s.P = prizes(prize); s.smooth = smooth; s.kmode = kmode; s.tn = tn; s.behind = behind
        if not halves: s.half = {}
        for h in hide: s.q.pop(Qn(h), None)
        s.cache = {}
    def L(s, i):
        y = sea(i)
        if y not in s.cache: s.cache[y] = money(y, s.P, s.smooth)
        return s.cache[y][i]
    def eh(s, i): return eh(i) - (s.behind and i == Qn("2018Q4"))       # October 2018: behind closed doors
    def v(s, i): return s.q[i]["total"] if i in s.q else s.half.get(i)
    def k(s, i):
        now = cup(sea(i)) or cup(sea(i) - 1); c = []
        for y in range(sea(i) - 1, 2011, -1):
            if y in s.su:
                l = sum(s.L(idx(y, j)) for j in range(4))
                if l > 0: c.append((cup(y), s.su[y] / l))
        if s.kmode == "one": return 1.0
        if s.kmode == "latest": return c[0][1] if c else 0
        if s.kmode == "mean": return st.mean(x for _, x in c) if c else 0
        return next((x for a, x in c if a == now), c[0][1] if c else 0)
    def T(s, i, n):
        g = []; j = i - 1
        while len(g) < n and j > i - 21:
            if j in s.q and s.eh(j): g.append(j)
            j -= 1
        return sum(s.q[j]["t_euro"] for j in g) / sum(s.eh(j) for j in g) if g else 0
    def steps(s, i, home, l):
        b = s.q[i - 4]; new = name(i) in ("2016Q2", "2016Q3", "2016Q4")
        if new:
            a1 = s.q[i - 1]["t_league"] / lig(i - 1, True) * lig(i, True) - b["t_league"]; a2 = s.T(i, 1) * home - b["t_euro"]
        else:
            a1 = b["t_league"] * (lig(i, True) / lig(i - 4, True) - 1); a2 = max(-b["t_euro"], s.T(i, s.tn) * (home - s.eh(i - 4)))
        return a1, a2, b["tv_lfp"] * (lig(i, False) / lig(i - 4, False) - 1), max(-b["tv_uefa"], s.k(i) * (l - s.L(i - 4)))
    def known(s, i):
        """home European matches and prize money certain on the first day of the quarter"""
        y = sea(i); E = [m for m in MT if m[2] in EUR and sea(m[0]) == y]; G = [m for m in E if m[3] == "GROUP"]; k = (i - 2) % 4
        if not E: return 0, 0.0
        if k == 0:
            if G: return s.eh(i), s.P[y, G[0][2], "group"] + .5 * s.P[y, G[0][2], "win"] * sum(m[0] == i for m in G)
            c = E[0][2]; return s.eh(i - 4), s.P.get((y, c, "group"), 0) + .5 * s.P.get((y, c, "win"), 0)
        if k == 1 and not G: return 0, 0.0
        n = sum(m[0] == i and m[4] for m in G); l = .5 * sum(s.P[y, m[2], "win"] for m in G if m[0] == i)
        for r in ORDER:
            kk = [m for m in E if m[3] == r]
            if kk and [m for m in E if m[1] < kk[0][1]][-1][0] < i: n += sum(m[0] == i and m[4] for m in kk)
        return n, l
    def fc(s, i):
        ya = s.v(i - 4); d = s.steps(i, s.eh(i), s.L(i)); n, l = s.known(i); f = s.steps(i, n, l)
        M = {"MAIN": ya + sum(d), "B1": ya + d[0] + d[1] + d[2], "B2": ya + d[3], "B4": ya + d[0] + d[2] + d[3], "B5": ya + d[0] + d[1] + d[3],
             "B3": ya * (lig(i, True) + s.eh(i)) / (lig(i - 4, True) + s.eh(i - 4))}
        l1, l5, y2, y3 = s.v(i - 1) or ya, s.v(i - 5), s.v(i - 8) or ya, s.v(i - 12)
        R = {"L1": l1, "YA": ya, "HL": (l1 + ya) / 2, "S2": (ya + y2) / 2}; R["S3"] = (ya + y2 + y3) / 3 if y3 else R["S2"]
        R["YAG"] = R["SL"] = ya * l1 / l5 if l5 else ya
        for k in (2, 3, 4, 6, 8):
            g = [x for x in (s.v(i - j) for j in range(1, k + 1)) if x is not None]; a = st.mean(g) if g else ya
            R[f"A{k}"] = a; R[f"H_YA_A{k}"] = (ya + a) / 2; R[f"H_S2_A{k}"] = (R["S2"] + a) / 2
        R["F1"] = ya + d[0] + d[2]; R["F2"] = R["F1"] + f[1]; R["F3"] = R["F2"] + f[3]
        for a in ("F1", "F2", "F3"):
            for b in ("A4", "S2", "L1"): R[f"H_{a}_{b}"] = (R[a] + R[b]) / 2
        return M, R
    def targets(s): return [i for i in sorted(s.q) if i >= Qn("2014Q3") and i - 4 in s.q]
def word(w, n, l8, m, r):
    if n < 12: return "too few"
    if 10 * w >= 7 * n and l8 >= 5 and m < r: return "WORTH BUILDING"
    return "CAUTION" if m <= .9 * r and 2 * w >= n else "SKIP"
RANK = {"SKIP": 0, "too few": 0, "CAUTION": 1, "WORTH BUILDING": 2}
def grade(mod, qs, form="MAIN", drop=(), only=None, extra=False):
    F = {i: mod.fc(i) for i in qs}; act = {i: mod.q[i]["total"] for i in qs}; avg = st.mean(act.values()); res = []
    for w in (lambda i: act[i], lambda i: avg):
        R = {k: {i: F[i][1][k] for i in qs} for k in F[qs[0]][1] if not any(k.startswith(x) or f"_{x}_" in k for x in drop) and (only is None or k in only)}
        if extra:
            ks = sorted(R)
            for a in ks:
                for b in ks:
                    if a < b: R[f"({a}+{b})/2"] = {i: (R[a][i] + R[b][i]) / 2 for i in qs}
        ms = lambda x: 100 * st.mean(abs(x[i] - act[i]) / w(i) for i in qs); order = sorted(R, key=lambda k: ms(R[k]))
        if len(order) > 1 and not extra: R["TOP2"] = {i: (R[order[0]][i] + R[order[1]][i]) / 2 for i in qs}
        h = min(R, key=lambda k: ms(R[k])); X = {i: F[i][0][form] for i in qs}
        win = [abs(X[i] - act[i]) < abs(R[h][i] - act[i]) - 1e-9 for i in qs]
        res.append(dict(m=ms(X), h=h, r=ms(R[h]), w=sum(win), n=len(qs), l8=sum(win[-8:]), word=word(sum(win), len(qs), sum(win[-8:]), ms(X), ms(R[h])), ya=ms(R["YA"]) if "YA" in R else None))
    return res
def line(t, g):
    low = min((x["word"] for x in g), key=lambda z: RANK[z])
    print(f"{t:66s} " + " | ".join(f"{x['m']:.1f} v {x['r']:.1f} ({x['h']}) won {x['w']}/{x['n']}, last 8 {x['l8']}" for x in g) + f" | {low}"); return low
free = lambda qs: [i for i in qs if not 2020 <= i // 4 <= 2023]
if __name__ == "__main__":
    P0, C0 = Model(), Model(clean=True); ALL = P0.targets(); CQ = free(ALL)
    print("0. quarters built from cum.csv against lines.csv")
    L = {Qn(r["q"]): r for r in rows("lines.csv")}; bad = [(name(i), k) for i in L for k in KEYS if abs(float(L[i][k]) - P0.q[i][k]) > .051]
    print("  quarters:", len(L), len(P0.q), "| differences:", bad, "| targets", len(ALL), "counted", len(CQ), name(CQ[0]), "to", name(CQ[-1]))
    print("\n1. the score (share of the quarter itself | share of the average quarter)")
    words = [line("as printed", grade(P0, CQ)), line("one-offs out", grade(C0, CQ))]
    line("as printed, 2020 to 2023 apart", grade(P0, [i for i in ALL if i not in CQ]))
    for t, m in (("as printed", P0), ("one-offs out", C0)):
        g = grade(m, CQ, only=("YA",)); line(f"{t}, against year ago only", g)
        line(f"{t}, rivals without the free fixture steps", grade(m, CQ, drop=("F1", "F2", "F3")))
        for b in ("B1", "B2", "B3", "B4", "B5"): line(f"   shorter form {b}, {t} (grade B)", grade(m, CQ, form=b))
        line(f"{t}, any half-and-half of two named rivals allowed (after the fact)", grade(m, CQ, extra=True))
    n3 = [i for i in CQ if abs(P0.fc(i)[0]["MAIN"] - P0.fc(i)[1]["F3"]) > 1e-9]; print("  counted quarters where ours differs from F3:", len(n3), [name(i) for i in n3])
    for t, m in (("as printed", P0), ("one-offs out", C0)): line(f"those {len(n3)} quarters, {t}", grade(m, n3))
    print("\n2. leave one quarter out: words found"); 
    for t, m in (("as printed", P0), ("one-offs out", C0)):
        c = collections.Counter(min((x["word"] for x in grade(m, [i for i in CQ if i != j])), key=lambda z: RANK[z]) for j in CQ); print("  ", t, dict(c))
    print("\n3. neighbours (cannot raise the verdict)")
    V = {"k = latest season of any competition": dict(kmode="latest"), "k = average of all earlier seasons": dict(kmode="mean"), "k = 1 (list alone)": dict(kmode="one"),
         "group fee spread over the group matches": dict(smooth=True), "takings per European match: latest 1": dict(tn=1), "latest 2": dict(tn=2), "latest 8": dict(tn=8),
         "October 2018 match behind closed doors not counted": dict(behind=True), "half-years not split (left out of averages)": dict(halves=False),
         "2015/16 entry fee 12.0 instead of 12.7": dict(prize={(2015, "CL", "group"): 12.0}),
         "2013/14 list about half of the stand-in": dict(prize={(2013, "EL", a): b for a, b in (("group", 1.3), ("win", .2), ("draw", .1), ("R32", .2), ("R16", .35), ("QF", .45))} | {(2013, "CL", "PO"): 2.1})}
    for t, a in V.items():
        for c in (False, True): words.append(line(t + (", one-offs out" if c else ""), grade(Model(clean=c, **a), CQ)))
    S = {"without the brand-licence and CVC quarters and the year after": [i for i in CQ if name(i) not in ("2024Q1", "2024Q2", "2025Q1", "2025Q2")],
         "without July to September 2018": [i for i in CQ if name(i) != "2018Q3"], "without 2016": [i for i in CQ if i // 4 != 2016],
         "from 2016Q3": [i for i in CQ if i >= Qn("2016Q3")], "all 23 with 2020 to 2023": ALL}
    fp = {(r["season"], r["months"]): r["first_print"] == "yes" for r in rows("cum.csv")}
    def first(i): s, k = sea(i), (i - 2) % 4 + 1; return fp[str(s), str(3 * k)] and (k == 1 or fp[str(s), str(3 * k - 3)])
    S["only targets whose figures are first prints"] = [i for i in CQ if first(i)]
    for t, qs in S.items():
        for c, m in ((False, P0), (True, C0)): words.append(line(t + (", one-offs out" if c else ""), grade(m, qs)))
    print("\n4. the frozen demand (all eight quarters before on file), which the amendment dropped")
    st8 = [i for i in CQ if all(i - j in P0.q for j in range(1, 9))]; st8h = [i for i in CQ if all(P0.v(i - j) is not None for j in range(1, 9))]
    print("  quarters that meet it strictly:", len(st8), "| counting halves of half-years as on file:", len(st8h))
    if len(st8h): line("  those (halves allowed), as printed", grade(P0, st8h)); line("  those (halves allowed), one-offs out", grade(C0, st8h))
    if len(st8): line("  strict, as printed", grade(P0, st8)); line("  strict, one-offs out", grade(C0, st8))
    print("\n5. could the missing quarters change the word? Every added quarter won, our miss there 0, the rival's miss as on average")
    for t, m in (("as printed", P0), ("one-offs out", C0)):
        for x in range(0, 9):
            r = [(g["m"] * g["n"] / (g["n"] + x), g["r"], g["w"] + x, g["n"] + x) for g in grade(m, CQ)]; print("  ", t, "added", x, "|", "; ".join(f"{a:.1f} v {b:.1f}, {w}/{n}: {word(w, n, 5, a, b)}" for a, b, w, n in r))
    print("\n6. matches per quarter (league home, league all, European home), for the check against the notices")
    print("  " + "; ".join(f"{name(i)} {lig(i, True)},{lig(i, False)},{eh(i)}" for i in range(Qn("2013Q3"), Qn("2026Q3"))))
    print("\n7. half-years (July to December) whose quarters are missing, forecast whole: ours, F3, year ago, reported")
    cy = {(2019, c, k): v for (y, c, k), v in prizes().items() if y == 2018}      # 2018 to 2021 is one prize cycle
    h = Model(prize=cy | {(2014, "CL", "group"): 0}); cum = {(int(r["season"]), int(r["months"])): {k: num(r[k]) for k in KEYS} for r in rows("cum.csv")}
    for s in (2014, 2015, 2019):
        a, b = idx(s, 0), idx(s, 1); c, p = cum[s, 6], cum[s - 1, 6]; sm = lambda f, d=0: f(a - d) + f(b - d)
        base = p["total"] + p["t_league"] * (sm(lambda i: lig(i, True)) / sm(lambda i: lig(i, True), 4) - 1) + p["tv_lfp"] * (sm(lambda i: lig(i, False)) / sm(lambda i: lig(i, False), 4) - 1)
        eur = lambda n, l: max(-p["t_euro"], p["t_euro"] / max(1, sm(h.eh, 4)) * (n - sm(h.eh, 4))) + max(-p["tv_uefa"], h.k(a) * (l - sm(h.L, 4)))
        E = [m for m in MT if m[2] in EUR and sea(m[0]) == s]; G = [m for m in E if m[3] == "GROUP"]; e = G[0][2] if G else "EL"
        n0, l0 = (sm(h.eh), h.P[s, e, "group"] + 3 * h.P[s, e, "win"]) if G else (sm(h.eh, 4), h.P[s, e, "group"] + 3 * h.P[s, e, "win"])
        print(f"   July to December {s}: {base + eur(sm(h.eh), sm(h.L)):.1f}, {base + eur(n0, l0):.1f}, {p['total']:.1f}, {c['total']:.1f}")
    print("\n8. April to June 2024 with the first total of July 2024 (368.3 less 104.7 = 263.6, not 264.1)")
    for t, c in (("as printed", False), ("one-offs out", True)):
        m = Model(clean=c); m.q[Qn("2024Q2")]["total"] -= .5; words.append(line(t, grade(m, CQ)))
    print("\nhighest word found in the views and neighbours:", max(words, key=lambda z: RANK[z]))
