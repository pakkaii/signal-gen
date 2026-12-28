"""Independent review of the Genesis Huntly test (28 December 2026). Own code: does not import score.py, count.py or checks.py.
Reads the saved monthly files, the local table of reported figures and the figures the reviewer read again (data/review_printed.csv).

LIST OF ADDED RIVALS, written and committed before any of them was scored. They may lower the word, never raise it.
None uses a named station. All use only the monthly file by fuel (same file, same day as the count) and Genesis's earlier prints.
 A. National thermal output less what everybody else made (national less Genesis), others taken as: average of the last 8 quarters;
    average of the same quarter one and two years ago; half last quarter + half year ago; half last quarter + half average of four.
    Done for two scopes: with and without factories' own plants.
 B. National thermal output x Genesis's share: average of last and year-ago share; share of the last 8 quarters; of the same quarter in two years.
 C. Lines fitted on national coal and gas, or on thermal output, with the last 8, 12, 16, 20 or all quarters; fitted plainly or with each
    quarter weighted by 1 / its size; each also with the last quarter's error, or half of it, carried forward. September 2020 repaired or dropped.
 D. Coal output + the rest as last quarter / as the average of four / as a year ago.
 E. No fuel at all: last quarter (year ago) + change in (national output less water).
 F. Half of the first study's hardest rival (thermal without factories x four-quarter share) + half of each of A to E.
Shown but not rivals, because they name a station: national thermal less Contact's Stratford and Whirinaki rows, the two small
Todd stations as last quarter; and less all three (that is the count itself)."""
import collections, csv, glob, hashlib, itertools, sys
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent; DATA = HERE / "data"
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qn = lambda i: "%dQ%d" % (i // 4, i % 4 + 1)
CNT = [qi(x) for x in ("2019Q3", "2019Q4", "2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3")]
LATER_FILE = [qi(x) for x in ("2024Q1", "2024Q2", "2024Q3", "2025Q1", "2026Q3")]

# ---------- 1. own count from the raw files, by day
day = collections.defaultdict(lambda: collections.defaultdict(float)); alldays = collections.defaultdict(set)
for f in sorted(glob.glob(str(DATA / "md" / "*.csv"))):
    m = Path(f).stem; q = int(m[:4]) * 4 + (int(m[4:]) - 1) // 3
    with open(f, encoding="utf-8-sig") as g:
        rd = csv.reader(g); h = [x.strip() for x in next(rd)]
        ix = {n.lower(): i for i, n in enumerate(h)}; tp = [i for i, n in enumerate(h) if n[:2] == "TP"]
        for r in rd:
            v = sum(float(r[i]) for i in tp if i < len(r) and r[i].strip("\0 ")) / 1e6
            fu, te, si, ge = r[ix["fuel_code"]].strip().lower(), r[ix["tech_code"]].strip().lower(), r[ix["site_code"]], r[ix["gen_code"]].lower()
            d = (q, m, r[ix["trading_date"]]); alldays[q].add(d)
            foss = fu[:4] == "coal" or fu[:3] == "gas" or fu[:6] == "diesel" or fu[:3] == "oil"
            if not (fu[:3] == "ele" or fu[:3] == "bat"): day["all"][d] += v
            if fu[:3] == "hyd": day["hydro"][d] += v
            if foss:
                day["fA"][d] += v
                if te[:3] != "cog": day["fT"][d] += v
                if fu[:4] == "coal": day["coal"][d] += v
                if fu[:3] == "gas":
                    day["gasA"][d] += v
                    if te[:3] != "cog": day["gasT"][d] += v
                if si == "HLY": day["H"][d] += v; day["rank" if "1_4" in ge else "e3p" if "e3p" in ge else "p40"][d] += v
                if si in ("SFD", "WHI"): day["contact"][d] += v
KEYS = ["all", "hydro", "fA", "fT", "coal", "gasA", "gasT", "H", "rank", "contact"]
S = {k: collections.defaultdict(float) for k in KEYS}
for k in KEYS:
    for d, v in day[k].items(): S[k][d[0]] += v
R = {qi(r["quarter"]): float(r["value"]) for r in csv.DictReader(open(DATA / "reported.csv", encoding="utf-8"))}
fy19 = float(next(csv.DictReader(open(DATA / "fy2019.csv", encoding="utf-8")))["value"])
k19 = fy19 / sum(S["H"][i] for i in range(qi("2018Q3"), qi("2019Q3")))
hist = {i: S["H"][i] * k19 for i in range(qi("2013Q3"), qi("2019Q3"))}; hist.update(R)


def ratio(t):
    if t - 1 not in R: return k19 if t == qi("2019Q3") else None
    js = [t - 1] if R[t - 1] >= 100 else [j for j in range(t - 4, t) if j in R]
    return sum(R[j] for j in js) / sum(S["H"][j] for j in js)


OUR = {t: S["H"][t] * ratio(t) for t in R if ratio(t)}
DIFF = {t: S["H"][t] + R[t - 1] - S["H"][t - 1] for t in R if t - 1 in R}
ma = lambda F, ts: 100 * sum(abs(F[t] - R[t]) for t in ts) / sum(R[t] for t in ts)
mb = lambda F, ts: 100 * float(np.mean([min(1, abs(F[t] - R[t]) / R[t]) for t in ts]))
MM = {"a": ma, "b": mb}
won = lambda F, G, ts: sum(abs(F[t] - R[t]) + 1e-9 < abs(G[t] - R[t]) for t in ts)


def word(n, w, w8, m, r):
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 and m < r:
        return "worth building" if (w - 1) >= .7 * n and (w8 - 1) >= 5 else "build with caution (would be worth building, but one flipped win breaks it)"
    return "build with caution" if m <= .9 * r and w >= n / 2 else "skip"


def show(nm, G, ts, F=None, how="ab"):
    F = F or OUR
    for h in how:
        l8 = ts[-8:]; m, r = MM[h](F, ts), MM[h](G, ts); w, w8 = won(F, G, ts), won(F, G, l8)
        print("  %s) %-62s won %2d of %d, last 8: %d | %.2f%% against %.2f%% (last 8: %.2f%% against %.2f%%) -> %s" % (h, nm, w, len(ts), w8, m, r, MM[h](F, l8), MM[h](G, l8), word(len(ts), w, w8, m, r)))


# ---------- 2. the first study's two hardest rivals, own code
def share4(t, scope="fT", N=None):
    N = N or S; return N[scope][t] * sum(hist[j] for j in range(t - 4, t)) / sum(N[scope][j] for j in range(t - 4, t))


def line(t, cols, N=None, last=None, skip=(), wt=False, carry=0.0):
    N = N or S; js = [j for j in range(qi("2013Q3"), t) if j in hist and j not in skip]; js = js[-last:] if last else js
    X = np.array([[1.0] + [N[c][j] for c in cols] for j in js]); y = np.array([hist[j] for j in js]); w = 1 / np.maximum(y, 50) if wt else np.ones(len(y))
    b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    return max(0.0, float(b @ [1.0] + 0) if not cols else float(b @ np.array([1.0] + [N[c][t] for c in cols])) + carry * (y[-1] - float(X[-1] @ b)))


def repaired():
    N = {k: dict(v) for k, v in S.items()}; q = qi("2020Q3"); gap = R[q] / .99 - S["H"][q]; co = .5 * gap    # half steam units, half gas: close to July and August
    for k, v in (("fA", gap), ("fT", gap), ("all", gap), ("coal", co), ("gasA", gap - co), ("gasT", gap - co), ("H", gap), ("rank", co)): N[k][q] += v
    return N


if __name__ == "__main__":
    print("1. OWN COUNT"); old = collections.defaultdict(float)
    for r in csv.DictReader(open(HERE / "counted.csv")): old[int(r["month"][:4]) * 4 + (int(r["month"][4:]) - 1) // 3] += sum(float(r[k + "_gwh"]) for k in ("hly_rank", "hly_5", "hly_6", "hly_other"))
    print("  largest difference from counted.csv, any quarter: %.3f GWh" % max(abs(old[q] - S["H"][q]) for q in old))
    fp = hashlib.sha256((DATA / "reported.csv").read_bytes()).hexdigest(); print("  fingerprint of reported.csv as committed:", fp in open(HERE / "inputs_sha256.txt").read())
    pr = {qi(r["quarter"]): float(r["value"]) for r in csv.DictReader(open(DATA / "review_printed.csv"))}
    print("  figures read again on Quartr: %d, of them counted quarters %d, differing: %d" % (len(pr), sum(q in CNT for q in pr), sum(pr[q] != R[q] for q in pr)))
    G1 = {t: line(t, ["coal", "gasA"]) for t in CNT}; G2 = {t: share4(t) for t in CNT}
    print("\n2. FROZEN FORMULA AND FROZEN RIVALS"); show("line on coal and gas", G1, CNT); show("thermal without factories x four-quarter share", G2, CNT)
    print("  quarter by quarter, % of the figure (ours, line, share): " + "; ".join("%s %+.1f %+.1f %+.1f" % (qn(t), *[100 * (F[t] / R[t] - 1) for F in (OUR, G1, G2)]) for t in CNT))

    print("\n3. SEPTEMBER 2020")
    for m in ("202007", "202008", "202009", "202010"): print("  %s: Huntly rows %d days, %.0f GWh; other thermal %.0f GWh" % (m, sum(1 for d in day["H"] if d[1] == m), sum(v for d, v in day["H"].items() if d[1] == m), sum(v for d, v in day["fA"].items() if d[1] == m) - sum(v for d, v in day["H"].items() if d[1] == m)))
    N = repaired(); q20 = qi("2020Q3")
    for nm, kw in (("repaired", dict(N=N)), ("quarter dropped", dict(skip=(q20,)))): show("line on coal and gas, " + nm, {t: line(t, ["coal", "gasA"], **kw) for t in CNT}, CNT)
    print("  the share rival looks back four quarters only, so no counted quarter of it touches September 2020")

    print("\n4. LEADS")
    st = {}
    for r in csv.reader(open(HERE / "requests_log.csv", encoding="utf-8")):
        if "_Generation_MD.csv" in r[3] and r[4] == "200": st[r[3].split("/")[-1][:6]] = r[6]
    import datetime as dt
    P = {m: dt.datetime.strptime(s, "%a, %d %b %Y %H:%M:%S GMT") for m, s in st.items()}
    def after(m): y, k = int(m[:4]), int(m[4:]); return dt.datetime(y + k // 12, k % 12 + 1, 1)
    batch = collections.Counter(d.date() for d in P.values())                    # stamps shared by several files = put up again together
    first = {m: (d - after(m)).total_seconds() / 86400 for m, d in P.items() if m >= "201810" and (d - after(m)).days < 20 and batch[d.date()] == 1}
    print("  files since October 2018 that look like the first copy (own stamp within 20 days of the month's end): %d; days after the month's end: %.1f to %.1f; since November 2023: %d files, %.1f to %.1f" % (len(first), min(first.values()), max(first.values()), sum(m >= "202311" for m in first), min(v for m, v in first.items() if m >= "202311"), max(v for m, v in first.items() if m >= "202311")))
    a5 = [qi(x) for x in ("2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2")]; a8 = [t for t in CNT if t not in LATER_FILE]
    for nm, ts in (("five proven leads", a5), ("eight with an early enough file", a8), ("without 2019Q3 and 2024Q3", [t for t in CNT if t not in (qi("2019Q3"), qi("2024Q3"))])):
        print(" ", nm); show("share rival", G2, ts); show("line rival", G1, ts)
    print("  last days of the quarter left out (filled with the average of the 14 days before), all 13:")
    for n in (1, 3, 5, 10):
        F = {}
        for t in CNT:
            ds = sorted((d for d in alldays[t]), key=lambda d: (d[1], d[2])); keep = ds[:-n]; F[t] = ratio(t) * (sum(day["H"].get(d, 0) for d in keep) + n * sum(day["H"].get(d, 0) for d in keep[-14:]) / 14)
        print("   %d days:" % n); show("share rival with full data", G2, CNT, F); show("line rival with full data", G1, CNT, F)

    print("\n5. ADDED RIVALS (list above)")
    V = {}
    def add(nm, f):
        try: V[nm] = {t: max(0.0, float(f(t))) for t in CNT}
        except KeyError: pass
    for sc in ("fA", "fT"):
        O = {j: S[sc][j] - hist[j] if j != q20 else N[sc][j] - hist[j] for j in hist}
        for nm, f in (("average of 8", lambda t: np.mean([O[t - k] for k in range(1, 9)])), ("same quarter, two years", lambda t: (O[t - 4] + O[t - 8]) / 2), ("half last, half year ago", lambda t: (O[t - 1] + O[t - 4]) / 2), ("half last, half average of four", lambda t: (O[t - 1] + np.mean([O[t - k] for k in range(1, 5)])) / 2)):
            add("A %s less others: %s" % (sc, nm), lambda t, f=f, sc=sc: S[sc][t] - f(t))
        sh = lambda ks, sc=sc: (lambda t: S[sc][t] * sum(hist[t - k] for k in ks) / sum(S[sc][t - k] for k in ks))
        add("B %s x mean of last and year-ago share" % sc, lambda t, sc=sc: S[sc][t] * (hist[t - 1] / S[sc][t - 1] + hist[t - 4] / S[sc][t - 4]) / 2)
        add("B %s x share of 8" % sc, sh(range(1, 9))); add("B %s x share of same quarter, two years" % sc, sh((4, 8)))
    for cols, last, wt, ca, fx in itertools.product((["coal", "gasA"], ["coal", "gasT"], ["fA"], ["fT"]), (8, 12, 16, 20, None), (False, True), (0, .5, 1), ("repaired", "dropped")):
        add("C line %s, last %s%s%s, Sep 2020 %s" % ("+".join(cols), last or "all", ", weighted" if wt else "", ", error x%.1f" % ca if ca else "", fx), lambda t, c=cols, l=last, w=wt, k=ca, f=fx: line(t, c, N=N if f == "repaired" else S, last=l, skip=(q20,) if f == "dropped" else (), wt=w, carry=k))
    add("D coal + rest as last", lambda t: S["coal"][t] + hist[t - 1] - S["coal"][t - 1]); add("D coal + rest a year ago", lambda t: S["coal"][t] + hist[t - 4] - S["coal"][t - 4])
    add("D coal + rest average of four", lambda t: S["coal"][t] + np.mean([hist[t - k] - S["coal"][t - k] for k in range(1, 5)]))
    dry = lambda j: S["all"][j] - S["hydro"][j]
    add("E last + change in output less water", lambda t: hist[t - 1] + dry(t) - dry(t - 1)); add("E year ago + change in output less water", lambda t: hist[t - 4] + dry(t) - dry(t - 4))
    for k in [k for k in V]: V["F half share rival, half " + k] = {t: (G2[t] + V[k][t]) / 2 for t in CNT}
    print("  added rivals scored:", len(V))
    for h in "ab":
        o = sorted(V, key=lambda k: MM[h](V[k], CNT)); print("  five hardest by", h + ":")
        for k in o[:5]: show(k, V[k], CNT, how=h)
        k = min(V, key=lambda k: won(OUR, V[k], CNT)); print("  fewest wins against any added rival: %d (%s, its miss %.2f%%)" % (won(OUR, V[k], CNT), k, MM[h](V[k], CNT)))
        for c in "ABCDE": k = min((k for k in V if k[0] == c), key=lambda k: MM[h](V[k], CNT)); print("    best of %s: %.2f%% %s" % (c, MM[h](V[k], CNT), k))
    print("  replaced files moved 5% against us, hardest added rival:")
    for h in "ab": k = min(V, key=lambda k: MM[h](V[k], CNT)); show(k, V[k], CNT, {t: OUR[t] + (R[t] * .05 * (1 if OUR[t] >= R[t] else -1) if t in LATER_FILE else 0) for t in CNT}, how=h)
    print("  not rivals, they name a station:")
    tod = {j: S["fT"][j] - S["H"][j] - S["contact"][j] for j in S["fT"]}
    show("thermal less Contact's rows, the two small stations as last quarter", {t: S["fT"][t] - S["contact"][t] - tod[t - 1] - (S["H"][t - 1] - hist[t - 1]) for t in CNT}, CNT)
    show("thermal less all named others (= the count) with last difference", {t: S["H"][t] + hist[t - 1] - S["H"][t - 1] for t in CNT}, CNT)

    print("\n6. FIRMNESS")
    for h in "ab":
        w = [word(12, won(OUR, G, ts), won(OUR, G, ts[-8:]), MM[h](OUR, ts), MM[h](G, ts)).split(" (")[0] for G in (G1, G2) for x in CNT for ts in [[t for t in CNT if t != x]]]; print("  %s) each quarter left out, both rivals: %s" % (h, dict(collections.Counter(w))))
    d12 = [t for t in CNT if t in DIFF]; show("count + last difference (ours) against share rival", G2, d12, DIFF); show("count + last difference (ours) against line rival", G1, d12, DIFF)
    e = [S["H"][t] - R[t] for t in CNT]; print("  counted less reported, GWh: %.1f to %.1f, mean %.1f" % (min(e), max(e), np.mean(e)))
