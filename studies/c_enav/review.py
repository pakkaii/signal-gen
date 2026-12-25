"""Independent review of the ENAV test. Own code: service units and rates from the raw files in data/, revenue typed again from ENAV's documents.
The study's tables are only compared at the end.   review.py > out_review.txt"""
import csv, datetime as dt, itertools, pathlib, random, statistics as st
import openpyxl, xlrd
H = pathlib.Path(__file__).resolve().parent
M = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
# ---------- 1. inputs
su = {}
for r in openpyxl.load_workbook(H / "data/su_monthly.xlsx", read_only=True)["Data"].iter_rows(min_row=2, values_only=True):
    if r[2] == "Italy": assert (r[0], M[r[1]]) not in su; su[r[0], M[r[1]]] = float(r[3])
rate, plan = {}, {}
for r in csv.DictReader(open(H / "data/unit_rates_sheet.csv", encoding="utf-8")):
    if r["Entity_Name"] == "Italy" and r["Entity_Type"] == "ECZ" and r["Year"] >= "2018": rate[int(r["Year"])] = round(float(r["Unit_Rate_EUR"]), 2); plan[int(r["Year"])] = float(r["SU_UR"])
# year-to-date en-route revenue before the balance, EUR thousand, read by the reviewer in the first paper that printed it (first and third quarter of 2023: read as comparatives a year later)
MINE = {(2023, 1): 123512, (2023, 2): 308379, (2023, 3): 536890, (2023, 4): 694951, (2024, 1): 127873, (2024, 2): 326178, (2024, 3): 567131, (2024, 4): 732228,
        (2025, 1): 149700, (2025, 2): 381503, (2025, 3): 654852, (2025, 4): 846008, (2026, 1): 159848, (2026, 2): 398778, (2026, 3): 690613}
T = {}; rel = {}
for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8")):
    if r["kind"] == "first print": k = int(r["period"][:4]), int(r["period"][5]); T[k] = float(r["ytd_eur_m"]); rel[k] = dt.date.fromisoformat(r["release_date"])
print("1. Year-to-date figures read by the reviewer:", len(MINE), "| different from revenue.csv:", [k for k, v in MINE.items() if abs(v / 1000 - T[k]) > 1e-9] or "none")
Q = {(y, q): v - (T[y, q - 1] if q > 1 else 0) for (y, q), v in T.items()}
sh = lambda k, n: divmod(k[0] * 4 + k[1] - 1 - n, 4); lag = lambda k, n: (sh(k, n)[0], sh(k, n)[1] + 1)
U = lambda k, n=3: sum(su[k[0], 3 * k[1] - 3 + i] for i in range(1, n + 1))
R = {k: Q[k] * 1e6 / U(k) / rate[k[0]] for k in Q}
cut = lambda k: dt.date(k[0], 3 * k[1] + 1, 25) if k[1] < 4 else dt.date(k[0] + 1, 1, 25)
# ---------- 2. forecasts, company numbers typed again (growth %)
GUIDE = [(2024, 6.7, "2024-03-21"), (2024, 10.8, "2024-11-14"), (2025, 6.2, "2025-04-01"), (2025, 7.0, "2025-07-31"), (2025, 6.2, "2025-11-12"), (2026, 3.0, "2025-11-12"), (2026, 4.1, "2026-05-12"), (2026, 5.9, "2026-08-03"), (2026, 7.0, "2026-11-12")]
EARLY = {(2024, 1): 10.6, (2024, 2): 11.9, (2024, 3): 7.9, (2024, 4): 9.8, (2025, 1): 7.35, (2025, 2): 7.1, (2026, 1): 7.6, (2026, 2): 3.0, (2026, 3): 6.7}
def fc(k, guide=GUIDE, early=EARLY):
    y, q = k; L = lag(k, 1); a = lag(k, 4); assert rel[L] < cut(k); d = rate[y] / rate[y - 1]; f = {}
    f["MAIN"] = U(k) * rate[y] * R[L] / 1e6; f["S1"] = U(k) * rate[y] * R[a] / 1e6; f["S2"] = f["S1"] * R[L] / R[lag(L, 4)]; f["S3"] = U(a) * U(k, 2) / U(a, 2) * rate[y] * R[L] / 1e6
    f["last_quarter"] = Q[L]; f["year_ago"] = Q[a]; f["year_ago_x_growth"] = Q[a] * Q[L] / Q[lag(L, 4)]; f["avg_two_years"] = (Q[a] + Q[lag(k, 8)]) / 2
    f["price_only"] = Q[a] * d; f["price_x_last_traffic"] = Q[a] * d * U(L) / U(lag(L, 4)); full = sum(su[y - 1, m] for m in range(1, 13)); f["price_x_plan"] = Q[a] * d * plan[y] / full
    g = [x for x in guide if x[0] == y and dt.date.fromisoformat(x[2]) < cut(k)]
    if g:
        g = max(g, key=lambda x: x[2])[1] / 100; f["price_x_guidance"] = Q[a] * d * (1 + g); done = sum(U((y, j)) for j in range(1, q)); base = sum(U((y - 1, j)) for j in range(1, q))
        f["price_x_guidance_rest"] = Q[a] * d * (full * (1 + g) - done) / (full - base)
    if k in early: f["price_x_company_early_traffic"] = Q[a] * d * (1 + early[k] / 100)
    return f
RIV = ["last_quarter", "year_ago", "year_ago_x_growth", "avg_two_years", "price_only", "price_x_last_traffic", "price_x_plan"]; CO = ["price_x_guidance", "price_x_guidance_rest", "price_x_company_early_traffic"]
C = [(y, q) for y in (2024, 2025, 2026) for q in (1, 2, 3, 4) if (y, q) in Q]; F = {k: fc(k) for k in C}; lab = lambda k: f"{k[0]}Q{k[1]}"
P = {r["period"]: r for r in csv.DictReader(open(H / "periods.csv", encoding="utf-8"))}
print("2. Forecasts rebuilt:", sum(len(v) for v in F.values()), "| different from periods.csv (more than rounding):", [(lab(k), n) for k in C for n, v in F[k].items() if P[lab(k)][n] == "" or abs(float(P[lab(k)][n]) - v) > .051] + [(lab(k), n) for k in C for n in RIV + CO if P[lab(k)][n] and n not in F[k]] or "none")
ms = lambda f, k, n: abs(f[k][n] / Q[k] - 1) * 100; av = lambda v: sum(v) / len(v)
print("   average miss:", {n: round(av([ms(F, k, n) for k in C if n in F[k]]), 2) for n in ["MAIN", "S1", "S2", "S3"] + RIV + CO})
hard = min(RIV, key=lambda n: av([ms(F, k, n) for k in C])); print("   hardest simple forecast:", hard)
def rec(f, v, ks, rival): w = [ms(f, k, v) < rival(f, k) for k in ks]; return f"{sum(w)} of {len(w)}, {av([ms(f, k, v) for k in ks]):.2f}% v {av([rival(f, k) for k in ks]):.2f}%"
simple = lambda f, k: ms(f, k, hard); close = lambda f, k: min(ms(f, k, n) for n in CO if n in f[k]); both = lambda f, k: min(simple(f, k), close(f, k))
for v in ("MAIN", "S1", "S2", "S3"): print(f"   {v}: against simple {rec(F, v, C, simple)}; last 8 {rec(F, v, C[-8:], simple)} | against company number {rec(F, v, C, close)}; last 8 {rec(F, v, C[-8:], close)}")
print("   MAIN against the better of the two:", rec(F, "MAIN", C, both), "| last 8:", rec(F, "MAIN", C[-8:], both))
old = [k for k in sorted(Q) if (2021, 1) <= k <= (2023, 4)]; o = {k: (U(k) * rate[k[0]] * R[lag(k, 1)] / 1e6, Q[lag(k, 4)] * rate[k[0]] / rate[k[0] - 1] * (U(lag(k, 1)) / U(lag(k, 5)))) for k in old}
e = [[abs(x / Q[k] - 1) * 100 for x in o[k]] for k in old]; print(f"   2021 to 2023: {sum(a < b for a, b in e)} of {len(e)}, {av([a for a, _ in e]):.2f}% v {av([b for _, b in e]):.2f}%")
print("   losses to a company number:", {lab(k): (round(ms(F, k, "MAIN"), 2), round(close(F, k), 2)) for k in C if ms(F, k, "MAIN") >= close(F, k)})
# ---------- 3. company remarks the study left out or could have read another way
print("3. Company record (all; last 8) when one entry is read another way")
def alt(name, guide=None, early=None):
    g = GUIDE + (guide or []); f = {k: fc(k, g, {**EARLY, **(early or {})}) for k in C}; w = [ms(f, k, "MAIN") < close(f, k) for k in C]
    print(f"   {name}: {sum(w)} of 11; {sum(w[-8:])} of 8; lost: {[lab(k) for k, x in zip(C, w) if not x]}"); return f
A1 = [(2026, 5.1, "2026-05-13")]; A2 = [(2025, 7.4, "2025-05-14")]
alt("as the study has it")
f = alt("2026 guidance 5.1% on 12 May 2026 ('something that we can take in consideration') instead of the 4.1% budget", A1); print("      Q2 2026: company number misses by", round(ms(f, (2026, 2), "price_x_guidance"), 2), "ours", round(ms(f, (2026, 2), "MAIN"), 2))
alt("2025 guidance 7.4% on 14 May 2025 (plan 6.2% plus the 1.2 points 'by the end of the year')", A2)
alt("first quarter of 2025: 7.1% for the first three months (same call, minute 63) instead of 7.35%", None, {(2025, 1): 7.1})
alt("fourth quarter of 2025: 'an area around 6%' (same call as the 6.2%)", [(2025, 6.0, "2025-11-13")])
alt("fourth quarter of 2025: 5.9%", [(2025, 5.9, "2025-11-13")])
alt("third quarter of 2024: about 9% in service units ('one percentage point more' than flights)", None, {(2024, 3): 9.0})
w = []
for g, a, b, c in itertools.product(([], A1), ([], A2), (7.35, 7.1), (6.2, 6.0, 5.9)):
    f = {k: fc(k, GUIDE + g + a + [(2025, c, "2025-11-13")], {**EARLY, (2025, 1): b}) for k in C}; x = [ms(f, k, "MAIN") < close(f, k) for k in C]; w.append((sum(x), sum(x[-8:])))
print("   range over all mixes:", min(w), "to", max(w))
# ---------- 4. timing
print("4. Ratio always from an earlier report:", all(rel[lag(k, 1)] < cut(k) for k in C), "| smallest gap, days:", min((cut(k) - rel[lag(k, 1)]).days for k in C), "| days from the 25th to the results:", [(rel[k] - cut(k)).days for k in C], "middle", st.median((rel[k] - cut(k)).days for k in C))
print("   days left if the third month came only on the last day of the next month:", [(rel[k] - (dt.date(cut(k).year, cut(k).month, 28) + dt.timedelta(days=4)).replace(day=1) + dt.timedelta(days=1)).days for k in C])
g = {2023: (648.162, 7.2), 2025: (732.228, 15.5)}; f = {}
for y, (b, p) in g.items():
    x = b * (1 + p / 100); r = (x - T[y, 3]) * 1e6 / U((y, 4)) / rate[y]; k = (y + 1, 1); f[k] = {**F[k], "MAIN": U(k) * rate[y + 1] * r / 1e6}; print(f"   Q1 {y + 1} with the year's figure rebuilt from the call's rounded growth ({p}%): miss {ms(f, k, 'MAIN'):.2f}% instead of {ms(F, k, 'MAIN'):.2f}%, company number {close(f, k):.2f}%")
def follow(n):
    s = xlrd.open_workbook(H / f"data/{n}.xls").sheet_by_name("italy_li"); b = [x for x in s.row_values(0) if isinstance(x, float)][0]; out = {}
    for c in range(s.ncols):
        h = str(s.cell_value(2, c)).split()
        if len(h) == 2 and h[1] == "Actual" and h[0].isdigit():
            for r in range(4, 16):
                if isinstance(s.cell_value(r, c), float): out[int(h[0]), r - 3] = s.cell_value(r, c)
    return xlrd.xldate_as_datetime(b, 0).date(), out
I = {n: follow(n) for n in ("mon_2025_08", "mon_2025_12", "mon_2026_02", "mon_2026_08", "mon_2026_09", "mon_2026_11")}
for n, (d, v) in I.items(): t = max(v); print(f"   {n}: dated {d}, newest month {t[0]}-{t[1]:02d}, {(d - (dt.date(t[0], t[1], 28) + dt.timedelta(days=4)).replace(day=1)).days + 1} days after it ended; largest gap to the dashboard file {max(abs(v[k] / su[k] - 1) for k in v if k in su) * 100:.2f}%")
new = {**I["mon_2025_12"][1], **I["mon_2026_11"][1]}; print("   months of the current year in older issues changed later:", sum(abs(v[k] - new[k]) > .5 for n, (d, v) in I.items() if n not in ("mon_2025_12", "mon_2026_11") for k in v if k[0] == max(v)[0]), "of", sum(k[0] == max(v)[0] for n, (d, v) in I.items() if n not in ("mon_2025_12", "mon_2026_11") for k in v))
print("   counted quarters whose third month is in an issue dated by the 25th:", [lab(k) for k in C if any(d <= cut(k) and (k[0], 3 * k[1]) in v for d, v in I.values())])
# ---------- 5. what the public files give away
print("5. Dashboard service units, quarter sums, given exactly in periods.csv:", all(abs(float(P[lab(k)]["service_units"]) - U(k)) < .51 for k in C), "| first-two-month growth can be worked back from S3 / MAIN to within", round(max(abs(float(P[lab(k)]["S3"]) / float(P[lab(k)]["MAIN"]) * U(k) / U(lag(k, 4)) - U(k, 2) / U(lag(k, 4), 2)) for k in C) * 100, 2), "points")
z = {k: [abs(U(k) * rate[k[0]] * R[lag(k, n)] / 1e6 / Q[k] - 1) * 100 for n in (1, 4)] for k in old}
for a, b in (((2021, 1), (2023, 4)), ((2022, 3), (2023, 4)), ((2023, 1), (2023, 4))): v = [z[k] for k in old if a <= k <= b]; print(f"   before 2024, {lab(a)} to {lab(b)}: main {av([x for x, _ in v]):.2f}%, year-ago ratio {av([y for _, y in v]):.2f}%, year-ago ratio closer in {sum(y < x for x, y in v)} of {len(v)}")
random.seed(7); w = [[sum(abs(F[k]["MAIN"] * (1 + random.gauss(0, .01)) / Q[k] - 1) * 100 < r(F, k) for k in C) for r in (simple, close)] for _ in range(5000)]
print("6. 1% random error: middle wins", [st.median(x) for x in zip(*w)])
k = (2026, 4); a = (2025, 4); x = U(a) * U(k, 2) / U(a, 2) * rate[2026] / 1e6; print("   Q4 2026 from October and November:", round(x * R[2026, 3], 1), "or", round(x * R[a], 1), "| year ago", round(Q[a], 1))
