"""Independent review, 28 December 2026. Own code: nothing imported from score.py. Stock and filing dates come straight from the SEC company-data file on disk.

LIST FIXED BEFORE SCORING (the tester's checks_after table had been read, so it is not blind). Company number for the gap where it was in print, and where not:
 N1 last + season of two years, dollars (the tester's late find)   N2 last x season of two years, percent
 N3 last + mean gap in cars of the same quarter, one or two years back, those in print   N4 last + year ago's gap in cars
 N5 average of 3   N6 average of 6   N7 average of 8   N8 half last, half year ago   N9 half N1, half last   N10 half N1, half average of 4
 N11 last + season of three years, dollars
"""
import csv, datetime as dt, json, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_tesla_revenue"; D = dt.date.fromisoformat
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
facts = json.load(open(T / "data/sec/tsla_facts.json", encoding="utf-8"))["facts"]["us-gaap"]
P = {}
for tag in ("InventoryFinishedGoods", "InventoryFinishedGoodsNetOfReserves"):
    for r in facts[tag]["units"]["USD"]: P.setdefault((int(r["end"][:4]), int(r["end"][5:7]) // 3), []).append((D(r["filed"]), r["val"] / 1e6, r["form"]))
for v in P.values(): v.sort()
K = lambda s: (int(s[:4]), int(s[5]))
def ago(q, n): i = q[0] * 4 + q[1] - 1 - n; return i // 4, i % 4 + 1
name = lambda q: f"{q[0]}Q{q[1]}"
sig = {K(r["quarter"]): r for r in rows(T / "signals.csv")}; rel = {K(r["quarter"]): D(r["first_release"]) for r in rows(T / "dates.csv")}
made = {q: int(r["production"]) for q, r in sig.items() if r["production"]}; made[2016, 1] = 15510      # read by the reviewer in the letter of 4 May 2016
dlv = {q: int(r["deliveries"]) for q, r in sig.items()}; notice = {q: D(r["notice_date"]) for q, r in sig.items()}
cost = {K(r["quarter"]): float(r["auto_cost"]) for r in rows(H / "cost.csv")}; dos = {K(r["quarter"]): float(r["days_of_supply"]) for r in rows(H / "cost.csv") if r["days_of_supply"]}
C = [(y, k) for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026) for k in (1, 2, 3, 4) if (2016, 1) < (y, k) < (2026, 4)]
first = {q: P[q][0][1] for q in P}
# the company's number for the gap: letters of 4 May 2016, 1 November 2017 (worked out from two numbers), 30 January 2019
G = {(2016, 2): 20000 - 17000, (2017, 4): .9 * 25076 - (100000 - 25000 - 22000 - 25930), (2019, 1): 10000}; GD = {(2016, 2): D("2016-05-04"), (2017, 4): D("2017-11-01"), (2019, 1): D("2019-01-30")}

def known(q, day):
    v = [x for d, x, _ in P[q] if d <= day]; assert v, ("not in print", q, day); return v[-1]
F, N, OLD = {}, {}, {}
for q in C:
    day = notice[q]; L, *_ = s = [known(ago(q, n), day) for n in range(1, 14)]          # stricter than the tester: in print on the day of the notice
    p = ago(q, 1); c = cost[p] / dlv[p]; F[q] = L + (made[q] - dlv[q]) * c
    av = lambda n: sum(s[:n]) / n; d1, d2, d3 = s[3] - s[4], s[7] - s[8], s[11] - s[12]
    gp = [made[x] - dlv[x] for x in (ago(q, 4), ago(q, 8)) if x in made]
    two = L + (d1 + d2) / 2; g = L + G[q] * c if q in G else None
    if q in G: assert GD[q] < day
    e = lambda x: x if g is None else g
    N[q] = {"N1 season 2y $": e(two), "N2 season 2y %": e(L * (s[3] / s[4] + s[7] / s[8]) / 2), "N3 mean gap in cars": e(L + (st.mean(gp) if gp else 0) * c), "N4 year ago's gap": e(L + (gp[0] if ago(q, 4) in made else 0) * c),
            "N5 average 3": e(av(3)), "N6 average 6": e(av(6)), "N7 average 8": e(av(8)), "N8 half last, year ago": e((L + s[3]) / 2), "N9 half N1, half last": (e(two) + L) / 2, "N10 half N1, half average 4": (e(two) + av(4)) / 2, "N11 season 3y $": e(L + (d1 + d2 + d3) / 3)}
    OLD[q] = {"A43": ((g or L) + av(3)) / 2, "A40": e(av(4)), "A11": two, "A01": L, "A12": L * (s[3] / s[4] + s[7] / s[8]) / 2, "A06": av(4)}
def word(n, w, l8, m, h):
    if n < 12: return "too few"
    if w / n >= .7 and l8 >= 5 and m < h: return "worth building"
    return "caution" if m <= .9 * h and w / n >= .5 else "skip"
def show(tag, qs, f):
    for how in ("own size", "average size"):
        lev = st.mean(first[q] for q in qs); er = lambda x, q: abs(x - first[q]) / (first[q] if how == "own size" else lev)
        m = st.mean(er(F[q], q) for q in qs); h = st.mean(er(f[q], q) for q in qs); w = [er(F[q], q) < er(f[q], q) for q in qs]
        print(f"  {tag:34s} {how:13s} {sum(w):2d} of {len(w)}, last 8: {sum(w[-8:])} | {m:.2%} v {h:.2%} | {word(len(w), sum(w), sum(w[-8:]), m, h)}; one flipped: {word(len(w), sum(w) - 1, sum(w[-8:]) - 1, m, h)}")
if __name__ == "__main__":
    f = lambda t, k: {q: t[q][k] for q in C}
    print("1. first score rebuilt"); [show(k, C, f(OLD, k)) for k in ("A43", "A40", "A11", "A01")]
    print("2. named late"); [show(k, C, f(N, k)) for k in N[C[0]]]
    n1 = f(N, "N1 season 2y $")
    print("3. the tester's late find, one company number removed at a time")
    for x in G: show("N1 without the number of " + name(x), C, {**n1, x: OLD[x]["A11"]})
    show("N1, only numbers printed outright", C, {**n1, (2017, 4): OLD[2017, 4]["A11"]})
    print("4. seen and unseen"); U = [q for q in C if q[0] < 2020]; S = [q for q in C if q[0] > 2020]
    for t, z in (("15 unseen", U), ("11 seen", S)): [show(f"{t} v {k}", z, r) for k, r in (("N1", n1), ("A43", f(OLD, "A43")), ("A40", f(OLD, "A40")), ("A12", f(OLD, "A12")), ("A11", f(OLD, "A11")))]
    print("5. one quarter left out, against N1:")
    r = {}
    for x in C:
        z = [q for q in C if q != x]; m, h = (st.mean(abs(a[q] / first[q] - 1) for q in z) for a in (F, n1)); w = [abs(F[q] - first[q]) < abs(n1[q] - first[q]) for q in z]; r.setdefault(word(25, sum(w), sum(w[-8:]), m, h), []).append(name(x))
    print("  ", {k: len(v) for k, v in r.items()}, {k: v for k, v in r.items() if len(v) < 6})
    print("6. every quarter: notice, release, first print | days notice to release, notice to print, release to print | form | printed, ours, N1 | who was closer")
    for q in C:
        d, v, form = P[q][0]; print(f"   {name(q)} {notice[q]} {rel[q]} {d} | {(rel[q] - notice[q]).days:2d} {(d - notice[q]).days:2d} {(d - rel[q]).days:2d} | {form} | {v:6.0f} {F[q]:6.0f} {F[q] / v - 1:+6.1%} {n1[q]:6.0f} {n1[q] / v - 1:+6.1%} |", "we" if abs(F[q] - v) < abs(n1[q] - v) else "they")
    a, b = ([(x[q] - notice[q]).days for q in C] for x in (rel, {q: P[q][0][0] for q in C})); print("   notice to release", min(a), st.median(a), max(a), "| notice to print", min(b), st.median(b), max(b))
    print("7. what the release gives away: last stock x (days of supply now x cars delivered now) / (the same last quarter), against our forecast made on the notice day")
    dos[2026, 3] = 11                                                                                   # Quartr document 4247382, page 5
    z = [q for q in C if q in dos and ago(q, 1) in dos]; y = {q: known(ago(q, 1), notice[q]) * dos[q] * dlv[q] / dos[ago(q, 1)] / dlv[ago(q, 1)] for q in z}
    print(f"   {len(z)} quarters: release sum {st.mean(abs(y[q] / first[q] - 1) for q in z):.1%}, ours {st.mean(abs(F[q] / first[q] - 1) for q in z):.1%}, ours closer in {sum(abs(F[q] - first[q]) < abs(y[q] - first[q]) for q in z)}")
    inv = {}
    for r in facts["InventoryNet"]["units"]["USD"]: inv.setdefault((int(r["end"][:4]), int(r["end"][5:7]) // 3), []).append((r["filed"], r["val"] / 1e6))
    y = {q: first[ago(q, 1)] + min(inv[q])[1] - min(inv[ago(q, 1)])[1] for q in C}
    print(f"   last stock plus the change in total stock (printed in the release), 26 quarters: {st.mean(abs(y[q] / first[q] - 1) for q in C):.1%}, ours {st.mean(abs(F[q] / first[q] - 1) for q in C):.1%}, ours closer in {sum(abs(F[q] - first[q]) < abs(y[q] - first[q]) for q in C)}")
    print("8. the live forecast:", round(first[2026, 3]), "+ gap x", round(16754 / 486532, 6))
    print("9. added after the run above: when the report really arrived (SEC acceptance time, turned into New York time; the 'filed' date is stamped a day or a weekend later when it comes after 17:30)")
    from zoneinfo import ZoneInfo
    acc = {}
    for fn in ("submissions.json", "tsla_sub1.json"):
        j = json.load(open(T / "data/sec" / fn, encoding="utf-8")); j = j["filings"]["recent"] if "filings" in j else j
        acc.update(zip(j["accessionNumber"], j["acceptanceDateTime"]))
    num = {}
    for tag in ("InventoryFinishedGoods", "InventoryFinishedGoodsNetOfReserves"):
        for r in facts[tag]["units"]["USD"]: num.setdefault((int(r["end"][:4]), int(r["end"][5:7]) // 3), []).append((r["filed"], r["accn"]))
    ld = {}
    for q in C:
        t = dt.datetime.fromisoformat(acc[min(num[q])[1]].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York")); ld[q] = (t.date() - notice[q]).days
        print(f"   {name(q)} report in {t:%Y-%m-%d %H:%M} | {(t.date() - rel[q]).days:2d} days after the release, {ld[q]} after the notice")
    print("   notice to report, all:", min(ld.values()), st.median(ld.values()), max(ld.values()), "| from 2024:", *(f([ld[q] for q in S]) for f in (min, st.median, max)))
    ch = {q: first[q] - first[ago(q, 1)] for q in C}; oc = {}
    for r in facts["NetCashProvidedByUsedInOperatingActivities"]["units"]["USD"]: oc.setdefault((r["start"], r["end"]), r["val"] / 1e6)
    end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}; yt = lambda q: oc[f"{q[0]}-01-01", f"{q[0]}-{end[q[1]]}"]
    cash = [yt(q) - (yt(ago(q, 1)) if q[1] > 1 else 0) for q in S]
    print(f"10. since 2024, million dollars a quarter: change in the stock {st.mean(abs(ch[q]) for q in S):.0f}, cash from operations {st.mean(cash):.0f}, our miss {st.mean(abs(F[q] - first[q]) for q in S):.0f}")
