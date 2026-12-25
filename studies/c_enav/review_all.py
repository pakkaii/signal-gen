"""Independent rebuild of ENAV's enlarged score (23 quarters). Imports neither score.py nor score_all.py.
Reads the saved inputs in data/ and the study's csv files; prints no Eurocontrol units or rates, only differences and scores.
    ../../.venv/Scripts/python -X utf8 review_all.py > out_review_all.txt"""
import csv, datetime as dt, glob, itertools, random, re, statistics as st, subprocess
import openpyxl, xlrd

MON = {m: i for i, m in enumerate("January February March April May June July August September October November December".split(), 1)}
rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
day = dt.date.fromisoformat

# ---- service units
def issue(tag):
    sh = xlrd.open_workbook(f"data/mon_{tag}.xls").sheet_by_name("italy_li"); out = {}
    for c in range(3, 7):
        h = str(sh.cell_value(2, c)).split()
        if len(h) == 2 and h[1] == "Actual":
            for r in range(4, 16):
                v = sh.cell_value(r, c)
                if isinstance(v, float) and v > 0: out[int(h[0]), int(sh.cell_value(r, 1))] = v
    plan = sum(sh.cell_value(r, 4) for r in range(4, 16)); return out, plan, sh
today, others = {}, {}
for r in openpyxl.load_workbook("data/su_monthly.xlsx", read_only=True)["Data"].iter_rows(min_row=2, values_only=True):
    if r[2] == "Italy": today[r[0], MON[r[1]]] = r[3]
    if r[0] == 2018: others[r[2], MON[r[1]]] = r[3]
ISS = {t: issue(t)[0] for t in ("2017_02", "2017_07", "2018_06", "2018_09")}
def units(jan18):
    u = dict(today); u.update({k: v for k, v in ISS["2017_07"].items() if k[0] == 2015}); u.update({k: v for k, v in ISS["2018_09"].items() if k[0] in (2016, 2017)})
    if jan18 == "issue": u[2018, 1] = ISS["2018_09"][2018, 1]
    return u

# ---- rates and plans, straight from Eurocontrol's sheet
RATE, PLAN = {}, {}
for r in rows("data/unit_rates_sheet.csv"):
    if r["Entity_Type"] == "ECZ" and r["Entity_Name"] == "Italy" and int(r["Year"]) >= 2015: RATE[int(r["Year"])] = round(float(r["Unit_Rate_EUR"]), 2); PLAN[int(r["Year"])] = float(r["SU_UR"])

# ---- revenue: quarters from year-to-date figures; index = year*4 + quarter-1
idx = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
lab = lambda i: f"{i // 4}Q{i % 4 + 1}"
Y, REL = {}, {}
for r in rows("revenue.csv"):
    if r["kind"] == "first print": Y[idx(r["period"])] = float(r["ytd_eur_m"]); REL[idx(r["period"])] = day(r["release_date"])
for r in rows("revenue_early.csv"): Y[idx(r["period"])] = float(r["ytd_eur_m"]); REL[idx(r["period"])] = day(r["release_date"])
REV = {i: v - (Y[i - 1] if i % 4 else 0) for i, v in Y.items()}
when = lambda i: dt.date((i + 1) // 4, (i + 1) % 4 * 3 + 1, 25)

GUIDE = [(r["applies_to"], day(r["printed"]), float(r["growth_pct"])) for f in ("guidance.csv", "guidance_early.csv") for r in rows(f)]
EARLY = [(r["applies_to"], day(r["printed"]), float(r["growth_pct"])) for f in ("early_traffic.csv", "early_traffic_early.csv") for r in rows(f)]
newest = lambda T, key, d: max(((p, g) for a, p, g in T if a == key and p < d), default=(None, None))[1]

def rebuild(jan18="issue", guide=GUIDE, early=EARLY):
    U = units(jan18); q = lambda i, n=3: sum(U[i // 4, i % 4 * 3 + m] for m in range(1, n + 1)); out = {}
    share = {i: REV[i] * 1e6 / q(i) / RATE[i // 4] for i in REV}
    for i in sorted(REV):
        if i < idx("2017Q1"): continue
        d, y, a = when(i), i // 4, i - 4
        L = max(j for j in REV if j < i and REL[j] < d); assert REL[a] < d and REL[L - 4] < d
        price = RATE[y] / RATE[y - 1]; flown = sum(U[y - 1, m] for m in range(1, 13)); b = REV[a] * price
        f = {"MAIN": q(i) * RATE[y] * share[L] / 1e6, "S1": q(i) * RATE[y] * share[a] / 1e6, "S2": q(i) * RATE[y] * share[a] * share[L] / share[L - 4] / 1e6,
             "S3": q(a) * q(i, 2) / q(a, 2) * RATE[y] * share[L] / 1e6, "last_quarter": REV[L], "year_ago": REV[a], "year_ago_x_growth": REV[a] * REV[L] / REV[L - 4],
             "price_only": b, "price_x_last_traffic": b * q(L) / q(L - 4), "price_x_plan": b * PLAN[y] / flown}
        if i - 8 in REV and REL[i - 8] < d: f["avg_two_years"] = (REV[a] + REV[i - 8]) / 2
        g = newest(guide, str(y), d)
        if g is not None:
            f["price_x_guidance"] = b * (1 + g / 100); done = range(y * 4, i)
            f["price_x_guidance_rest"] = b * (flown * (1 + g / 100) - sum(q(j) for j in done)) / (flown - sum(q(j - 4) for j in done))
        e = newest(early, lab(i), d)
        if e is not None: f["price_x_company_early_traffic"] = b * (1 + e / 100)
        out[i] = f
    return out
SIMPLE = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "price_only", "price_x_last_traffic", "price_x_plan"]
COMP = ["price_x_guidance", "price_x_guidance_rest", "price_x_company_early_traffic"]; SIDE = ["S1", "S2", "S3"]
def miss(F, i, n): return 100 * abs(F[i][n] / REV[i] - 1)
def comp(F, i, H): return min([miss(F, i, n) for n in COMP if n in F[i]] or [miss(F, i, H)])
def hardest(F, S): return min(SIMPLE, key=lambda n: st.mean(miss(F, i, n) for i in S))
def line(F, S, rival, who="MAIN"): w = [miss(F, i, who) < rival(i) for i in S]; return f"{sum(w):2d} of {len(S):2d}, {st.mean(miss(F, i, who) for i in S):5.2f}% v {st.mean(rival(i) for i in S):5.2f}%, last 8 of the set {sum(w[-8:])}"

F = rebuild(); C = [i for i in F if not 2020 <= i // 4 <= 2023]; H = hardest(F, C)
SEEN = {idx(x) for x in ("2019Q1", "2019Q2", "2019Q3", "2019Q4", "2026Q3")}; DATED = {idx(x) for x in ("2018Q2", "2018Q3", "2019Q1", "2019Q2", "2019Q4", "2025Q4")}
print("1. REBUILD\ncounted:", len(C), "| hardest simple forecast by the frozen rule:", H)
n = bad = 0
for r in rows("periods_all_public.csv"):
    for k in ["MAIN"] + SIDE + SIMPLE + COMP:
        mine = str(round(F[idx(r["period"])][k], 1)) if k in F[idx(r["period"])] else ""
        if mine or r[k]: n += 1; bad += mine != r[k]
print(f"forecasts compared with periods_all_public.csv: {n}, different: {bad}")
SETS = [("all 23", C), ("new 12", [i for i in C if i < idx("2020Q1")]), ("old 11", [i for i in C if i >= idx("2024Q1")]), ("last 8", C[-8:]), ("without the 5 seen", [i for i in C if i not in SEEN]),
        ("without those and Q1 2018 (worked out from Q1 2019's +2.9%)", [i for i in C if i not in SEEN | {idx("2018Q1")}]), ("dated proof only", [i for i in C if i in DATED]), ("without dated proof", [i for i in C if i not in DATED])]
for nm, S in SETS:
    print(f"\n{nm}: {len(S)} quarters; hardest on this set alone: {hardest(F, S)}")
    for k in SIMPLE: print(f"   against {k:30s}", line(F, S, lambda i: miss(F, i, k)))
    for k in COMP:
        T = [i for i in S if k in F[i]]
        if T: print(f"   against {k:30s}", line(F, T, lambda i: miss(F, i, k)))
    print("   company numbers put in                ", line(F, S, lambda i: comp(F, i, H)))
    print("   the closer of company number and", H, line(F, S, lambda i: min(comp(F, i, H), miss(F, i, H))))
    for k in SIDE: print(f"   side version {k} against {H}", line(F, S, lambda i: miss(F, i, H), k), "| company numbers in:", line(F, S, lambda i: comp(F, i, H), k))
print("\nlost to", H, [lab(i) for i in C if miss(F, i, "MAIN") >= miss(F, i, H)], "| to company numbers:", [lab(i) for i in C if miss(F, i, "MAIN") >= comp(F, i, H)])
print("leave one out, our miss as a share of the rival's:", *(f"{min(z):.2f} to {max(z):.2f}" for z in [[sum(miss(F, i, 'MAIN') for i in C if i != x) / sum(miss(F, i, H) for i in C if i != x) for x in C]]))
random.seed(7)
for nm, rv in ((H, lambda i: miss(F, i, H)), ("company numbers in", lambda i: comp(F, i, H))):
    t = [sum(100 * abs(F[i]["MAIN"] * (1 + random.gauss(0, .01)) / REV[i] - 1) < rv(i) for i in C) for _ in range(4000)]; print("1% noise,", nm, ": middle wins", st.median(t), "| 70% or more in", round(sum(x >= 16.1 for x in t) / 4000, 2))

print("\n2. FIGURES: is each year-to-date number on the stated page of the saved report?")
DOC = {"2016-05": "2016_Interim*31_march*", "2016-09": "2016_Half*", "2016-11": "2016_Interim*Sept*", "2017-03": "2016_ENAV_Annual*", "2017-05": "2017_Interim*31_March*", "2017-08": "2017_Half*", "2017-11": "2017_Interim*sept*",
       "2018-03": "2017_ENAV_ANNUAL*", "2018-05": "2018_Interim*31_March*", "2018-08": "2018_giugno*", "2018-11": "2018_Interim*Sept*", "2019-03": "2018_Annual*", "2019-05": "2019_Interim*31_March*", "2019-08": "2019_Consol*", "2019-11": "2019_Interim*Sept*", "2020-03": "2019_Annual*"}
for r in rows("revenue_early.csv"):
    fn = glob.glob("data/enav/" + DOC[r["release_date"][:7]] + ".pdf")[0]
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", r["page"], "-l", r["page"], fn, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    v = f"{float(r['ytd_eur_m']):.3f}"; ok = v in t.replace(",", "."); named = bool(re.search(r"(en.?)?route revenues", t, re.I))
    print("  ", r["period"], "number on the page:", ok, "| line named there:", named, "| page also names exempt flights or balance apart:", bool(re.search(r"exemption|balance", t, re.I)))
print("   2019 comparatives in revenue.csv equal the first prints:", all(float(r["ytd_eur_m"]) == Y[idx(r["period"])] for r in rows("revenue.csv") if r["period"] < "2020"))

print("\n3. JANUARY 2018 and other months")
b = xlrd.open_workbook("data/mon_2018_09.xls"); gap = []
for s in b.sheet_names():
    sh = b.sheet_by_name(s); key = s.replace("_", " ").replace("canaries", "canarias").lower()
    if sh.ncols < 5 or "2018" not in str(sh.cell_value(2, 3)): continue
    z = [x for x, m in others if m == 1 and all(w in key for w in re.split(r"[ -]", x.lower().replace(" and ", " ")) if w)]
    if len(z) == 1: gap.append([z[0]] + [100 * (others[z[0], m] / sh.cell_value(3 + m, 3) - 1) for m in range(1, 10)])
one = [g for g in gap if g[0] != "CRCO-Total"]
print(f"   zones compared: {len(one)}; January today against the October 2018 issue: {min(g[1] for g in one):.1f}% to {max(g[1] for g in one):.1f}%, Italy {[round(g[1], 2) for g in one if g[0] == 'Italy'][0]}%; widest gap in February to September: {max(abs(x) for g in one for x in g[2:]):.2f}%")
bad = {}
for k in sorted({k for t in ISS.values() for k in t}):
    v = [t[k] for t in ISS.values() if k in t] + ([today[k]] if k in today else [])
    if max(v) / min(v) > 1.0005: bad[k] = round(100 * (max(v) / min(v) - 1), 2)
print("   months of 2015 to September 2018 where sources differ by more than 0.05% (%):", bad)
PRES = {"2016Q4": "2016_ENAV_Results_Presentation_FY16*", "2017Q1": "2017_*Q1_17*", "2017Q2": "2017_*1H17*", "2017Q3": "2017_ENAV_9M*", "2017Q4": "2017_ENAV_ANNUAL*", "2018Q1": "2018_*Q1_18_results*", "2018Q2": "2018_*1H18*", "2018Q3": "2018_*9M18*", "2018Q4": "2018_ENAV_2018*", "2019Q1": "2019_*Q1_19*", "2019Q2": "2019_*1H19*", "2019Q3": "2019_*9M19*", "2019Q4": "2019_ENAV_FY2019*"}
PRINTED = {}
for p, g in PRES.items():      # the largest seven- or eight-digit number on the traffic slide is the en-route total; 2017's comes from the annual report's highlights
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", "1", "-l", "4" if "ANNUAL" not in g else "40", [f for f in glob.glob("data/enav/" + g) if f.lower().endswith(".pdf")][0], "-"], capture_output=True).stdout.decode("utf-8", "replace")
    n = [int(re.sub(r"[.,]", "", x)) for x in re.findall(r"(?<![\d.,])\d{1,2}[.,]\d{3}[.,]\d{3}", t)]
    if "ANNUAL" in g: n = [x for x in n if x < 9e6 and re.search("service units", t, re.I)]
    PRINTED[p, int(p[5])] = max(n)
for j in ("issue", "today"):
    U = units(j); print(f"   against ENAV's own printed year-to-date units, January 2018 from {j}:", {p: round(100 * (sum(U[int(p[:4]), m] for m in range(1, 3 * k + 1)) / v - 1), 3) for (p, k), v in PRINTED.items()})
T = rebuild("today"); HT = hardest(T, C)
for k in dict.fromkeys([HT, H]): print("   score with today's January 2018 against", k, "(hardest there by the frozen rule)" if k == HT else "", "|", line(T, C, lambda i: miss(T, i, k)), "| company numbers in:", line(T, C, lambda i: comp(T, i, k)))
print("   average miss of each simple forecast with today's value:", {k: round(st.mean(miss(T, i, k) for i in C), 2) for k in SIMPLE})
print("\n4. SOURCES FOR 2016 AND 2017: as printed at the time against the values used")
used = units("issue")
for t in ("2017_02", "2017_07"): z = {k: 100 * (v / used[k] - 1) for k, v in ISS[t].items() if k[0] in (2016, 2017)}; print(f"   issue {t}: {len(z)} months, widest gap {max(map(abs, z.values())):.2f}%; dated", xlrd.xldate_as_datetime(issue(t)[2].cell_value(0, 12), 0).date())
print("   year's planned units inside the issues equal the sheet's:", {t: abs(issue(t)[1] / PLAN[int(t[:4])] - 1) < 1e-6 for t in ISS})

print("\n5. READING THE COMPANY'S REMARKS: 2025 and 2026 (each alone, then all combinations)")
def swap(T, key, old, new): assert any(a == key and g == old for a, _, g in T); return [(a, p, new if (a == key and g == old) else g) for a, p, g in T]
ALT = {"Q2 2026: 5.1% for 4.1%": ("g", "2026", 4.1, 5.1), "Q1 2025: 7.1% for 7.35%": ("e", "2025Q1", 7.35, 7.1), "Q4 2025: 5.9% for 6.2%": ("g2", "2025", 6.2, 5.9)}
def read(names):
    g, e = GUIDE, EARLY
    for x in names:
        k, a, o, w = ALT[x]
        if k == "e": e = swap(e, a, o, w)
        elif k == "g": g = swap(g, a, o, w)
        else: g = [(p, d, w if (p == a and v == o and d == day("2025-11-12")) else v) for p, d, v in g]
    return rebuild("issue", g, e)
for k in range(4):
    for c in itertools.combinations(ALT, k): X = read(c); w = [miss(X, i, "MAIN") < comp(X, i, H) for i in C]; print(f"   {' + '.join(c) or 'as frozen':75s} {sum(w)} of 23, last 8: {sum(w[-8:])}")
print("   one company number per quarter instead of the closest in hindsight:")
for nm, order in (("early traffic, else guidance for the year", [COMP[2], COMP[0]]), ("early traffic, else guidance still needed in the rest of the year", [COMP[2], COMP[1]]), ("guidance only", [COMP[0]]), ("rest of the year only", [COMP[1]])):
    rv = lambda i: next((miss(F, i, n) for n in order if n in F[i]), miss(F, i, H)); w = [miss(F, i, "MAIN") < rv(i) for i in C]; print(f"      {nm:65s} {sum(w)} of 23, last 8: {sum(w[-8:])}, its miss {st.mean(map(rv, C)):.2f}%")
print("   last 8, our miss less the company number's (points):", {lab(i): round(miss(F, i, "MAIN") - comp(F, i, H), 2) for i in C[-8:]})
