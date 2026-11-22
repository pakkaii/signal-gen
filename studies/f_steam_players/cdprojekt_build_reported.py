"""Build reported/cdprojekt_reported.csv from the company's own workbook (parsed by cdprojekt_parse_workbook.py
into data/cdprojekt/workbook_long.csv) and the publication dates on the company's result-centre pages.
All values are PLN thousand, exactly as printed by the company; standalone quarters are differences of the
company's cumulative figures where the company does not print the quarter itself. Nothing is estimated."""
import csv, html, os, re
import pandas as pd

D = "data/cdprojekt"
WB = "https://www.cdprojekt.com/en/wp-content/uploads-en/2026/09/key-financial-data-h1-2026.xlsx"
MONTHS = {m: i + 1 for i, m in enumerate(
    "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split())}

# ---- publication dates from the result-centre listing (Polish pages) ----
rel = {}  # (year, kind) -> (date, url)
for y in range(2015, 2027):
    for t in ("quarter", "half-year", "year"):
        p = f"{D}/pl_rc_{y}_{t}.html"
        if not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8").read()
        for a in re.split(r"<article ", s)[1:]:
            a = a.split("</article>")[0]
            b = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", a)))
            m = re.search(r"(\d{1,2}) (\w+) (\d{4})", b)
            title = [x.strip() for x in b.split("|") if x.strip()][1]
            if "III kwartał" in title:
                kind = "Q3"
            elif "I kwartał" in title:
                kind = "Q1"
            elif "półrocze" in title:
                kind = "H1"
            else:
                kind = "FY"
            rel[(y, kind)] = (
                f"{m.group(3)}-{MONTHS[m.group(2)]:02d}-{int(m.group(1)):02d}",
                f"https://www.cdprojekt.com/pl/inwestorzy/centrum-wynikow/?rok-obrotowy={y}&typ-informacji-prasowej={t}")
# The listing shows 10 April 2016 for the 2015 annual report. The company's current report 1/2016
# (publication dates for 2016) gives 10 March 2016, and the files sit in the 2016/03 upload folder.
rel[(2015, "FY")] = ("2016-03-10", "https://www.cdprojekt.com/en/investors/regulatory-announcements/current-report-no-12016/")
CAL_ONLY = {(2015, "FY")}

# ---- cumulative figures by sheet ----
d = pd.read_csv(f"{D}/workbook_long.csv")


def sheet_key(n):
    m = re.match(r"Q(\d)\.?(\d{4})$", n)
    if m:
        return int(m.group(2)), {"1": "Q1", "2": "H1", "3": "9M"}[m.group(1)]
    return (int(n), "FY") if re.match(r"\d{4}$", n) else None


def line_key(l):
    l = l.lower()
    return "total" if l.startswith("sales revenue") else "products" if "product" in l else None


cum = {}  # (series, line, year, kind) -> value ; kind in Q1, H1, 9M, FY, Q3_3m
for r in d.itertuples():
    k = sheet_key(r.sheet)
    lk = line_key(r.line)
    if not k or not lk:
        continue
    y, kind = k
    series = "group" if r.block == "consolidated" else "red" if r.segment == "CD PROJEKT RED" else None
    if not series:
        continue
    m = re.search(r"(\d{2})\.(\d{2})(?:\.\d{4})?\s*-\s*\d{2}\.\d{2}\.(\d{4})", r.period_label)
    if m:
        if int(m.group(3)) != y:
            continue  # prior-year comparative column
        kk = "Q3_3m" if (kind == "9M" and m.group(2) == "07") else kind
    else:
        kk = kind  # 2016 sheets: one unlabelled current column
    cum.setdefault((series, lk, y, kk), float(r.value))

rows = []
QEND = {"Q1": "03-31", "Q2": "06-30", "Q3": "09-30", "Q4": "12-31"}
RELKIND = {"Q1": "Q1", "Q2": "H1", "Q3": "Q3", "Q4": "FY"}


def add(fig, y, q, val, derived, note, src=WB):
    rd, rsrc = rel.get((y, RELKIND[q]), ("", ""))
    rows.append(dict(
        period_end=f"{y}-{QEND[q]}", figure_name=fig, reported_value=int(round(val)), unit="PLN thousand",
        release_date=rd,
        release_date_source=("from calendar" if (y, RELKIND[q]) in CAL_ONLY else "exact") if rd else "",
        derived=derived, source_url=src,
        note=note + (f" Release date from {rsrc}" if rsrc else "")))


def quarters(series, line, fig, years, base):
    for y in years:
        g = lambda k: cum.get((series, line, y, k))
        q1, h1, m9, q3, fy = g("Q1"), g("H1"), g("9M"), g("Q3_3m"), g("FY")
        if q1 is not None:
            add(fig, y, "Q1", q1, "no", f"{base} Workbook sheet for Q1 {y}.")
        if q1 is not None and h1 is not None:
            add(fig, y, "Q2", h1 - q1, "yes: half-year total minus first quarter",
                f"{base} H1 {y} = {h1:.0f}, Q1 = {q1:.0f} (sheets for H1 and Q1 {y}).")
        if q3 is not None:
            chk = ""
            if m9 is not None and h1 is not None and abs((m9 - h1) - q3) >= 1.5:
                chk = f" Note: nine months minus half-year gives {m9 - h1:.0f}, so an earlier quarter was restated."
            add(fig, y, "Q3", q3, "no", f"{base} Three-month column of the Q3 {y} sheet.{chk}")
        elif m9 is not None and h1 is not None:
            add(fig, y, "Q3", m9 - h1, "yes: nine-month total minus half-year", f"{base} 9M {y} = {m9:.0f}, H1 = {h1:.0f}.")
        if fy is not None and m9 is not None:
            add(fig, y, "Q4", fy - m9, "yes: full-year total minus nine months",
                f"{base} FY {y} = {fy:.0f}, 9M = {m9:.0f} (annual and Q3 sheets).")


# 1. main target: CD PROJEKT RED segment, sales of products (licence royalties from game sales; no boxed goods, no GOG)
quarters("red", "products", "red_segment_sales_of_products", range(2016, 2026),
         "CD PROJEKT RED segment, sales of products, as first printed by the company.")
# 2. CD PROJEKT RED segment, total sales revenue (products + services + physical goods)
quarters("red", "total", "red_segment_sales_revenue", range(2016, 2026),
         "CD PROJEKT RED segment, total sales revenue, as first printed by the company (2016 on the 2016 segment "
         "definition; the 2017 reports restated 2016 slightly by folding the holding activity into the segment).")
# 3. group headline revenue including GOG (what the press release led with until 2025)
quarters("group", "total", "group_sales_revenue_incl_gog", range(2015, 2026),
         "Consolidated group sales revenue including the GOG.com store, as first printed by the company.")
# the group Q4 2025 row above would mix scopes (FY 2025 excludes GOG, nine months include it): drop it
rows = [r for r in rows if not (r["figure_name"] == "group_sales_revenue_incl_gog" and r["period_end"] == "2025-12-31")]

# ---- after GOG was sold (agreement 29 Dec 2025) the consolidated continuing-operations figures are the RED business ----
fy25_prod = cum[("group", "products", 2025, "FY")]
fy25_tot = cum[("group", "total", 2025, "FY")]
m9_prod = cum[("red", "products", 2025, "9M")]
m9_tot = cum[("red", "total", 2025, "9M")]
add("red_segment_sales_of_products", 2025, "Q4", fy25_prod - m9_prod, "yes: full-year total minus nine months",
    f"FY 2025 sales of products of continuing operations (GOG shown as discontinued) = {fy25_prod:.0f}, minus CD PROJEKT RED "
    f"segment nine months = {m9_prod:.0f}. The two definitions agree exactly for FY 2024 (790687), Q1 2025 (178069) and "
    "H1 2025 (336075), so the series has no break.")
add("red_segment_sales_revenue", 2025, "Q4", fy25_tot - m9_tot, "yes: full-year total minus nine months (slightly mixed basis)",
    f"FY 2025 continuing-operations revenue = {fy25_tot:.0f}, minus CD PROJEKT RED segment nine months = {m9_tot:.0f}. Mixed "
    "basis: the segment figure includes small services sold to GOG that the continuing-operations figure leaves out "
    "(421 in H1 2025; 3263 in all of 2024), so this quarter may be understated by up to about 1000.")
for fig, line, nm in (("red_segment_sales_of_products", "products", "sales of products"),
                      ("red_segment_sales_revenue", "total", "total sales revenue")):
    q1 = cum[("group", line, 2026, "Q1")]
    h1 = cum[("group", line, 2026, "H1")]
    add(fig, 2026, "Q1", q1, "no",
        f"Consolidated {nm} of continuing operations (GOG sold; the group is now the RED business). Workbook sheet for Q1 2026.")
    add(fig, 2026, "Q2", h1 - q1, "yes: half-year total minus first quarter",
        f"Consolidated {nm} of continuing operations. H1 2026 = {h1:.0f}, Q1 = {q1:.0f}.")

ORDER = ["red_segment_sales_of_products", "red_segment_sales_revenue", "group_sales_revenue_incl_gog"]
rows.sort(key=lambda r: (ORDER.index(r["figure_name"]), r["period_end"]))
os.makedirs("reported", exist_ok=True)
cols = ["period_end", "figure_name", "reported_value", "unit", "release_date", "release_date_source", "derived",
        "source_url", "note"]
with open("reported/cdprojekt_reported.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

out = pd.DataFrame(rows)
print(out.groupby("figure_name").agg(n=("period_end", "size"), first=("period_end", "min"), last=("period_end", "max")))
piv = out.pivot(index="period_end", columns="figure_name", values="reported_value")[ORDER]
piv["release"] = out.drop_duplicates("period_end").set_index("period_end")["release_date"]
print(piv.to_string())
# checks: quarters add up to the printed full year
for fig, series, line in (("red_segment_sales_of_products", "red", "products"),
                          ("red_segment_sales_revenue", "red", "total"),
                          ("group_sales_revenue_incl_gog", "group", "total")):
    for y in range(2015, 2025):
        s = out[(out.figure_name == fig) & out.period_end.str.startswith(str(y))].reported_value.sum()
        fy = cum.get((series, line, y, "FY"))
        if fy is not None and s and abs(s - fy) > 1.5:
            print("CHECK", fig, y, "quarters sum", s, "printed FY", fy)
print("rows without a release date:", int((out.release_date == "").sum()))
