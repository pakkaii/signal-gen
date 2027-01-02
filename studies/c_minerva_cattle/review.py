"""Independent review. Own readers and own scoring, nothing imported from the study's scripts.
Prints averages, wins and words only: nothing by quarter. Run: python -X utf8 review.py"""
import collections, datetime as dt, glob, json, pathlib, re, statistics as st, sys, warnings
import openpyxl, pdfplumber, xlrd
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = pathlib.Path(__file__).resolve().parent; B = H.parent / "f_brazil_exporters" / "data"
T = lambda y, q: 4 * y + q - 1                       # one whole number per quarter
yr = lambda t: t // 4
NOW = T(2026, 3); avg = lambda x: sum(x) / len(x)
PL = ("PULSA", "CARRASCO", "CANELONES", "BREEDERS")

# ---------- state side: monthly workbook, then the PDF's table by position on the page
pm, nm = collections.defaultdict(float), collections.defaultdict(float)      # (plant, month) and month
s = xlrd.open_workbook(str(H / "data/inac/bovinos.xls")).sheet_by_index(0); badsum = rows = 0
for i in range(s.nrows):
    v = s.row_values(i)
    if isinstance(v[0], float) and v[0] >= 2005 and isinstance(v[2], str):
        k = int(v[0]) * 12 + int(v[1]) - 1; rows += 1
        badsum += abs(sum(x for x in v[3:8] if isinstance(x, float)) - v[8]) > .5
        nm[k] += v[8]
        for p in PL:
            if p in v[2].upper(): pm[p, k] += v[8]
lastx = max(nm)
with pdfplumber.open(str(H / "data/inac/informe_faena.pdf")) as pdf:
    prelim = sum("preliminares" in (p.extract_text() or "") for p in pdf.pages); made = pdf.metadata["CreationDate"]
    w = pdf.pages[16].extract_words(); carr = sum("CARRASCO" in (p.extract_text() or "").upper() for p in pdf.pages)
names = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
head = {x["text"]: x for x in sorted(w, key=lambda x: -x["top"]) if x["text"] in names}; ytop = head["enero"]["top"]
mid = [(head[n]["x0"] + head[n]["x1"]) / 2 for n in names]; step = (mid[-1] - mid[0]) / 11
for p in PL + ("Total",):
    y = [x["top"] for x in w if x["text"].upper().startswith(p.upper()) and x["top"] > ytop + 4 and x["x0"] < mid[0] - step / 2]
    if not y: continue
    for x in w:
        if abs(x["top"] - y[0]) < 3 and re.fullmatch(r"\d{1,3}(\.\d{3})*", x["text"]):
            c = (x["x0"] + x["x1"]) / 2; j = min(range(12), key=lambda j: abs(mid[j] - c))
            if abs(mid[j] - c) < .75 * step and j < 9:                        # January to September only
                k = 2026 * 12 + j
                if p == "Total": nm[k] = float(x["text"].replace(".", ""))
                else: pm[p, k] = float(x["text"].replace(".", ""))
def plants(t, bpu=(2023, 9), leave=()):
    return sum(pm.get((p, 3 * t + i), 0) for p in PL for i in range(3) if p not in leave and not (p == "BREEDERS" and 3 * t + i < bpu[0] * 12 + bpu[1] - 1)) / 1000
S = {t: plants(t) for t in range(T(2019, 1), NOW + 1)}; N = {t: sum(nm[3 * t + i] for i in range(3)) / 1000 for t in S}

# ---------- company side: every workbook on disk, country blocks found by their own headings
LAND = ("Brazil", "Argentina", "Colombia", "Paraguay", "Uruguay"); book = collections.defaultdict(dict); printed = {}
CAT = {x["download_link_id"][:8]: x["file_published_date"][:10] for x in json.load(open(B / "mz_minerva_catalog.json", encoding="utf-8"))}
for f in sorted(glob.glob(str(B / "mz_minerva_202*.xlsx"))):
    wb = openpyxl.load_workbook(f, data_only=True)
    if "Operational Data" not in wb.sheetnames: continue
    R = [list(r) for r in wb["Operational Data"].iter_rows(values_only=True)]; day = CAT[f[-13:-5]]; land = None
    hd = next(r for r in R if sum(isinstance(x, str) and bool(re.fullmatch(r"[1-4]Q\d\d", x.strip())) for x in r) > 4)
    col = {i: T(2000 + int(x[2:]), int(x[0])) for i, x in enumerate(hd) if isinstance(x, str) and re.fullmatch(r"[1-4]Q\d\d", x.strip())}
    for r in R:
        txt = [x.strip() for x in r if isinstance(x, str)]
        for x in txt:
            if x in LAND or x in ("Others", "Australia", "Chile"): land = x
        what = "heads" if any("Cattle Slaughtered" in x for x in txt) else "rev" if any("Gross Revenue" in x for x in txt) else "vol" if any("metric tons" in x for x in txt) else None
        if what:
            for i, t in col.items():
                if isinstance(r[i], (int, float)): book[what, land].setdefault(t, {})[day] = float(r[i])
first = lambda k: {t: d[min(d)] for t, d in book[k].items()}
A, RV, VOL = first(("heads", "Uruguay")), first(("rev", "Uruguay")), first(("vol", "Uruguay"))
shown = {t: min(d) for t, d in book["heads", "Uruguay"].items()}
JUD = [t for t in range(T(2019, 2), NOW + 1) if not 2020 <= yr(t) <= 2023]; MID = [t for t in range(T(2020, 1), T(2024, 1))]

# ---------- simple forecasts
def wd(t):
    a = dt.date(yr(t), t % 4 * 3 + 1, 1); b = dt.date(yr(t + 1), (t + 1) % 4 * 3 + 1, 1)
    return sum((a + dt.timedelta(i)).weekday() < 6 for i in range((b - a).days))
def study(a, t):
    """the study's own list, from the wording of frozen_choices.json"""
    L = a[t - 1]; Y = a.get(t - 4, L); m = lambda n: avg([a[t - i] for i in range(1, n + 1) if t - i in a])
    r = {"last": L, "year ago": Y, "growth": Y * L / a[t - 5] if t - 5 in a else L, "half year ago, half last": (Y + L) / 2}
    for n in (2, 3): r[f"same quarter {n} years"] = avg([a[t - 4 * i] for i in range(1, n + 1) if t - 4 * i in a] or [L])
    for n in range(2, 9): r[f"avg {n}"] = m(n); r[f"half last, half avg {n}"] = (L + m(n)) / 2; r[f"half year ago, half avg {n}"] = (Y + m(n)) / 2
    return r
def extra(a, t):
    """the reviewer's list, committed in 5166915 before scoring"""
    ks = sorted(a); L = a[t - 1]; r = {}; back = lambda n: [a[t - i] for i in range(1, n + 1) if t - i in a]
    for n in (3, 4, 5, 8): r[f"middle {n}"] = st.median(back(n))
    for al in (.3, .5, .7):
        z = a[ks[0]]
        for k in ks[1:]: z = al * a[k] + (1 - al) * z
        r[f"smoothed {al}"] = z
    r["all so far"] = avg([a[k] for k in ks])
    for n in (4, 8):
        y = back(n)[::-1]; m = len(y)
        if m < 3: r[f"line {n}"] = L; continue
        xb = (m - 1) / 2; b = sum((i - xb) * (v - avg(y)) for i, v in enumerate(y)) / sum((i - xb) ** 2 for i in range(m)); r[f"line {n}"] = avg(y) + b * (m - xb)
    prior = [a[t - 4 - i] for i in range(1, 5) if t - 4 - i in a]
    r["season on avg 4"] = avg(back(4)) * a[t - 4] / avg(prior) if t - 4 in a and prior else avg(back(4))
    r["season on last"] = L * a[t - 4] / a[t - 5] if t - 4 in a and t - 5 in a else L
    for n in (2, 3): r[f"half last, half same quarter {n}"] = (L + avg([a[t - 4 * i] for i in range(1, n + 1) if t - 4 * i in a] or [L])) / 2
    r["last per working day"] = L / wd(t - 1) * wd(t); r["avg 4 per working day"] = avg([a[t - i] / wd(t - i) for i in range(1, 5) if t - i in a]) * wd(t)
    r["average of the study's list"] = avg(list(study(a, t).values())); return r
def lift(k, t):
    """plant size a day: 2,500 before BPU, half a step in July to September 2023, 3,700 after"""
    c = lambda u: 2500 if u < T(2023, 3) else 3100 if u == T(2023, 3) else 3700
    return c(t) / c(k)
def table(a, Q, fam, moves=None):
    out = collections.defaultdict(dict)
    for t in Q:
        for sn, sc in (("", lambda k, t: 1), ("stepped ", lift)):
            for mn, mv in (moves or {"": lambda k, t: 1}).items():
                b = {k: v * sc(k, t) * mv(k, t) for k, v in a.items() if k < t}
                for n, v in fam(b, t).items(): out[sn + n + mn][t] = v
    return dict(out)
def err(a, f, Q, kind): m = avg([a[t] for t in Q]); return [100 * abs(f[t] - a[t]) / (a[t] if kind == 0 else m) for t in Q]
def word(x, y):
    n = len(x); w = [p < q for p, q in zip(x, y)]
    if n < 12: return "too few"
    return "worth building" if sum(w) >= .7 * n and sum(w[-8:]) >= 5 and avg(x) < avg(y) else "caution" if avg(x) <= .9 * avg(y) and sum(w) >= n / 2 else "skip"
def show(lab, a, f, riv, Q):
    for kind, kn in ((0, "of the quarter itself"), (1, "of the average quarter")):
        e = {k: avg(err(a, v, Q, kind)) for k, v in riv.items()}; r = sorted(e, key=e.get); pool = dict(riv); pool["average of the best two"] = {t: (riv[r[0]][t] + riv[r[1]][t]) / 2 for t in Q}
        h = min(pool, key=lambda k: avg(err(a, pool[k], Q, kind))); x, y = err(a, f, Q, kind), err(a, pool[h], Q, kind); w = [p < q for p, q in zip(x, y)]
        print(f"{lab} | {len(Q)} quarters | share {kn}: ours {avg(x):.2f}% v {avg(y):.1f}% ({h}) | closer {sum(w)}/{len(w)}, last 8 {sum(w[-8:])}/8 | {word(x, y)}")
    return r

if __name__ == "__main__":
    print("== 1. Inputs, read again"); print(f"INAC workbook: {rows} rows, rows whose classes do not add up to their total: {badsum}; last month in it: {lastx//12}-{lastx%12+1:02d}")
    own26 = json.load(open(H / "data/inac2026.json")); print("2026 from the PDF, own reader equals the study's saved sums:", all(abs(S[T(2026, int(k[-1]))] * 1000 - v["own"]) < .5 and abs(N[T(2026, int(k[-1]))] * 1000 - v["nat"]) < .5 for k, v in own26.items()))
    print(f"PDF made {made[2:10]}; pages that call the 2026 figures preliminary: {prelim}; pages that name Carrasco: {carr}")
    print("quarters where the workbooks disagree on Uruguayan heads:", sum(len({round(x, 3) for x in d.values()}) > 1 for d in book["heads", "Uruguay"].values()))
    gap = {t: 1000 * (S[t] - A[t]) for t in A}; J = [abs(gap[t]) for t in JUD]; ex = lambda Q: sum(abs(gap[t]) < .6 for t in Q)
    print(f"plain sum v company, judged: exact to the head in {ex(JUD)} of {len(JUD)}, average gap {avg(J):.1f}, largest {max(J):.0f}; 2020 to 2023: exact in {ex(MID)} of {len(MID)}, over 50 head off in {sum(abs(gap[t]) > 50 for t in MID)}; all 31: {ex(A)} exact")
    yb = H / "data/inac/anuario2023.pdf"
    if yb.exists():
        with pdfplumber.open(yb) as p: t = " ".join(p.pages[13].extract_text().split())
        n = lambda x: float(x.replace(".", "")); a = n(re.search(r"alcanzó la cifra de ([\d.]+) animales", t)[1]); b = a + n(re.search(r"([\d.]+) animales de reducción", t)[1]); y = lambda k: sum(nm[k * 12 + i] for i in range(12))
        print("INAC's yearbook of May 2024 against today's monthly file, national totals of 2022 and 2023: same to the head:", [b == y(2022), a == y(2023)])
    print("== 2. When the heads by country were first shown (posting day in the company's own file list)")
    print("workbooks with heads by country on disk:", len({d for v in book['heads', 'Uruguay'].values() for d in v}), "| earliest posted", min(shown.values()))
    ends = {t: dt.date(yr(t + 1), (t + 1) % 4 * 3 + 1, 1) - dt.timedelta(1) for t in A}
    live = [t for t in JUD if (dt.date.fromisoformat(shown[t]) - ends[t]).days < 100]; lags = [(dt.date.fromisoformat(shown[t]) - ends[t]).days for t in live]
    print(f"judged quarters whose own results-season workbook is on disk: {len(live)} of {len(JUD)}; posted {min(lags)} to {max(lags)} days after quarter end")
    calls = {T(int(r.split(',')[0][:4]), int(r.split(',')[0][-1])): dt.date.fromisoformat(r.split(',')[1].strip()) for r in open(H / 'release_dates.csv').read().split()[1:]}
    df = [(dt.date.fromisoformat(shown[t]) - calls[t]).days for t in live]; print("   days from the results call to the posting day:", f"{min(df)} to {max(df)}, {sum(-1 <= d <= 1 for d in df)} of {len(df)} within one day")
    inp = [t for t in JUD if dt.date.fromisoformat(shown[t - 1]) <= ends[t] + dt.timedelta(10)]
    print(f"judged quarters where last quarter's heads by country are shown to be in print ten days after the quarter's end: {len(inp)} (2019: {sum(yr(t) == 2019 for t in inp)}, 2024: {sum(yr(t) == 2024 for t in inp)}, 2025 on: {sum(yr(t) > 2024 for t in inp)})")
    print("== 3. Score rebuilt"); F = {t: S[t] * A[t - 1] / S[t - 1] for t in A if t - 1 in A}; NAT = {t: N[t] * A[t - 1] / N[t - 1] for t in F}
    AL = JUD + MID; X = table(A, AL, study); E2 = {**X, **table(A, AL, extra)}; print("simple forecasts: study", len(X), "with the review's", len(E2))
    show("Heads, study's list", A, F, X, JUD); show("Heads, national total allowed", A, F, {**X, "national": NAT}, JUD); show("Heads, 2020 to 2023", A, F, X, MID)
    print("gate 2, national total x last share:", f"{avg(err(A, NAT, JUD, 0)):.1f}% and {avg(err(A, NAT, JUD, 1)):.1f}%")
    print("== 4. With the review's extra simple forecasts"); rk = show("Heads, longer list", A, F, E2, JUD); show("Heads, plain sum, longer list", A, S, E2, JUD)
    print("   extra ones, share of the quarter itself:", ", ".join(f"{k} {avg(err(A, E2[k], JUD, 0)):.1f}" for k in E2 if k not in X and not k.startswith("stepped")))
    print("== 5. Readings of the count")
    for nme, Q in (("all 14", JUD), ("without 2019", [t for t in JUD if yr(t) > 2019]), ("without 2026", [t for t in JUD if yr(t) < 2026]), ("without both", [t for t in JUD if 2019 < yr(t) < 2026]), ("2023 on, when heads by country were being printed (not a counting rule)", [t for t in range(T(2023, 1), NOW + 1)])): show(nme, A, F, E2, Q)
    print("== 6. Other forms with the signal (second grade)")
    for nme, f in {"national x average share of four": {t: N[t] * avg([A[t - i] / N[t - i] for i in range(1, 5) if t - i in A]) for t in JUD}, "plain sum without BPU": {t: plants(t, leave=("BREEDERS",)) for t in JUD}, "plain sum without Carrasco": {t: plants(t, leave=("CARRASCO",)) for t in JUD}}.items(): print(f"   {nme}: {avg(err(A, f, JUD, 0)):.1f}%")
    q = T(2023, 3); print("   BPU counted from August, September, October 2023: miss in that quarter under", [("0.1%" if abs(plants(q, b) / A[q] - 1) < .001 else "no, over 5%") for b in ((2023, 8), (2023, 9), (2023, 10))])
    print("== 7. The quarter of 2020 to 2023 that does not match"); bad = [t for t in MID if abs(gap[t]) > 50][0]
    ath = ("Argentina", "Colombia", "Paraguay", "Uruguay"); wb = openpyxl.load_workbook(B / "mz_minerva_2021Q4_7f637e3f.xlsx", data_only=True)["Operational Data"]; R = [list(r) for r in wb.iter_rows(values_only=True)]
    c = next(i for r in R for i, x in enumerate(r) if isinstance(x, str) and re.fullmatch(r"[1-4]Q\d\d", x.strip()) and T(2000 + int(x[2:]), int(x[0])) == bad)
    tot = [r[c] for r in R if any(isinstance(x, str) and "Cattle Slaughtered" in x for x in r)]; sm = sum(first(("heads", l))[bad] for l in ath)
    print(f"four countries add up to the total printed in February 2022 within {min(abs(x - sm) for x in tot):.3f} thousand")
    per = lambda t, a: VOL[t] / a[t]; oth = [per(t, A) for t in range(bad - 3, bad + 4) if t != bad]
    print(f"tonnes sold per head: with the company's count {100*(per(bad, A)/avg(oth)-1):+.0f}% from the six quarters around it, with the state's count {100*(per(bad, S)/avg(oth)-1):+.0f}%; the company's count is the {'lower' if gap[bad] > 0 else 'higher'} one")
    print("== 8. Revenue"); fx, beef = collections.defaultdict(list), collections.defaultdict(list)
    for r in json.load(open(B / "bcb_usd_monthly_3698.json")): d, m, y = r["data"].split("/"); fx[T(int(y), (int(m) + 2) // 3)].append(float(r["valor"]))
    R = list(openpyxl.load_workbook(H.parent / "c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", data_only=True, read_only=True)["Monthly Prices"].iter_rows(values_only=True))
    c = [i for r in R[:8] for i, x in enumerate(r) if isinstance(x, str) and x.startswith("Beef")][0]
    for r in R:
        if isinstance(r[0], str) and re.fullmatch(r"\d{4}M\d\d", r[0]): beef[T(int(r[0][:4]), (int(r[0][5:]) + 2) // 3)].append(r[c])
    fx = {t: avg(v) for t, v in fx.items()}; beef = {t: avg(v) for t, v in beef.items() if all(isinstance(x, (int, float)) for x in v)}
    mv = {"": lambda k, t: 1, " x dollar": lambda k, t: fx[t] / fx[k], " x dollar x beef": lambda k, t: fx[t] * beef[t] / fx[k] / beef[k]}
    G = {t: RV[t - 1] * S[t] / S[t - 1] * fx[t] / fx[t - 1] for t in JUD}; XR = table(RV, JUD, study, mv); show("Revenue, study's list", RV, G, XR, JUD); show("Revenue, longer list", RV, G, {**XR, **table(RV, JUD, extra, mv)}, JUD)
    for nme, f in {"plants x revenue per head of four quarters": {t: S[t] * sum(RV[t - i] for i in range(1, 5) if t - i in RV) / sum(S[t - i] for i in range(1, 5) if t - i in RV) for t in JUD}, "the same x dollar": {t: S[t] * avg([RV[t - i] / S[t - i] / fx[t - i] for i in range(1, 5) if t - i in RV]) * fx[t] for t in JUD}}.items(): print(f"   {nme}: {avg(err(RV, f, JUD, 0)):.1f}% and {avg(err(RV, f, JUD, 1)):.1f}%")
    print("== 9. Weight of Uruguay"); g = lambda w, ls, t: sum(book[w, l][t][max(book[w, l][t])] for l in ls if t in book[w, l])
    al = {l for w, l in book if w == "rev" and l}; last4 = range(NOW - 3, NOW + 1); sh = [sum(g("rev", ["Uruguay"], t) for t in Q) / sum(g("rev", al, t) for t in Q) for Q in (last4, [t for t in JUD if yr(t) > 2019])]
    print(f"Uruguay's share of gross revenue over all country blocks {sorted(al)}: last four quarters {100*sh[0]:.0f}%, since 2024 {100*sh[1]:.0f}%; share of heads, last four {100*sum(g('heads', ['Uruguay'], t) for t in last4)/sum(g('heads', al, t) for t in last4):.0f}%")
