"""Independent review of the Yamato study: own rebuild (score.py is not imported) and own reading of the saved documents.
review.py > out_review.txt   Needs data/ (local only). Prints scores, counts of checks and percentages, never a parcel count or a unit price."""
import csv, datetime as dt, html, logging, re, statistics as st, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pdfplumber
logging.disable(50)
H = Path(__file__).resolve().parent; DOC = H / "data/docs"
def rd(f): return list(csv.DictReader(open(H / f, encoding="utf-8")))
D = dt.date.fromisoformat
# a quarter is an integer: calendar year x 4 + 0..3
def Q(s): return int(s[:4]) * 4 + int(s[5]) - 1
def nm(q): return f"{q // 4}Q{q % 4 + 1}"
def pos(q): return (q % 4 - 1) % 4                     # 0 = April to June ... 3 = January to March
def yr(q): return (q - 1) // 4 + 1                     # year ending March
def mon(q): return [f"{q // 4}-{q % 4 * 3 + k:02d}" for k in (1, 2, 3)]

# ---------------------------------------------------------------- inputs as the study used them
C, ND = {}, {}
for r in rd("data/counts.csv"): C.setdefault(r["product"], {})[r["month"]] = int(r["count"]); ND[r["month"]] = D(r["notice_date"])
SUP = {}
for r in rd("data/supplement.csv"): SUP.setdefault(Q(r["period"]), {})[r["product"]] = r
REL = {q: D(next(iter(v.values()))["release_date"]) for q, v in SUP.items()}

def tables(yen=False):
    """revenue in JPY bn and volume in millions per product and quarter; yen=True takes the printed yen line instead of volume x price"""
    Y = {}
    for q, v in SUP.items():
        for g, r in v.items():
            if r["vol_ytd"] and r["price_ytd"]: Y[g, q] = (int(r["vol_ytd"]) / 1e3, int(r["vol_ytd"]) * int(r["price_ytd"]) / 1e6)
        if ("family", q) in Y and ("mailbox", q) in Y: Y["total", q] = tuple(map(sum, zip(Y["family", q], Y["mailbox", q])))
        if yen:
            l = v.get("total", {}).get("yen_line_ytd")
            Y = {k: x for k, x in Y.items() if k[1] != q}
            if l: Y["total", q] = (int(v["total"]["vol_ytd"]) / 1e3, int(l) / 1e3)
    O = {}
    for (g, q), (v, y) in Y.items():
        if pos(q):
            if (g, q - 1) not in Y: continue
            v, y = v - Y[g, q - 1][0], y - Y[g, q - 1][1]
        O[g, q] = (v, y)
    return Y, O

def cnt(g, q, n=3):
    m = mon(q)[:n]
    if g == "total" and m[0] in C["mailbox"]: a, b = cnt("family", q, n), cnt("mailbox", q, n); return None if a is None or b is None else a + b
    return sum(C[g][x] for x in m) / 1e6 if all(x in C[g] for x in m) else None

RISES = [(Q("2017Q4"), 160, None), (Q("2023Q2"), None, .10), (Q("2024Q2"), None, .02)]
def lift(q, base):
    x = 1
    for s, yen, pc in RISES: x *= 1 + (.1 * (yen / base if yen else pc) if q >= s else 0)
    return x

def plan(q, g, Y):
    """what the newest yearly forecast leaves for the rest of the year, over the same quarters a year earlier: revenue, price"""
    r = SUP[q - 1].get(g)
    if not r or not r["fc_vol"]: return None
    end = q + 3 - pos(q) - 4                           # last quarter of the previous year
    fv, fy = int(r["fc_vol"]) / 1e3, int(r["fc_vol"]) * int(r["fc_price"]) / 1e6
    if (g, end) not in Y: return None
    v0, y0 = Y[g, end]
    if pos(q):
        if (g, q - 1) not in Y or (g, q - 5) not in Y: return None
        fv -= Y[g, q - 1][0]; fy -= Y[g, q - 1][1]; v0 -= Y[g, q - 5][0]; y0 -= Y[g, q - 5][1]
    return fy / y0, (fy / fv) / (y0 / v0)

RIV = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "year_ago_x_parcels", "counts_x_year_ago_price", "counts_x_last_price", "company_rest_of_year", "counts_x_company_price"]
def forecast(q, Y, O):
    need = [("total", q - k) for k in (0, 1, 4, 5)]
    if not all(k in O for k in need) or any(m not in ND for m in mon(q)) or cnt("total", q) is None: return None
    fd = max(ND[m] for m in mon(q)) + dt.timedelta(1)
    late = [k for k in (1, 4, 5) if REL[q - k] >= fd]
    assert not late, (nm(q), late)
    P = lambda g, k: O[g, q - k][1] / O[g, q - k][0] * 1e3
    R = lambda k, g="total": O[g, q - k][1]
    both = all((g, q - k) in O for g in ("family", "mailbox") for k in (1, 4, 5)) and cnt("mailbox", q) is not None
    G = ("family", "mailbox") if both else ("total",)
    def step(g):
        if g == "mailbox": return 1
        b = P(g, 1); return lift(q, b) / lift(q - 4, b) / (lift(q - 1, b) / lift(q - 5, b))
    roll = lambda g: P(g, 4) * P(g, 1) / P(g, 5)
    f = {"MAIN": sum(cnt(g, q) * roll(g) * step(g) for g in G) / 1e3, "S1": sum(cnt(g, q) * roll(g) for g in G) / 1e3,
         "S3": cnt("total", q) * roll("total") * step("total") / 1e3}
    if all(cnt(g, q - 4) for g in G): f["S2"] = sum(cnt(g, q - 4) * cnt(g, q, 2) / cnt(g, q - 4, 2) * roll(g) * step(g) for g in G) / 1e3
    f["last_quarter"], f["year_ago"], f["year_ago_x_growth"] = R(1), R(4), R(4) * R(1) / R(5)
    if ("total", q - 8) in O: f["avg_two_years"] = (R(4) + R(8)) / 2
    f["year_ago_x_parcels"] = cnt("total", q) * P("total", 4) / 1e3
    f["counts_x_year_ago_price"] = sum(cnt(g, q) * P(g, 4) for g in G) / 1e3
    f["counts_x_last_price"] = sum(cnt(g, q) * P(g, 1) for g in G) / 1e3
    pl = {g: plan(q, g, Y) for g in ("family", "mailbox", "total")}
    use = ("family", "mailbox") if both and pl["family"] and pl["mailbox"] else ("total",) if pl["total"] else ()
    if use:
        f["company_rest_of_year"] = sum(R(4, g) * pl[g][0] for g in use)
        f["counts_x_company_price"] = sum(cnt(g, q) * P(g, 4) * pl[g][1] for g in use) / 1e3
    return f

# ---------------------------------------------------------------- the saved documents
def text(f):
    b = f.read_bytes()
    for e in ("utf-8", "cp932", "euc-jp"):
        try: t = b.decode(e); break
        except UnicodeDecodeError: pass
    t = re.sub(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1>", " ", t)
    return unicodedata.normalize("NFKC", re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))))
def notice(f):
    t = text(f); i = max(t.find("小口貨物取扱実績は"), 0) or t.find("取扱実績")
    n = [int(re.sub(r"\D", "", x)) for x in re.findall(r"(\d[\d, ]{6,}\d) ?個", t[i:i + 1500])]
    m = re.search(r"(平成|20)(\d+)年 ?(\d+)月 ?(\d+)日", t)
    return n, dt.date(int(m[2]) + (1988 if m[1] == "平成" else 2000), int(m[3]), int(m[4]))
def paper(q, kind):
    y, k = yr(q), pos(q) + 1; h = y - 1988
    if kind == "tansin": c = [f"{k}q_tansin_{y}_03.pdf", f"{k}q_tansin_{y}03.pdf", f"e_tansin_{y}03.pdf" if k == 1 else "", f"e_tansin_{y}03_01.pdf" if k == 1 else "", f"{k}q_tansin_{y}03_revised.pdf"]
    else:
        p = "" if k == 1 else f"{k}q_"
        c = [f"{p}hosoku_{h}_03_fq.pdf", f"{p}hosoku_{h}_03_fq_01.pdf", f"{p}hosoku_{y}_03_fq.pdf", f"{k}q_hosoku_{y}_03.pdf", f"{k}q_setsumei_{y}_03.pdf"]
    return next((DOC / x for x in c if x and (DOC / x).exists()), None)
def lines(page):
    w = sorted(page.extract_words(x_tolerance=2), key=lambda x: x["top"] + x["bottom"]); out, last = [], None
    for x in w:
        m = (x["top"] + x["bottom"]) / 2
        if last is None or m - last > 4: out.append([])
        out[-1].append(x); last = m
    return [[unicodedata.normalize("NFKC", x["text"]) for x in sorted(l, key=lambda x: x["x0"])] for l in out]
def read(q):
    """(pages as rows of words, dates printed on the front page of the results notice)"""
    pages = []
    with pdfplumber.open(paper(q, "supp")) as d:
        for p in d.pages:
            if re.search("単 *価|平均単価|宅 *急 *便", p.extract_text() or ""): pages.append(lines(p))
    with pdfplumber.open(paper(q, "tansin")) as d: t = re.sub(r"\s", "", unicodedata.normalize("NFKC", d.pages[0].extract_text() or ""))
    ds = [dt.date({"平成": 1988, "令和": 2018, "20": 2000}[a] + (1 if y == "元" else int(y)), int(m), int(d)) for a, y, m, d in re.findall(r"(平成|令和|20)(\d+|元)年(\d+)月(\d+)日", t) if int(m) < 13]
    return q, pages, ds
big = lambda l: [int(x.replace(",", "")) for x in l if re.fullmatch(r"\d{1,3}(,\d{3})+", x) and len(x) > 5]
small = lambda l: [int(x) for x in l if re.fullmatch(r"\d{3}", x)]
def find(pages, vol, price):
    """is the volume printed, and the price in the same column of the price row that belongs to it? returns (volume seen, price seen, neighbours [(vol, price)])"""
    seen, hit, others = False, False, []
    for rows in pages:
        for i, l in enumerate(rows):
            b = big(l)
            if vol not in b: continue
            seen = True; k = b.index(vol)
            for m in rows[i:i + 10] + rows[max(0, i - 5):i]:
                s = small(m)
                if len(s) >= len(b[:2]) and k < len(s) and s[k] == price:
                    hit = True; others += [(b[j], s[j]) for j in range(min(len(b), len(s), 3)) if j != k]
                    break
    return seen, hit, others

def main():
    print("== 1. Documents")
    files = sorted((H / "data/counts").glob("20*.html")); own = {f.stem: notice(f) for f in files}
    ok = bad = 0
    for m, (n, d) in own.items():
        for g in C:
            if m in C[g]: ok += 1; bad += not (C[g][m] in n or (g == "family" and C["total"].get(m, 0) - C["mailbox"].get(m, 0) == C[g][m]))
    print(f"monthly notices read: {len(own)}; counts compared {ok}, not found in the notice {bad}; dates that differ {sum(own[m][1] != ND[m] for m in own)}")
    late = [m for m in ND if not dt.timedelta(1) <= ND[m] - D(m + "-28") <= dt.timedelta(20)]
    print("notices dated oddly:", late)
    off = n = 0
    for q, v in SUP.items():
        for g, r in v.items():
            qs = range(q - pos(q), q + 1); c = [cnt(g, x) for x in qs]
            if None not in c: n += 1; off += abs(sum(c) * 1e3 / int(r["vol_ytd"]) - 1) > 1e-5
    print(f"year-to-date volumes against the sum of the monthly counts: {n} compared, {off} differ by more than 0.001%")
    with ProcessPoolExecutor(8) as ex: docs = {q: (p, d) for q, p, d in ex.map(read, sorted(SUP))}
    miss, fcm, seen, n, nf, changed, same = [], [], 0, 0, 0, [], 0
    for q, v in SUP.items():
        for g, r in v.items():
            s, h, oth = find(docs[q][0], int(r["vol_ytd"]), int(r["price_ytd"])); n += 1
            if not h: miss.append((nm(q), g, "volume seen" if s else "volume not seen"))
            if r["fc_vol"]:
                nf += 1
                if not find(docs[q][0], int(r["fc_vol"]), int(r["fc_price"]))[1]: fcm.append((nm(q), g))
            a = SUP.get(q - 4, {}).get(g)
            if a and oth:
                if (int(a["vol_ytd"]), int(a["price_ytd"])) in oth: same += 1
                else: changed.append((nm(q), g))
    print(f"volume and price in the same column of the quarter's own document: {n - len(miss)} of {n}; to look at by eye: {miss}")
    print(f"company forecast likewise: {nf - len(fcm)} of {nf}; to look at by eye: {fcm}")
    print(f"year-ago column of the later document equals the first print (volume and price): {same}; differs or not read: {changed}")
    yl = [(q, int(v['total']['yen_line_ytd'])) for q, v in SUP.items() if v.get("total", {}).get("yen_line_ytd")]
    d = {q: min((abs(x - y) for rows in docs[q][0] for l in rows if "".join(l).startswith("宅急便") for x in big(l)), default=9e9) for q, y in yl}
    print(f"printed yen line in the quarter's own document: {sum(x == 0 for x in d.values())} of {len(yl)} equal, {sum(x == 1 for x in d.values())} differ by JPY 1m, {sum(x > 1 for x in d.values())} by more")
    _, O = tables(); rows = [l for rows in docs[Q("2025Q1")][0] for l in rows if "".join(l).startswith("単価(円)")]
    dif = []
    for g in ("family", "mailbox"):
        want = [O[g, q][1] / O[g, q][0] * 1e3 for q in range(Q("2024Q2"), Q("2025Q1") + 1)]
        dif += min(([abs(a - b) for a, b in zip(want, small(l)[:4])] for l in rows if len(small(l)) >= 5), key=sum)
    print(f"quarterly unit prices, printed for the year to March 2025 only: our 8 derived ones are within {max(dif):.1f} yen")
    print("results date not on the front page of the results notice:", [nm(q) for q in SUP if REL[q] not in docs[q][1]])
    dd = rd("dates.csv"); print("dates.csv against the notices:", sum(D(r[k]) != ND[m] for r in dd for k, m in zip(("first_month_notice", "second_month_notice", "third_month_notice"), mon(Q(r["period"])))), "notice dates differ,", sum(D(r["results_date"]) != REL[Q(r["period"])] for r in dd), "results dates differ")

    print("\n== 2. Rebuilt score")
    Y, O = tables(); qs = [q for q in sorted(SUP) if ("total", q) in O]; F = {q: f for q in qs if (f := forecast(q, Y, O))}
    act = {q: O["total", q][1] for q in F}; per = {Q(r["period"]): r for r in rd("periods.csv")}
    gap = [abs(F[q][{"MAIN": "MAIN"}.get(k, k)] - float(per[q][k])) for q in F for k in ("MAIN", "S1", "S2", "S3", *RIV) if per[q][k]] + [abs(act[q] - float(per[q]["reported_jpy_bn"])) for q in F]
    print(f"quarters {len(F)} (periods.csv {len(per)}); {len(gap)} values compared with periods.csv, largest gap JPY {max(gap):.3f}bn (rounding there is 0.05)")
    lost = [nm(q) for q in F for k in RIV if (k in F[q]) != bool(per[q][k])]; print("forecasts present in one and not the other:", lost)
    e = lambda q, k, a=act, f=F: abs(f[q][k] / a[q] - 1) * 100
    cov = [q for q in F if not 2020 <= q // 4 <= 2023]
    for name, ps in (("all", list(F)), ("outside 2020 to 2023", cov), ("last 8", cov[-8:]), ("2014 to 2019", [q for q in cov if q // 4 < 2020]), ("2024 on", [q for q in cov if q // 4 > 2023])):
        print(f"{name}: {len(ps)} quarters, main {st.fmean(e(q, 'MAIN') for q in ps):.2f}%")
        for k in RIV + ["S1", "S2", "S3"]:
            z = [q for q in ps if k in F[q]]
            print(f"   {k:24s} n={len(z):2d} {st.fmean(e(q, k) for q in z):6.2f}%  main {st.fmean(e(q, 'MAIN') for q in z):.2f}%, main won {sum(e(q, 'MAIN') < e(q, k) for q in z)} of {len(z)}")
    print("lead from the last count to the results, counted quarters:", min((REL[q] - ND[mon(q)[2]]).days for q in cov), "to", max((REL[q] - ND[mon(q)[2]]).days for q in cov), "days")
    print("the hardest rival needs no count: known", min((REL[q] - REL[q - 1]).days for q in cov), "to", max((REL[q] - REL[q - 1]).days for q in cov), "days before the results")
    two = [q for q in cov if nm(q) not in ("2017Q4", "2018Q4")]; print(f"without October to December 2017 and 2018: {st.fmean(e(q, 'MAIN') for q in two):.2f}% v {st.fmean(e(q, 'year_ago_x_growth') for q in two):.2f}%, won {sum(e(q, 'MAIN') < e(q, 'year_ago_x_growth') for q in two)} of {len(two)}")

    z = [q for q in cov if not Q("2015Q2") <= q <= Q("2016Q1")]; print(f"without April 2015 to March 2016 (mailbox parcels start inside the average price): {st.fmean(e(q, 'MAIN') for q in z):.2f}% v {st.fmean(e(q, 'year_ago_x_growth') for q in z):.2f}%, won {sum(e(q, 'MAIN') < e(q, 'year_ago_x_growth') for q in z)} of {len(z)}")

    print("\n== 3. The printed yen line (to March 2021)")
    dev = [int(v["total"]["yen_line_ytd"]) / 1e3 / Y["total", q][1] * 100 - 100 for q, v in SUP.items() if v.get("total", {}).get("yen_line_ytd")]
    print(f"year to date it is {st.fmean(dev):.2f}% above volume x price on average, from {min(dev):.2f}% to {max(dev):.2f}%")
    Y2, O2 = tables(True); F2 = {q: f for q in cov if ("total", q) in O2 and (f := forecast(q, Y2, O2))}; a2 = {q: O2["total", q][1] for q in F2}
    z = [q for q in F2 if q in F]
    print(f"forecast from volume x price, scored on the yen line: {st.fmean(e(q, 'MAIN', a2) for q in z):.2f}% v {st.fmean(e(q, 'year_ago_x_growth', a2) for q in z):.2f}%, won {sum(e(q, 'MAIN', a2) < e(q, 'year_ago_x_growth', a2) for q in z)} of {len(z)}")
    print(f"everything rebuilt on the yen line:                   {st.fmean(e(q, 'MAIN', a2, F2) for q in z):.2f}% v {st.fmean(e(q, 'year_ago_x_growth', a2, F2) for q in z):.2f}%, won {sum(e(q, 'MAIN', a2, F2) < e(q, 'year_ago_x_growth', a2, F2) for q in z)} of {len(z)}")
    print("   each rival on the yen line:", {k: f"{st.fmean(e(q, k, a2, F2) for q in z if k in F2[q]):.2f}%" for k in RIV if any(k in F2[q] for q in z)})

    print("\n== 4. Can the counts and prices be worked back from periods.csv?")
    # one known quarter's parcels is enough: every other quarter follows from ratios of published columns
    v = {}; a = Q("2014Q3"); v[a] = O["total", a][0]; g = lambda q, k: float(per[q][k])
    for q in sorted(per):
        if q == a: continue
        if q < Q("2020Q3") and q - 1 in v: v[q] = v[q - 1] * g(q, "counts_x_last_price") / g(q, "last_quarter")
        elif q - 4 in v: v[q] = v[q - 4] * g(q, "year_ago_x_parcels") / g(q, "year_ago")
    ev = [abs(v[q] / O["total", q][0] - 1) * 100 for q in v if q != a]; ep = [abs(g(q, "reported_jpy_bn") / v[q] / (O["total", q][1] / O["total", q][0]) - 1) * 100 for q in v if q != a]
    print(f"with one quarter's parcel total known, {len(ev)} other quarterly totals come out within {st.fmean(ev):.2f}% on average ({max(ev):.2f}% at most), average prices within {st.fmean(ep):.2f}% ({max(ep):.2f}% at most)")
    heads, o = None, {}
    for l in open(H / "out_first.txt", encoding="utf-8"):
        m = re.match(r"(20\d\dQ\d) +([\d.]+) \d +\d+ \|(.*)", l)
        if m: o[Q(m[1])] = (float(m[2]), dict(zip(["MAIN", "S1", "S2", "S3", *RIV], m[3].split())))
    x = lambda q, k: o[q][0] * (1 + float(o[q][1][k]) / 100); v = {a: O["total", a][0]}
    for q in sorted(o):
        if q != a: v[q] = v[q - 1] * x(q, "counts_x_last_price") / x(q, "last_quarter") if q < Q("2020Q3") else v[q - 4] * x(q, "year_ago_x_parcels") / x(q, "year_ago")
    ev = [abs(v[q] / O["total", q][0] - 1) * 100 for q in v if q != a]; print(f"the same from out_first.txt: within {st.fmean(ev):.2f}% on average ({max(ev):.2f}% at most)")
    mm = {"Jan-Mar": 1, "Apr-Jun": 2, "Jul-Sep": 3, "Oct-Dec": 4}; P = {q: y / v * 1e3 for (g, q), (v, y) in O.items() if g == "total"}
    tb = {Q(f"{y}Q{mm[m]}"): float(a) / float(b) for m, y, a, b in re.findall(r"\| (\w+-\w+) (\d{4}) \|[^|]*\|[^|]*\|[^|]*\| ([\d.]+) \| ([\d.]+) \|", (H / "results.md").read_text(encoding="utf-8"))}
    w = {q: P[q] for q in range(Q("2013Q2"), Q("2014Q3"))}; w0 = len(w)
    for q in range(Q("2014Q3"), Q("2017Q4")): w[q] = tb[q] * w[q - 4] * w[q - 1] / w[q - 5]
    print(f"from the table in results.md (reported, ours): needs {w0} known average prices, then the next {len(w) - w0} come out within {max(abs(w[q] / P[q] - 1) * 100 for q in w):.2f}%")
    return Y, O, F, act

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
