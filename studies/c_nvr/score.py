"""Scores the frozen forecasts (frozen_choices.json). Inputs: nvr.csv, census.csv, kbh.csv, data/sec/sub_nvr.json. Writes forecasts.csv."""
import csv, json, math, datetime as dt
D = dt.date.fromisoformat
def rd(f): return list(csv.DictReader(open(f, encoding="utf8")))
def ix(q): return int(q[:4]) * 4 + int(q[5]) - 1
def nm(i): return f"{i // 4}Q{i % 4 + 1}"
def qend(i): y, k = divmod(i, 4); return [dt.date(y, 3, 31), dt.date(y, 6, 30), dt.date(y, 9, 30), dt.date(y, 12, 31)][k]
num = lambda x: float(x) if x not in ("", None) else None
N = {ix(r["quarter"]): r for r in rd("nvr.csv")}
rev = {i: num(r["revenue_k"]) for i, r in N.items()}; settled = {i: num(r["settled"]) for i, r in N.items()}
bu = {i: num(r["backlog_units_end"]) for i, r in N.items()}; bp = {i: num(r["backlog_price_end_k"]) for i, r in N.items()}
s = json.load(open("data/sec/sub_nvr.json", encoding="utf8"))["filings"]["recent"]
rel = sorted(D(d) for f, d, it in zip(s["form"], s["filingDate"], s["items"]) if f == "8-K" and "2.02" in it)
results = {i: next((d for d in rel if 0 < (d - qend(i)).days < 60), None) for i in range(ix("2012Q4"), ix("2026Q4") + 1)}
# --- outside signals
cen = {}
for r in rd("census.csv"): cen[(ix(r["quarter"]), int(r["months_in_print"]))] = r
def census(i):
    for n in (2, 1):
        a, b = cen.get((i, n)), cen.get((i - 4, n))
        if a and b and results[i] and (results[i] - D(a["release_date"])).days >= 3:
            return math.log(float(a["pace"]) / float(b["pace"])), D(a["release_date"]), n
        if a and b and not results[i]: return math.log(float(a["pace"]) / float(b["pace"])), D(a["release_date"]), n   # live
    return None, None, 0
K = {}
for r in rd("kbh.csv"):
    y, m = int(r["quarter_end"][:4]), int(r["quarter_end"][5:7])
    K[y * 4 + (m - 2) // 3] = r                         # February quarter -> NVR's first quarter
def krev(r): return num(r["revenues_total"]) or num(r["revenue_from_contracts"])
def kb(i):
    p = lambda j: krev(K[j]) / float(K[j - 1]["homes_under_construction"])
    try: return math.log(p(i) / p(i - 4)), D(K[i]["results_8k"])
    except (KeyError, TypeError, ValueError): return None, None
def zval(i):
    c, cd, n = census(i); k, kd = kb(i)
    v = [x for x in (c, k) if x is not None]
    if k is None: return None, None, c, k, n
    return sum(v) / len(v), max(x for x in (cd, kd) if x), c, k, n
# --- NVR's own ratios
def share(i): return settled[i] / bu[i - 1] if settled.get(i) and bu.get(i - 1) else None
def perhome(i): return rev[i] / settled[i] if rev.get(i) and settled.get(i) else None
def ratio(i): return perhome(i) / bp[i - 1] if perhome(i) and bp.get(i - 1) else None
def weight(i):
    xy = xx = 0; n = 0
    for j in range(ix("2014Q1"), i):
        if share(j) and share(j - 4) and zval(j)[0] is not None and results[j] < zval(i)[1]:
            y, x = math.log(share(j) / share(j - 4)), zval(j)[0]; xy += x * y; xx += x * x; n += 1
    return (min(1, max(0, xy / xx)) if n >= 8 else 0.5), n, (xy / xx if xx else 0)
def fc(i):
    o = {}
    g = lambda *a: all(rev.get(x) for x in a)
    if g(i - 1): o["last quarter"] = rev[i - 1]
    if g(i - 4): o["year ago"] = rev[i - 4]
    if g(i - 1, i - 4, i - 5): o["year ago x latest growth"] = rev[i - 4] * rev[i - 1] / rev[i - 5]
    if g(i - 1, i - 2): o["last quarter plus last change"] = 2 * rev[i - 1] - rev[i - 2]
    if g(i - 1, i - 2, i - 3, i - 4): o["average of last four"] = sum(rev[i - k] for k in (1, 2, 3, 4)) / 4
    if g(i - 4, i - 8): o["average same quarter, two years"] = (rev[i - 4] + rev[i - 8]) / 2
    z, zd, c, k, n = zval(i)
    if bu.get(i - 1) and share(i - 4) and z is not None:
        homes = bu[i - 1] * share(i - 4); w, nw, raw = weight(i); up = math.exp(w * z)
        o["_"] = dict(z=z, census=c, kbh=k, months=n, w=w, raw=raw, n=nw, signal_date=zd, homes=homes)
        pr = ratio(i - 1) or ratio(i - 4)
        if bp.get(i - 1) and pr:
            p = bp[i - 1] * pr
            o["1 backlog only"] = homes * p; o["2 MAIN backlog + outside"] = homes * up * p
            o["C fixed weight 0.5"] = homes * math.exp(.5 * z) * p; o["_"]["price"] = p
            if share(i - 1) and share(i - 5): o["A share trend carried on"] = homes * p * share(i - 1) / share(i - 5)
        if perhome(i - 1):
            o["B1 backlog, last price"] = homes * perhome(i - 1); o["B2 backlog + outside, last price"] = homes * up * perhome(i - 1)
    return o
SIMPLE = ["last quarter", "year ago", "year ago x latest growth", "last quarter plus last change", "average of last four", "average same quarter, two years"]
F = {i: fc(i) for i in range(ix("2015Q1"), ix("2026Q4") + 1)}
miss = lambda i, k: abs(F[i][k] / rev[i] - 1) * 100
avg = lambda v: sum(v) / len(v)
out20 = lambda i: not 2020 <= i // 4 <= 2023
def block(name, qs, me, show):
    qs = [i for i in qs if rev.get(i) and me in F[i] and all(k in F[i] for k in SIMPLE)]
    if not qs: return
    hard = min(SIMPLE, key=lambda k: avg([miss(i, k) for i in qs]))
    print(f"\n{name}: {len(qs)} quarters ({nm(qs[0])} to {nm(qs[-1])}); {me}; hardest simple = {hard}")
    for k in [me] + show + SIMPLE:
        q = [i for i in qs if k in F[i]]
        if not q: continue
        line = f"  {k:36s} n={len(q):2d} miss {avg([miss(i, k) for i in q]):6.2f}%  signed {avg([(F[i][k] / rev[i] - 1) * 100 for i in q]):+6.2f}%"
        if k != me: line += f"   {me.split()[0]} closer in {sum(miss(i, me) < miss(i, k) for i in q)} of {len(q)}"
        print(line)
    d = [i for i in qs if rev[i - 1] != rev[i]]
    print("  right direction against last quarter:", sum((F[i][me] > rev[i - 1]) == (rev[i] > rev[i - 1]) for i in d), "of", len(d),
          "| against a year ago:", sum((F[i][me] > rev[i - 4]) == (rev[i] > rev[i - 4]) for i in qs), "of", len(qs))
    return hard
if __name__ == "__main__":
    M1, M2 = "1 backlog only", "2 MAIN backlog + outside"
    allq = sorted(F); cnt = [i for i in allq if out20(i) and M2 in F[i] and rev.get(i)]
    S = [M1, "C fixed weight 0.5", "A share trend carried on", "B1 backlog, last price", "B2 backlog + outside, last price"]
    block("COUNTED (outside 2020 to 2023)", cnt, M2, S); block("LAST 8 COUNTED", cnt[-8:], M2, S)
    block("2015 to 2019", [i for i in cnt if i // 4 < 2020], M2, S); block("2024 on", [i for i in cnt if i // 4 > 2023], M2, S)
    block("ALL", allq, M2, S); block("2020 to 2023", [i for i in allq if not out20(i)], M2, S)
    block("COUNTED, forecast 1 on its own", cnt, M1, []); block("LAST 8, forecast 1", cnt[-8:], M1, [])
    B1, B2 = "B1 backlog, last price", "B2 backlog + outside, last price"
    wide = [i for i in allq if out20(i)]
    block("SIDE B, all quarters outside 2020 to 2023", wide, B2, [B1]); block("SIDE B without 2016Q3 (seen)", [i for i in wide if nm(i) != "2016Q3"], B2, [B1])
    print("\nquarter  actual$m  main  only-backlog  last-q  year-ago | miss main, backlog | homes z census kbh w(n) price | signal date, results, lead")
    w = csv.writer(open("forecasts.csv", "w", newline="", encoding="utf8"))
    w.writerow(["quarter", "counted", "actual_k", M2, M1] + SIMPLE + S[1:] + ["z", "census_change", "kbh_change", "census_months", "w", "earlier_quarters", "forecast_date", "results_date", "lead_days"])
    f0 = lambda x: "" if x is None else round(x)
    for i in allq:
        x = F[i].get("_")
        if not x: continue
        date = max(x["signal_date"], results[i - 1]) if results[i - 1] else x["signal_date"]; r = results[i]
        lead = (r - date).days if r else ""
        w.writerow([nm(i), int(i in cnt), f0(rev.get(i)), f0(F[i].get(M2)), f0(F[i].get(M1))] + [f0(F[i].get(k)) for k in SIMPLE + S[1:]] +
                   [round(x["z"], 4), "" if x["census"] is None else round(x["census"], 4), round(x["kbh"], 4), x["months"], round(x["w"], 3), x["n"], date, r or "", lead])
        if M2 in F[i]:
            a = rev.get(i)
            print(nm(i), "*" if i in cnt else " ", f0(a and a / 1e3), f0(F[i][M2] / 1e3), f0(F[i][M1] / 1e3), f0(F[i].get("last quarter", 0) / 1e3), f0(F[i].get("year ago", 0) / 1e3),
                  "|", *( [f"{miss(i, M2):.1f} {miss(i, M1):.1f}"] if a else ["-"]), "|", f"{x['homes']:.0f} {x['z']:+.3f} {x['census'] if x['census'] is None else round(x['census'], 3)} {x['kbh']:+.3f} w={x['w']:.2f}(raw {x['raw']:.2f}, {x['n']}) {x['price']:.1f}", "|", date, r, lead)
