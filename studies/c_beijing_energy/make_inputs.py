"""Results papers -> data/revenue.csv and data/tariffs.csv (0686), data/ks_revenue.csv, data/ks_notices.csv (0295), data/fx.csv, data/scope2026.csv.
Prints checks as percentages only, no reported figure. Units: RMB (or HK$) million."""
import csv, io, pathlib, re, statistics as st, sys, zipfile
from make_notices import H, TOK, num
sys.stdout.reconfigure(encoding="utf8")
meta = {r["name"]: r for r in csv.DictReader(open(H / "documents.csv", encoding="utf8"))}
NAMES = {"Xichuan": "Sichuan", "United Kingdom": "UK", "Xizang": "Tibet"}
def lines(n):
    t = (H / "data/txt" / (n + ".txt")).read_text(encoding="utf8").replace("\ufffe", "").replace("\uffff", "")
    t = re.sub(r"held by the\s+", "held by the ", t); t = re.sub(r"United Kingdom\s+\(the \"UK\"\)", "United Kingdom", t).replace("RMB’", "").replace("–––", " – – –").replace("––", " – –").replace("——", " – –")
    return [re.sub(r"\s+", " ", re.sub(r"\((?:[Nn]ote )?[\dxivn#]\)|\(?[\d.,]+%\)?$|N/A", " ", l.strip())).strip(" *") for l in t.split("\n")]
def province(l, least):
    m = re.match(rf"(?:[–—-] )?([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)?|China \(no partition\))(?: Province)?(?:, ?(?:PRC|China))?[ ,*]*((?:{TOK}(?:MW)? ?){{{least},}})$", l)
    return (NAMES.get(m[1].replace(" Province", ""), m[1].replace(" Province", "")), [num(x) for x in re.findall(TOK, m[2].replace("MW", ""))]) if m else (None, None)
SKIP = ("Total", "Sub", "As", "For", "Note", "On", "Zone", "In", "At", "Subtotal", "Basic", "Diluted", "Revenue", "Reversal", "Year", "Chart", "Table", "Six", "Installed", "TOTAL")
def block(L, start, stop, least, after=0):
    """rows of provinces between the line matching start (from line after) and the one matching stop"""
    i = next(k for k in range(after, len(L)) if re.search(start, L[k])); out = []
    for k in range(i + 1, len(L)):
        if re.search(stop, L[k]): return out, k
        p, t = province(L[k], least)
        if p and p.split()[0] not in SKIP: out.append((p, t))
    raise ValueError("no end")
def table(rep, L):
    """[(province, output or None, revenue)], subsidiaries only"""
    if rep == "2014H1":
        b, _ = block(L, r"HK\$’000$", r"^For the revenue from Solar Cells", 2, next(i for i, l in enumerate(L) if "revenue derived from Solar Power Plants is analysed" in l)); return [(p, None, t[1] / 1000) for p, t in b]
    if rep == "2014H2":
        b, _ = block(L, r"analysed as below", r"^Bargain purchase", 3, next(i for i, l in enumerate(L) if "sales of electricity recognised during the Year was" in l)); return [(p, None, t[1] / 1000) for p, t in b]
    if rep in ("2015H1", "2015H2"):
        a = [i for i, l in enumerate(L) if re.search(r"(geographical analysis of|geographical breakdown of sales)", l)][0 if rep == "2015H1" else -1]; b, _ = block(L, r"\(MW\)", r"^(Depreciation of property|Other gains)", 4, a); return [(p, None, t[1] / 1000) for p, t in b]
    if rep in ("2016H1", "2016H2", "2017H1"):
        m, k = block(L, r"^Subsidiaries:", r"^(Associates|Sub-total)", 6); r, _ = block(L, r"^Subsidiaries:", r"^(Revenue as shown|Shown as revenue)", 2, k)
        m = {p: t[2] for p, t in m}; r = {p: t[0] / (1000 if rep == "2016H1" else 1) for p, t in r}
        if set(m) != set(r): print("   names differ", rep, set(m) ^ set(r))
        return [(p, m[p], r[p]) for p in r if p in m]
    if rep <= "2021H1": start, stop = r"^Subsidiaries:?$", r"^(Associates|Subsidiaries sub-total|Total |Note)"
    else: start, stop = r"(held by the subsidiaries|^(\(i\) |I\. )?Total capacity on-grid)", r"(held by the associates|^(Total|TOTAL) [–\d]|^Note)"
    b = []                                                     # the first block with at least ten provinces and four figures a row
    for a in [i for i, l in enumerate(L) if re.search(start, l)]:
        try: b, _ = block(L, start, stop, 4, a)
        except ValueError: continue
        if len(b) >= 10: break
    return [(p, t[-3], t[-2]) for p, t in b], [t[-1] for _, t in b]
def pl(L, pat, after=0):
    for k in range(after, len(L)):
        m = re.match(rf"{pat} ((?:{TOK} ?){{2,3}})$", L[k])
        if m: t = [num(x) for x in re.findall(TOK, m[1])]; return t[-2], t[-1], k
    raise ValueError(pat)
if __name__ == "__main__":
    REV, TAR = [], []; notice = {}
    for r in csv.DictReader(open(H / "data/notices.csv", encoding="utf8")):
        if r["held"] != "other" and not r["name"].endswith("c"): notice[r["period"]] = notice.get(r["period"], 0) + float(r["ytd"])
    for n, r in meta.items():
        if not n.startswith("beh_r_") or n.endswith("b"): continue
        rep, L = r["period"], lines(n); cur, unit = ("HKD", 1000) if rep < "2015" else ("RMB", 1000 if rep <= "2016H1" else 1)
        try:
            if rep == "2013H1": a = pl(L, "Sale of electricity"); y, py = a[0], a[1]
            else:
                name = "Revenue" if rep == "2015H1" else "Sales of electricity"
                a = pl(L, name, next(i for i, l in enumerate(L) if l == "Unaudited" or "STATEMENT OF PROFIT" in l) if rep in ("2015H1", "2015H2") else 0); b = pl(L, "Tariff adjustment", a[2] if rep != "2013H2" else a[2]); y, py = a[0] + b[0], a[1] + b[1]
            REV.append([rep, r["date"], cur, y / unit, py / unit])
        except Exception as e: print(rep, "REVENUE NOT READ", repr(e)[:80]); continue
        if rep < "2014": print(rep, "revenue read"); continue
        try:
            t = table(rep, L); printed = None
            if isinstance(t, tuple): t, printed = t
        except Exception as e: print(rep, "TABLE NOT READ", repr(e)[:80]); continue
        TAR += [[rep, r["date"], cur, p, "" if m is None else m, v] for p, m, v in t]
        if not t: print(rep, "TABLE EMPTY"); continue
        s = sum(v for *_, v in t); msg = f"{rep} {len(t):2} rows; revenue by province over income statement {s / (y / unit) - 1:+.2%}"
        if t[0][1] is not None:
            tm = sum(m for _, m, _ in t); q = rep[:4] + ("Q2" if rep[-1] == "1" else "Q4"); msg += f"; paper's output over notice {tm / notice[q] - 1:+.2%}"
        if printed:
            g = [abs(v * 1000 / m / x - 1) for (p, m, v), x in zip(t, printed) if m and x and v > 20]; msg += f"; worst gap price printed v worked out {max(g):.1%}" if g else ""
        print(msg)
    prior = {r[0]: r[4] for r in REV}
    for r in REV:                                              # reading check: last year's column should be close to what was printed a year before
        nx = str(int(r[0][:4]) + 1) + r[0][4:]
        if nx in prior and (r[2] == "RMB" or nx < "2015"): print(f"  {r[0]} as reprinted a year later over first print: {prior[nx] / r[3] - 1:+.2%}" if r[3] else "")
    w = lambda f, h, x: csv.writer(open(H / "data" / f, "w", newline="", encoding="utf8")).writerows([h] + x)
    w("revenue.csv", ["report", "date", "currency", "ytd", "prior_ytd"], REV); w("tariffs.csv", ["report", "date", "currency", "province", "mwh", "revenue"], TAR)
    # currency: European Central Bank reference rates, mean of daily cross rates (file saved by an earlier study of this project)
    z = zipfile.ZipFile(H.parent / "c_cosco/data/eurofxref-hist-2026-12-23.zip"); D = list(csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))))
    fx = {}
    for d in D:
        y, m = d["Date"][:4], int(d["Date"][5:7])
        if y in ("2013", "2014"): fx.setdefault(f"{y}H{1 if m < 7 else 2}", []).append(float(d["CNY"]) / float(d["HKD"]))
    w("fx.csv", ["half", "cny_per_hkd"], [[h, st.mean(v)] for h, v in sorted(fx.items())])
    # 2026: last year's output of the subsidiaries as reprinted in 2026 over first printed in 2025, first and second quarter
    def sub(q, col):
        for l in lines("beh_n_" + q):
            if re.match(r"(Subtotal|Sub-total|Total) ", l) and (l.startswith("Total") or "2025" not in q): return [num(x) for x in re.findall(TOK, l)][col]
    re_, first = sub("2026Q1", -3) + sub("2026Q2", -3), notice["2025Q2"]; w("scope2026.csv", ["ratio"], [[re_ / first]]); print(f"2026 scope step: {re_ / first - 1:+.2%}")
    # the alert of 15 January 2019: "revenue and EBITDA of the Group for the Year are expected to increase by more than x%"
    t = " ".join(lines("beh_a_20190115")); g = re.search(r"revenue and EBITDA of the Group for the Year are expected to increase by more than ([\d.]+)%", t); w("alert2019.csv", ["growth_factor"], [[1 + float(g[1]) / 100]]); print("alert of January 2019 read")
