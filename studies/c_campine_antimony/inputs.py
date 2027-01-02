"""Checks the typed tables in data/ (not tracked) against the saved papers, and the 5% rule. Prints counts only, then writes fingerprints to inputs.sha256."""
import csv, hashlib, pathlib, re
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; R = list(csv.DictReader(open(D / "prints.csv", encoding="utf-8")))
flat = lambda s: re.sub(r"(?<=\d)[ .,\u202f\xa0](?=\d)", "", re.sub(r"(?<=\d) (?=\d[.,]?\d)", "", s)); ok = sums = tot = 0
for r in R:
    t = (D / "txt" / (r["where"] + ".txt")).read_text("utf8"); digits = re.sub(r"[ .,\u202f\xa0]", "", t); a, b = int(r["antimony"]), int(r["rest"])
    direct = str(a) in digits and str(b) in digits; total = str(a + b) in digits; group = r["group"] in digits
    ok += direct; sums += total; tot += group
    if not (direct or total) or not group: print("look again:", r["period"], r["foot"], direct, total, group)
print(len(R), "rows: both parts found", ok, "| their sum found", sums, "| group found", tot)
# 5% rule: year-ago columns in later papers against first prints
later = {"2017H1": "interim_financial_report", "2018H1": "2019-interim-financial-report", "2018FY": "Campine_jaarverslag_2019_A4_ENG_WEB", "2019H1": "2020-interim-financial-report", "2019FY": "DEF-ENG", "2020H1": "21-interim-financial-report", "2020FY": "Campine-BE-2021-annual-report_en",
         "2021H1": "22-rep-half-GB", "2021FY": "report-2022-eng-3", "2022H1": "23-rep-half-ENG", "2022FY": "Campine_annual-report-2023", "2023H1": "24-rep-half-ENG-deff", "2023FY": "campine-jaarverslag-2024-a4-eng", "2024H1": "25-rep-half-eng", "2024FY": "campine-jaarverslag-2025-a4-eng-esef-digi", "2025H1": "26-rep-half-eng"}
n = 0
for p, f in later.items():
    r = next(x for x in R if x["period"] == p and x["foot"] == "new"); d = re.sub(r"[ .,\u202f\xa0]", "", (D / "txt" / (f + ".txt")).read_text("utf8")); hit = str(int(r["antimony"]) + int(r["rest"])) in d; n += hit
    if not hit: print("year-ago column differs:", p)
print("year-ago column equals first print:", n, "of", len(later))
with open(H / "inputs.sha256", "w", newline="\n") as g:
    for f in ("prints.csv", "guidance.csv", "flags.csv", "trade.csv", "eurofxref-hist.zip"): g.write(hashlib.sha256((D / f).read_bytes()).hexdigest() + "  " + f + "\n")
