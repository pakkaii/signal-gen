"""review.py: independent rebuild from frozen_choices.json, margins.csv and the local Bank of Japan table. Shares no code with score.py."""
import csv, math, random, statistics as st
from pathlib import Path
F = Path(__file__).parent
CODE = [(2007*12+9, "PRCG_130075046"), (2012*12+4, "PRCG_1500850041"), (2016*12+11, "PRCG10_2500850003"),
        (2022*12+3, "PRCG15_2500850005"), (10**9, "PRCG20_2500850005")]          # last month (counted from year 0) each base was printed
idx = {}
with open(F / "data/boj/import_all.csv", encoding="utf-8-sig") as fh:
    for r in csv.reader(fh):
        if len(r) == 8 and r[0].startswith("PRCG") and r[6].isdigit() and r[7] not in ("", "null"):
            idx[r[0], int(r[6][:4])*12 + int(r[6][4:]) - 1] = float(r[7])
T = lambda ym: ym//100*12 + ym % 100 - 1
def dlog(t, k, table=None):
    """100 x log change of the three-month mean, k quarters before the quarter ending in month t, in the base in print at t"""
    table = table or idx
    c = next(code for last, code in CODE if t <= last)
    m = [table.get((c, t - 3*k - j)) for j in range(6)]
    return None if None in m else 100*math.log(sum(m[:3])/sum(m[3:]))
Q = {}
for r in csv.DictReader(open(F / "margins.csv", encoding="utf-8")):
    g = float(r["margin"]) if r["margin"] else 100*float(r["gross_profit"])/float(r["revenue"])
    Q[r["company"], T(int(r["period_end"]))] = (g, r["release_date"], int(r["period_end"]))
OUT = T(201412)

def run(co, floor=True, pooled=False, sig=None, quarters=None, table=None, lags=(1, 2), maxtrain=None):
    q = quarters or Q
    ch = {}
    for (c, t), (g, rel, ym) in q.items():
        if (c, t-3) in q:
            v = [dlog(t, k, table) for k in range(5)]
            ch[c, t] = dict(dy=g - q[c, t-3][0], rel=rel, v=v, x=None if any(v[k] is None for k in lags) else sum(v[k] for k in lags)/len(lags))
    res = []
    for (c, t), z in sorted(ch.items(), key=lambda a: a[0][1]):
        if c != co or z["x"] is None: continue
        L = lambda n: q[co, t-3*n][0] if (co, t-3*n) in q else None
        day = q[co, t-3][1]                                                  # last results: everything in the fit is out by then
        tr = [w for (cc, s), w in ch.items() if w["rel"] <= day and (cc, s) != ("lenovo", OUT) and (pooled or (cc == co and s < t))]
        fit = [w for w in tr if w["x"] is not None]
        if len(fit) < 12: continue
        slope = sum(w["x"]*w["dy"] for w in fit)/sum(w["x"]**2 for w in fit)  # needs to be negative
        s = min(0, slope) if floor else slope
        best = []
        for k in range(4):
            f = [w for w in tr if w["v"][k] is not None]
            if len(f) < 12 or z["v"][k] is None: continue
            a = sum(w["v"][k]*w["dy"] for w in f)/sum(w["v"][k]**2 for w in f)
            best.append((sum((w["dy"]-a*w["v"][k])**2 for w in f)/len(f), k, a))
        o = dict(t=t, ym=q[co, t][2], g=q[co, t][0], slope=slope, x=z["x"], v=z["v"], main=L(1)+s*z["x"], last_quarter=L(1))
        o["year_ago"] = L(4)
        o["average_four"] = sum(L(i) for i in (1, 2, 3, 4))/4 if all(L(i) is not None for i in (1, 2, 3, 4)) else None
        o["last_plus_change"] = 2*L(1)-L(2) if L(2) is not None else None
        o["seasonal_step"] = L(1)+L(4)-L(5) if L(4) is not None and L(5) is not None else None
        o["plain_memory"] = L(1)+min(best)[2]*z["v"][min(best)[1]] if best else None
        for n in (2, 3, 6, 8):
            o[f"average_{n}"] = sum(L(i) for i in range(1, n+1))/n if all(L(i) is not None for i in range(1, n+1)) else None
        o["half_way"] = (L(1)+o["average_four"])/2 if o["average_four"] is not None else None
        prev = [q[co, u][0] for u in range(t-3, t-600, -3) if (co, u) in q][::-1]
        e = prev[0]
        for p in prev[1:]: e = .5*e + .5*p
        o["smoothed"] = e
        # season: last quarter + mean change into this calendar quarter so far (at least 3 earlier years)
        se = [w["dy"] for (cc, u), w in ch.items() if cc == co and u < t and (t-u) % 12 == 0 and (cc, u) != ("lenovo", OUT)]
        o["season_mean"] = L(1)+sum(se)/len(se) if len(se) >= 3 else None
        res.append(o)
    return res
RV = ["last_quarter", "year_ago", "average_four", "last_plus_change", "seasonal_step", "plain_memory"]
FIRST = dict(lenovo=T(200903), hp=T(201701), xiaomi=T(201903))
def cnt(res, co): return [o for o in res if o["t"] >= FIRST[co] and not 2020 <= o["ym"]//100 <= 2023 and not (co == "lenovo" and o["t"] == OUT) and all(o[k] is not None for k in RV)]
miss = lambda z, k: sum(abs(o[k]-o["g"]) for o in z)/len(z)
won = lambda z, k, h: sum(abs(o[k]-o["g"]) < abs(o[h]-o["g"])-1e-9 for o in z)
def word(z, k="main", rv=RV):
    h = min(rv, key=lambda r: miss(z, r)); m, mh, w = miss(z, k), miss(z, h), won(z, k, h)
    if len(z) < 12: v = "too few"
    elif w >= .7*len(z) and won(z[-8:], k, h) >= 5 and m < mh: v = "worth building"
    elif m <= .9*mh and w >= .5*len(z): v = "build with caution"
    else: v = "skip"
    return v, h, m, mh, w
def show(name, z, k="main", rv=RV):
    v, h, m, mh, w = word(z, k, rv); print(f"{name}: {len(z)} quarters, miss {m:.3f} against {mh:.3f} ({h}), won {w}, last 8 won {won(z[-8:], k, h)} -> {v}")

if __name__ == "__main__":
    full = run("lenovo"); z = cnt(full, "lenovo")
    print("1. REBUILD"); show("Lenovo", z)
    show("Lenovo from 2015", [o for o in z if o["ym"] >= 201501]); show("Lenovo 2024 on", [o for o in z if o["ym"] >= 202401])
    print("   rivals:", {k: (round(miss(z, k), 3), won(z, "main", k)) for k in RV})
    zero = [o for o in z if o["slope"] >= 0]; print(f"   slope zero in {len(zero)}; other quarters:", [(o["ym"], round(o["slope"], 4)) for o in z if o["slope"] < 0])
    for c in ("hp", "xiaomi"): show(c + " (shared slope)", cnt(run(c, pooled=True), c)); show(c + " last 8", cnt(run(c, pooled=True), c)[-8:])
    print("\n2. SLOPE LEFT FREE (after the score; cannot improve the verdict)")
    fr = cnt(run("lenovo", floor=False), "lenovo"); show("Lenovo", fr); show("Lenovo from 2015", [o for o in fr if o["ym"] >= 201501])
    for c in ("hp", "xiaomi"): show(c, cnt(run(c, pooled=True, floor=False), c))
    print("   ties left:", sum(abs(o["main"]-o["last_quarter"]) < 1e-9 for o in fr))
    print("\n3. ONLY AFTER A LARGE MEMORY MOVE (|average log change one and two quarters back|)")
    for cut in (5, 7.5, 10, 15, 20):
        for nm, s in (("floor", z), ("free", fr)):
            a = [o for o in s if abs(o["x"]) >= cut]
            if a: show(f"  move >= {cut}, {nm}", a)
        a = [o for o in z if abs(o["x"]) >= cut]
        up = [o for o in a if o["x"] > 0]; dn = [o for o in a if o["x"] < 0]
        print(f"     margin fell after {sum(o['g'] < o['last_quarter'] for o in up)} of {len(up)} rises; rose after {sum(o['g'] > o['last_quarter'] for o in dn)} of {len(dn)} falls")
    print("\n4. BEST CASE: one slope fitted with hindsight on the counted quarters themselves")
    for nm, s in (("all counted", z), ("move >= 10", [o for o in z if abs(o["x"]) >= 10])):
        b = min((miss([dict(o, main=o["last_quarter"]+a/1000*o["x"]) for o in s], "main"), a/1000) for a in range(-200, 1))
        print(f"   {nm} ({len(s)}): best slope {b[1]:+.3f}, miss {b[0]:.3f} against {miss(s, 'last_quarter'):.3f}, {100*(1-b[0]/miss(s, 'last_quarter')):.1f}% smaller (10% needed)")
    print("\n5. NEIGHBOURS (post-freeze)")
    for lg in ((0,), (1,), (2,), (3,), (0, 1), (2, 3), (1, 2, 3), (0, 1, 2, 3)):
        show(f"   lags {lg}, floor", cnt(run("lenovo", lags=lg), "lenovo")); show(f"   lags {lg}, free", cnt(run("lenovo", lags=lg, floor=False), "lenovo"))
    print("\n6. LEAVE ONE OUT")
    for nm, s in (("floor", z), ("free", fr)): print("  ", nm, {w: sum(word(s[:i]+s[i+1:])[0] == w for i in range(len(s))) for w in {word(s[:i]+s[i+1:])[0] for i in range(len(s))}})
    print("\n7. RIVALS NOBODY NAMED")
    for c, s in (("lenovo", z), ("hp", cnt(run("hp", pooled=True), "hp")), ("xiaomi", cnt(run("xiaomi", pooled=True), "xiaomi"))):
        print(f"   {c}: named best {word(s)[3]:.3f};", "; ".join(f"{k} {miss([o for o in s if o[k] is not None], k):.3f}/{len([o for o in s if o[k] is not None])}" for k in ("average_2", "average_3", "average_6", "average_8", "half_way", "smoothed", "season_mean")))
    print("\n8. PRICE INDEX AS PRINTED AT THE TIME (no first prints exist): last month understated or overstated, and noise that grows for the newest months")
    for bias in (-.10, -.05, .05, .10):
        # the newest quarter seen on the forecast day (d(1)) is off by `bias` in log terms; d(2) is off by half that
        s = [dict(o, main=o["last_quarter"]+min(0, o["slope"])*(o["x"]+100*bias*.75)) for o in z]; show(f"   newest price changes off by {bias:+.0%}", s)
    print("\n9. FIGURES AGAINST FIRST-PRINTED ANNOUNCEMENTS (US$ million; opened by the reviewer through Quartr)")
    P = {}
    for r in csv.DictReader(open(F / "margins.csv", encoding="utf-8")):
        if r["company"] == "lenovo": P[int(r["period_end"])] = (float(r["revenue"]), float(r["gross_profit"]))
    one = {201503: (11334, 1779), 201603: (9133, 1518), 201606: (10056, 1534), 201612: (12169, 1595), 201712: (12939, 1751), 201803: (10638, 1544),
           201903: (11710, 1895), 202312: (15721, 2601), 202403: (13833, 2428), 202412: (18796, 2959), 202503: (16984, 2783), 202509: (20452, 3147),
           202512: (22204, 3349), 202603: (21588, 3539), 202609: (30238, 4841), 201012: (5808.331, 648.387), 201112: (8371.858, 954.160),
           201212: (9358.746, 1101.275), 201306: (8787.098, 1191.391), 201312: (10788.605, 1363.120)}
    gap = {e: (P[e][0]-a, P[e][1]-b, 100*P[e][1]/P[e][0]-100*b/a) for e, (a, b) in one.items()}
    print(f"   {len(one)} quarters read (15 in their own first announcement, 5 of those as search extracts of its page 1; 201112, 201503, 201612, 201803 and 202509 in the comparison column a year later); largest gap in margin {max(abs(v[2]) for v in gap.values()):.3f} points; revenue off by more than 0.6:", [e for e, v in gap.items() if abs(v[0]) > .6])
    sums = {"Apr-Dec 2010": ((201006, 201009, 201012), 16714.986, 1764.369), "Apr-Dec 2011": ((201106, 201109, 201112), 22078.160, 2640.489),
            "Apr-Dec 2012": ((201206, 201209, 201212), 26041.043, 3110.438), "Apr-Dec 2013": ((201306, 201309, 201312), 29349.436, 3819.135),
            "Apr-Dec 2016": ((201606, 201609, 201612), 33456, 4737), "Apr-Dec 2017": ((201706, 201709, 201712), 34712, 4728),
            "year to Mar 2015": ((201406, 201409, 201412, 201503), 46296, 6682),
            "year to Mar 2016": ((201506, 201509, 201512, 201603), 44912, 6624), "year to Mar 2018": ((201706, 201709, 201712, 201803), 45350, 6272),
            "year to Mar 2019": ((201806, 201809, 201812, 201903), 51038, 7371), "year to Mar 2024": ((202306, 202309, 202312, 202403), 56864, 9803),
            "year to Mar 2025": ((202406, 202409, 202412, 202503), 69077, 11098), "year to Mar 2026": ((202506, 202509, 202512, 202603), 83075, 12809),
            "Apr-Sep 2026": ((202606, 202609), 57180, 9293)}
    for k, (e, a, b) in sums.items(): print(f"   {k}: quarters add to revenue {sum(P[x][0] for x in e)-a:+.2f}, gross profit {sum(P[x][1] for x in e)-b:+.2f} against the printed total")
    print("   Reprinted later on a new cost split: " + "; ".join(f"{e} first {100*P[e][1]/P[e][0]:.2f}%, reprinted {100*b/a:.2f}%" for e, (a, b) in {200912: (4759.414, 530.451), 201206: (8009.696, 1046.300), 201212: (9358.746, 1189.338)}.items()))
    a = 100*1189.338/9358.746 - 100*1101.275/9358.746
    print("\n10. SCORE WITH THE JUNE 2013 BREAK HANDLED")
    show("   June 2013 left out of the count", [o for o in z if o["ym"] != 201306]); show("   same, slope free", [o for o in fr if o["ym"] != 201306])
    q2 = {k: ((g + (a if k[0] == "lenovo" and k[1] < T(201306) else 0)), r, y) for k, (g, r, y) in Q.items()}
    show(f"   every quarter before June 2013 raised by {a:.2f} points", cnt(run("lenovo", quarters=q2), "lenovo"))
    print("\n11. BASE YEAR IN PRINT ON THE FORECAST DAY (the frozen rule uses the base of the quarter's last month, not yet out for June 2012)")
    keep = CODE[:]; CODE[:] = [(l+3, c) for l, c in keep]; show("   base of three months earlier", cnt(run("lenovo"), "lenovo")); CODE[:] = keep
    print("\n12. HARDER RIVALS, WHOLE RULE (chosen after the score; can only lower a verdict)")
    for k in ("half_way", "smoothed", "season_mean"): show("   " + k, z, rv=[k]); show("     slope free", fr, rv=[k])
    print("\n13. THE HINT AT HP AND XIAOMI AS A REAL FORECAST (seen after the score; does not count): year-ago margin + slope x memory rise over the four quarters ending one quarter back")
    for c in ("lenovo", "hp", "xiaomi"):
        ann = {}
        for (cc, t), (g, rel, ym) in Q.items():
            v = [dlog(t, k) for k in range(1, 5)]
            if (cc, t-12) in Q and None not in v: ann[cc, t] = (sum(v), g-Q[cc, t-12][0], rel)
        for nm, pool in (("own slope", False), ("shared slope", True)):
            s = []
            for o in cnt(run(c, pooled=c != "lenovo"), c):
                f = [w for (cc, u), w in ann.items() if (pool or cc == c) and w[2] <= Q[c, o["t"]-3][1]]
                if len(f) >= 12 and (c, o["t"]) in ann:
                    b = min(0, sum(w[0]*w[1] for w in f)/sum(w[0]**2 for w in f)); s.append(dict(o, main=o["year_ago"]+b*ann[c, o["t"]][0]))
            if s: show(f"   {c}, {nm}", s)
    print("\n14. HP AND XIAOMI INPUTS")
    import json, re
    H = {}
    for n in ("Revenues", "CostOfRevenue"):
        for u in json.load(open(F / f"data/hp/{n}.json"))["units"]["USD"]:
            if u.get("start"):
                m = round((T(int(u["end"][:4]+u["end"][5:7])) - T(int(u["start"][:4]+u["start"][5:7])) + 1)/3) ; H.setdefault((n, u["end"][:7].replace("-", ""), u["start"]), []).append((u["filed"], u["val"]))
    ok = bad = 0
    for (c, t), (g, rel, ym) in Q.items():
        if c != "hp" or ym % 100 == 10: continue
        a = [min(v) for (n, e, s), v in H.items() if n == "Revenues" and e == str(ym) and T(int(s[:4]+s[5:7])) >= t-3]
        b = [min(v) for (n, e, s), v in H.items() if n == "CostOfRevenue" and e == str(ym) and T(int(s[:4]+s[5:7])) >= t-3]
        g2 = 100*(1-min(b)[1]/min(a)[1]); ok += abs(g2-g) < .005; bad += abs(g2-g) >= .005
    print(f"   HP: {ok} single quarters rebuilt from the filing service, {bad} differ")
    txt = " ".join(re.sub(r"<[^>]+>|\s+", " ", h["text"] or "") for h in json.load(open(F / "data/quartr/xiaomi_search1.json", encoding="utf-8"))["hits"])
    txt = re.sub(r"\s+", " ", txt); W = {3: "first", 6: "second", 9: "third", 12: "fourth"}; n = m = 0
    for (c, t), (g, rel, ym) in sorted(Q.items(), key=lambda i: i[0][1]):
        if c != "xiaomi": continue
        f = set(re.findall(r"smartphones?\W+segment \w+ from [\d.]+ ?% in the \w+ quarter of \d{4} to ([\d.]+) ?% in the " + f"{W[ym % 100]} quarter of {ym//100}", txt))
        if f: n += 1; m += f"{g:.1f}" in f
    print(f"   Xiaomi: {n} quarters found again in the saved report passages, {m} agree")
