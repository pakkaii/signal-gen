"""Scorer for Bonava. Rules: frozen_choices.json. Reads data/inputs.json (private tables, made by make_inputs.py).
Prints reported revenue, forecasts and scores only. Run: python -I -X utf8 score.py > out_first.txt"""
import json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
I = json.load(open(H / "data" / "inputs.json", encoding="utf8"))
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
ALL = list(range(qi("2016Q3"), qi("2019Q4") + 1)) + list(range(qi("2024Q1"), qi("2026Q3") + 1))
COUNT = [q for q in ALL if qs(q) in I["calendar"]]         # amendment: only quarters whose calendar of the quarter before is at hand
SEEN = set(range(qi("2019Q1"), qi("2019Q4") + 1)) | set(range(qi("2024Q1"), qi("2025Q1") + 1))
ACT = {qi(k): float(v) for k, v in I["actual"].items()}
AVG = (3, 4, 6, 8)

def table(name, q):
    """series as in print on the forecast day of q: {quarter index: value}, only quarters before q"""
    era = "old" if q < qi("2020Q1") else "new"
    return {qi(k): float(v) for k, v in I[name][era].items() if v is not None and qi(k) < q}
def rat(a, b): return a / b if a is not None and b else None
def mul(*x):
    p = 1.0
    for v in x:
        if v is None: return None
        p *= v
    return p
def mix(a, b): return None if a is None or b is None else (a + b) / 2

def value(q, kind, c):
    """revenue per home of country c in the last four quarters in print; kind 'cons' or 'inv'"""
    T = I["country"][I["scheme"][qs(q)]]                   # {country: {quarter: {sales, homes, sales_cons, homes_cons, sales_inv, homes_inv, inv_prod}}}
    if c in I["alias"] and c not in T: c = I["alias"][c]
    ks = sorted({k for d in T.values() for k in d if qi(k) < q}, key=qi)[-4:]
    s = lambda cc, f: sum((T[cc][k].get(f) or 0) for k in ks if k in T[cc])
    has = c in T and all(T[c][k].get("sales_cons") is not None for k in ks if k in T[c])
    if c in T:
        if has and s(c, "homes_" + kind) >= 20: return s(c, "sales_" + kind) / s(c, "homes_" + kind)
        if s(c, "homes") >= 20: return s(c, "sales") / s(c, "homes")
    return sum(s(cc, "sales") for cc in T) / sum(s(cc, "homes") for cc in T)

def group_value(q, m=4):
    R, N = table("revenue", q), table("homes", q)
    ks = [q - i for i in range(1, m + 1)]
    return rat(sum(R[k] for k in ks), sum(N[k] for k in ks)) if all(k in R and k in N for k in ks) else None

def X(q, sold=1, country=1, unsold=0.0, older=False):
    """value of the bar for quarter q. sold=0: all homes due count. country=0: one revenue per home for all"""
    c = I["calendar"].get(qs(q)) or (I["older_calendar"].get(qs(q)) if older else None)
    if not c: return None
    tot = 0.0
    alln = sum(c["cons"].values()) + sum(c["inv"].values())
    for kind in ("cons", "inv"):
        n = sum(c[kind].values())
        if not n: continue
        sh = min(1.0, c["sold_" + kind] / n) if c.get("sold_" + kind) is not None else min(1.0, c["sold_all"] / alln)
        sh = sh + unsold * (1 - sh) if sold else 1.0
        for cc, h in c[kind].items():
            if not h: continue
            if not country: v = group_value(q)
            elif cc == "ALL":
                w = c["inv_weights"]
                v = sum(w[k] * value(q, "inv", k) for k in w) / sum(w.values())
            else: v = value(q, kind, cc)
            tot += sh * h * v
    return tot

def past(q, m=4):
    """amendment: the last m quarters that have a calendar, at most eight quarters back"""
    R = table("revenue", q)
    return [q - i for i in range(1, 9) if q - i in R and qs(q - i) in I["calendar"]][:m]
def k(q, m=4, **kw):
    R = table("revenue", q)
    back = [q - 4] if m == "year" else past(q, m)
    got = [(R[p], X(p, **kw)) for p in back if p in R and X(p, **kw)]
    if not got: return 1.0
    miss = (1 if m == "year" else m) - len(got)
    a = sum(x for _, x in got) / len(got)
    return (sum(r for r, _ in got) + miss * a) / (sum(x for _, x in got) + miss * a)

def due(q, older=False):
    c = I["calendar"].get(qs(q)) or (I["older_calendar"].get(qs(q)) if older else None)
    return sum(c["cons"].values()) + sum(c["inv"].values()) if c else None

def forecasts(q, older=False):
    R, N = table("revenue", q), table("homes", q)
    r = lambda i: R.get(q - i)
    av = lambda ks: st.mean([R[q - i] for i in ks]) if all(q - i in R for i in ks) else None
    A = {m: av(range(1, m + 1)) for m in AVG}
    ya, same2, g = r(4), av((4, 8)), rat(r(1), r(5))
    out = {"ours": X(q, older=older) * k(q)}
    s = {"last quarter": r(1), "year ago": ya, "half last, half year ago": mix(r(1), ya), "year ago x latest growth": mul(ya, g),
         "year ago x half latest growth": mul(ya, 1 + (g - 1) / 2) if g else None,
         "year ago x growth of last 4": mul(ya, rat(A[4], av(range(5, 9)))),
         "year ago + latest change": ya + r(1) - r(5) if None not in (ya, r(1), r(5)) else None, "same quarter, last 2 years": same2}
    for m in AVG:
        s[f"average of {m}"] = A[m]
        s[f"half year ago, half average of {m}"] = mix(ya, A[m])
        s[f"half same-2-years, half average of {m}"] = mix(same2, A[m])
    P, M = table("sold_in_production", q), table("order_book", q)
    for nm, use_money in (("order book", 1), ("sold homes in production", 0)):
        def bk(a, b):                                       # growth between two ends, on one basis
            if use_money and a in M and b in M: return rat(M[a], M[b])
            return rat(P.get(a), P.get(b))
        gb = bk(q - 1, q - 5)
        s[f"year ago x {nm} growth"] = mul(ya, gb)
        s[f"year ago x half {nm} growth"] = mul(ya, 1 + (gb - 1) / 2) if gb else None
        def conv(pairs):
            for D in ([M] if use_money else []) + [P]:
                if q - 1 in D and all(p - 1 in D and p in R for p in pairs):
                    return D[q - 1] * sum(R[p] for p in pairs) / sum(D[p - 1] for p in pairs)
        s[f"{nm} x conversion of last 4"] = conv([q - 1, q - 2, q - 3, q - 4])
        s[f"{nm} x conversion of same quarter, 2 years"] = conv([q - 4, q - 8])
        for m in AVG: s[f"half year ago x {nm} growth, half average of {m}"] = mix(mul(ya, gb), A[m])
    S, O = table("starts", q), table("homes_sold", q)
    v4 = group_value(q)
    ks = [q - i for i in (4, 5, 6, 7)]
    s["homes started 4 to 7 quarters earlier"] = sum(S[x] for x in ks) / 4 * v4 if v4 and all(x in S for x in ks) else None
    a, b = [q - i for i in range(1, 5)], [q - i for i in range(5, 9)]
    s["year ago x growth in homes sold"] = mul(ya, rat(sum(O[x] for x in a), sum(O[x] for x in b))) if all(x in O for x in a + b) else None
    G = [x for x in I["outlook"] if qi(x["in_report"]) < q and x["year"] == q // 4]
    for nm in ("even", "like last year"):
        est = None
        if G:
            x = max(G, key=lambda z: qi(z["in_report"]))
            y0 = q // 4 * 4
            ly = [R.get(y0 - 4 + i) for i in range(4)]
            done = sum(R[y0 + i] for i in range(q % 4))
            if None not in ly:
                rem = max(sum(ly) * (1 + x["growth"]) - done, 0)
                est = rem / (4 - q % 4) if nm == "even" else rem * ly[q % 4] / sum(ly[q % 4:])
        for fb, val in (("year ago", ya), ("average of 4", A[4]), ("same quarter, 2 years", same2)):
            s[f"yearly outlook ({nm}), else {fb}"] = est if est is not None else val
    h, r1, r8 = due(q, older), rat(r(1), N.get(q - 1)), group_value(q, 8)
    c = {"homes due x revenue per home (4)": mul(h, v4), "homes due x revenue per home (8)": mul(h, r8), "homes due x revenue per home (last)": mul(h, r1),
         "homes due x revenue per home (year ago)": mul(h, rat(ya, N.get(q - 4))), "year ago x growth in homes due": mul(ya, rat(h, due(q - 4))),
         "half homes due, half year ago": mix(mul(h, v4), ya)}
    for m in AVG: c[f"half homes due, half average of {m}"] = mix(mul(h, v4), A[m])
    b_ = {}
    for so in (1, 0):
        for co in (1, 0):
            for sl in (1, 0):
                if so + co + sl in (0, 3): continue
                nm = " + ".join(n for n, f in (("sold share", so), ("country", co), ("slippage", sl)) if f)
                b_["only " + nm] = X(q, sold=so, country=co, older=older) * (k(q, sold=so, country=co) if sl else 1)
    pr = [(R[p], due(p)) for p in past(q)]
    b_["homes due x last revenues / last homes due"] = h * sum(x for x, _ in pr) / sum(y for _, y in pr) if pr else None
    fb = mix(ya, A[4])
    out["A"], out["C"], out["B"] = ({a: (v if v is not None else fb) for a, v in d.items()} for d in (s, c, b_))
    out["gaps"] = [a for d in (s, c, b_) for a, v in d.items() if v is None]
    out["side"] = {"slippage from last 2": X(q, older=older) * k(q, 2), "slippage from same quarter a year ago": X(q, older=older) * k(q, "year"),
                   "unsold homes counted half": X(q, unsold=.5, older=older) * k(q, unsold=.5)}
    return out

F = {q: forecasts(q, older=q not in COUNT) for q in ALL}
def misses(ks, get, how):
    base = st.mean(ACT[q] for q in ks)
    return [abs(get(F[q]) - ACT[q]) / (base if how == 1 else ACT[q]) * 100 for q in ks]
def word(n, w, l8, mo, mr, seen8=False):
    if n < 12: return "too few"
    if w / n >= .7 and l8 >= 5 and mo < mr:
        flip = (w - 1) / n >= .7 and l8 - 1 >= 5
        return "worth building" if flip and not seen8 else "build with caution (one flipped win, or seen, holds it down)"
    return "build with caution" if mo <= .9 * mr and w / n >= .5 else "skip"
def grade(title, ks, groups, show=6, mine=lambda f: f["ours"]):
    names = [(g, a) for g in groups for a in F[ks[0]][g]]
    print(f"\n{title}: {len(ks)} quarters, {len(names)} rivals")
    words = []
    for how in (1, 2):
        o = misses(ks, mine, how)
        L = sorted((st.mean(misses(ks, lambda f, g=g, a=a: f[g][a], how)), a, g) for g, a in names)
        m, a, g = L[0]
        e = misses(ks, lambda f: f[g][a], how)
        win = [x < y for x, y in zip(o, e)]
        w = word(len(ks), sum(win), sum(win[-8:]), st.mean(o), m, all(q in SEEN for q in ks[-8:]))
        words.append(w)
        print(f"  measure {how} ({'share of the average quarter' if how == 1 else 'share of the quarter itself'}): ours {st.mean(o):.1f}% (middle {st.median(o):.1f}%), hardest '{a}' {m:.1f}% (middle {st.median(e):.1f}%), "
              f"won {sum(win)} of {len(ks)}, last 8: {sum(win[-8:])} (ours {st.mean(o[-8:]):.1f}%, it {st.mean(e[-8:]):.1f}%) -> {w}")
        if show: print("     next: " + "; ".join(f"{b} {v:.1f}% (we win {sum(x < y for x, y in zip(o, misses(ks, lambda f, h=h, b=b: f[h][b], how)))})" for v, b, h in L[1:show]))
    order = ["too few", "skip", "build with caution", "worth building"]
    low = min(words, key=lambda x: next(i for i in range(3, -1, -1) if x.startswith(order[i])))
    print(f"  WORD: {low}")
    return low

if __name__ == "__main__":
    print("Bonava, quarterly net sales (IFRS), SEK million")
    print("quarter  reported  ours  miss%  signed%  year ago  seen")
    for q in COUNT:
        f = F[q]; e = (f["ours"] / ACT[q] - 1) * 100
        print(f"{qs(q)}  {ACT[q]:8.0f}  {f['ours']:7.0f}  {abs(e):5.1f}  {e:+6.1f}  {f['A']['year ago']:7.0f}  {'seen' if q in SEEN else ''}")
    gp = {}
    for q in COUNT:
        for a in F[q]["gaps"]: gp.setdefault(a, []).append(qs(q))
    print("rivals that used the stand-in:", {a: len(v) for a, v in gp.items()})
    r1 = grade("READING 1 (grade A: rivals without the calendar)", COUNT, ["A"])
    r2 = grade("READING 2 (rivals may use the calendar in simple forms)", COUNT, ["A", "C"])
    b = grade("GRADE B (against every shorter form that uses the calendar)", COUNT, ["C", "B"])
    grade("READING 2, STRICT (rivals also get each single step and pair of steps)", COUNT, ["A", "C", "B"], show=0)
    for t, ks in (("2016 to 2019", [q for q in COUNT if q < qi("2020Q1")]), ("2024 on", [q for q in COUNT if q > qi("2020Q1")]), ("without quarters seen before", [q for q in COUNT if q not in SEEN])):
        grade("READING 1, " + t, ks, ["A"], show=0); grade("READING 2, " + t, ks, ["A", "C"], show=0)
    grade("SIDE VIEW, all 25 with older calendars for four: reading 1", ALL, ["A"], show=0); grade("SIDE VIEW, all 25: reading 2", ALL, ["A", "C"], show=0)
    print("\nSide versions (do not count):")
    for nm in F[COUNT[0]]["side"]:
        print("  ", nm, *(f"{st.mean(misses(COUNT, lambda f: f['side'][nm], h)):.1f}%" for h in (1, 2)))
    print("\nLeave one quarter out (words that change):")
    for label, groups in (("reading 1", ["A"]), ("reading 2", ["A", "C"])):
        ch = []
        for d in COUNT:
            ks = [q for q in COUNT if q != d]
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()): w = grade("", ks, groups, show=0)
            if w != (r1 if label == "reading 1" else r2): ch.append((qs(d), w))
        print("  ", label, ch or "none")
    print(f"\nREADING 1: {r1}\nREADING 2: {r2}\nGRADE B: {b}")
