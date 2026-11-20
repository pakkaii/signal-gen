"""Build reported.csv for Far East Hospitality Trust: quarterly RevPAR of the (Singapore) hotel portfolio.

Values were read by hand from the trust's own documents (press releases, business updates and
results presentations, downloaded by get_data.py). Each entry below gives the file and a short phrase
that must appear in that file's text; the script stops if a phrase is missing, so every value can be
traced. Year-on-year (YoY) change is the trust's own stated figure where it gives one ("yoy_stated");
otherwise analyse.py computes it from the levels.

Quarters from 2020 on that were only reported as half-years in text (2Q and 4Q) are taken from the
quarterly RevPAR charts in later presentations (1H 2023 deck: 1Q 2018 to 2Q 2023; FY 2025 deck:
2019 to 4Q 2025). Their chart labels were matched to quarters by checking them against quarters the
trust states in text and against the half-year averages. 2Q 2026 was not found and is left out.
"""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
PDF = os.path.join(DATA, "pdf")
BASE = "https://feht.listedcompany.com/newsroom/"

C23 = "20230728_063253_Q5T_WZFPGSP1NH9AGHU0.3"   # 1H 2023 deck, quarterly chart 1Q 2018 - 2Q 2023
C25 = "20260212_063119_Q5T_FWFJG5T3WWLGLGJE.3"   # FY 2025 deck, quarterly chart 2019 - 4Q 2025
CH23 = "139 143 152 142 140 137 152 141 94 64 67 60 51 52 52 67 59 76 105 128 135 131"

# period_end, RevPAR S$, stated YoY % (None if not stated), release date, file, phrase, note
R = [
    ("2014-03-31", 159, -1.3, "2014-04-29", "20140429_075917_Q5T_1URVPM2NUY6KYW3B.3", "RevPAR for 1Q 2014 was $159, a decrease of 1.3%", ""),
    ("2014-06-30", 150, -10.5, "2014-08-05", "20140805_072243_Q5T_0BBON93POI0I1NYZ.3", "RevPAR for 2Q 2014 was $150, a decrease of 10.5%", ""),
    ("2014-09-30", 160, -3.9, "2014-11-07", "20141107_073101_Q5T_48PI1S7X1UTZKM6X.3", "decreased 3.9% year-on-year to $160 in 3Q 2014", ""),
    ("2014-12-31", 153, -8.0, "2015-02-11", "20150211_073454_Q5T_4QRKKQI5IDDTNTSJ.3", "decreased 8.0% year-on-year to $153 in 4Q 2014", ""),
    ("2015-03-31", 141, -11.0, "2015-04-29", "20150429_073724_Q5T_A512GX198N20AW7J.3", "was $141 in 1Q 2015, 11.0% lower", ""),
    ("2015-06-30", 147, -2.1, "2015-08-06", "20150806_170611_Q5T_6D1FCOJC05A4HIC3.3", "was $147 in 2Q 2015, 2.1% lower", ""),
    ("2015-09-30", 151, -5.6, "2015-11-03", "20151103_074113_Q5T_VBPV8XT2W7A7RI3X.3", "declined 6.0% and 5.6% year-on-year respectively", "level 151 from the deck's RevPAR chart (160 -> 151)"),
    ("2015-12-31", 146, -4.4, "2016-02-24", "20160224_075808_Q5T_A8CWVDM91WTYT4Q0.3", "was $146 in 4Q 2015, 4.4% lower", ""),
    ("2016-03-31", 141, 0.0, "2016-04-27", "20160427_072906_Q5T_ZB8XYQ8IWG4AW7VX.3", "was unchanged at $141 in 1Q 2016", ""),
    ("2016-06-30", 136, -7.5, "2016-07-29", "20160729_074542_Q5T_CUQ3SUTK9ARUSVS7.3", "declined 7.5% year-on-year to $136", "2Q 2016"),
    ("2016-09-30", 142, -5.8, "2016-11-10", "20161110_075024_Q5T_MRTBY7UMVO1DR57Z.3", "declined 5.8% year-on-year to $142", "3Q 2016"),
    ("2016-12-31", 136, -7.3, "2017-02-22", "20170222_074931_Q5T_6ILPMFOZO6PV80R9.3", "declined 7.3% year-on-year to $136", "4Q 2016 (FY 2016 was -5.3% to $139)"),
    ("2017-03-31", 134, -4.6, "2017-05-12", "20170512_073802_Q5T_U9XBBU02LIB2YG3F.3", "decreased 4.6% to $134 in 1Q 2017", ""),
    ("2017-06-30", 134, -1.3, "2017-08-04", "20170804_074605_Q5T_HNQQ01917P1C5RUP.3", "decreased 1.3% to $134 in 2Q 2017", ""),
    ("2017-09-30", 143, 0.4, "2017-11-02", "20171102_074659_Q5T_TFT0MIV5LBUJTVYA.3", "increased 0.4% to $143 in 3Q 2017", ""),
    ("2017-12-31", 132, -2.4, "2018-02-15", "20180215_072423_Q5T_GZLPIIIY9D68FOQH.3", "declined 2.4% year-on-year to $132", "4Q 2017 (FY 2017 was -1.9% to $136)"),
    ("2018-03-31", 139, 3.3, "2018-04-26", "20180426_073751_Q5T_PAVTTP4TKNV1DLVV.3", "grew 3.3% to $139 in 1Q 2018", ""),
    ("2018-06-30", 143, 6.9, "2018-07-31", "20180731_084932_Q5T_HADI0WBF6DK5GU96.3", "grew 6.9% to $143 in 2Q 2018", ""),
    ("2018-09-30", 152, 6.6, "2018-10-30", "20181030_072308_Q5T_H05UY4HNERPO730G.3", "grew 6.6% to $152 in 3Q 2018", ""),
    ("2018-12-31", 142, 7.5, "2019-02-13", "20190213_070643_Q5T_0G8CDQ40MIJUBY3C.3", "grew 7.5% year-on-year to S$142 in 4Q 2018", ""),
    ("2019-03-31", 140, 0.7, "2019-04-25", "20190425_060449_Q5T_JQD4MQAOTPP6ZGGI.3", "improved 0.7% year-on-year to S$140", "1Q 2019"),
    ("2019-06-30", 137, -4.5, "2019-07-30", "20190730_061032_Q5T_I4A6JQQ95OT69RUO.3", "declined by 4.5% to S$137", "2Q 2019 (1H 2019 was -2.1% to S$138)"),
    ("2019-09-30", 152, 0.0, "2019-10-30", "20191030_055946_Q5T_H5L7J9GGYNJC99H8.3", "remained flat year-on-year at S$152", "3Q 2019"),
    ("2019-12-31", 141, -0.6, "2020-02-14", "4Q2020-presentation", "marginally lower year-on-year by 0.6% at S$141", "4Q 2019 (FY 2019 was -1.3% to S$142)"),
    ("2020-03-31", 94, -32.8, "2020-04-30", "20200430_071514_Q5T_JZY0QWG6I9M3351O.1", "lower year-on-year by 32.8% at S$94", "1Q 2020 business update"),
    ("2020-06-30", 64, None, "2023-07-28", C23, CH23, "from quarterly chart in 1H 2023 deck; 1H 2020 results (30 Jul 2020) gave only 1H (S$79)"),
    ("2020-09-30", 67, -55.8, "2020-10-30", "20201030_061144_Q5T_BAORHSPU92KXQA72.1", "declined by 55.8% year-on-year to $67", "3Q 2020 business update"),
    ("2020-12-31", 60, None, "2023-07-28", C23, CH23, "from quarterly chart in 1H 2023 deck; FY 2020 results (11 Feb 2021) gave 2H (S$64) and FY"),
    ("2021-03-31", 51, -45.7, "2021-04-30", "20210430_061433_Q5T_28HB91VIA3L0QAD2.1", "declined by 45.7% year-on-year at $51", ""),
    ("2021-06-30", 52, None, "2023-07-28", C23, CH23, "from quarterly chart in 1H 2023 deck; 1H 2021 results gave only 1H (S$51)"),
    ("2021-09-30", 52, -22.4, "2021-10-29", "20211029_064155_Q5T_NEJJ3I8TMQSEJ0IC.1", "declined by 22.4% year-on-year at $52", "3Q 2021"),
    ("2021-12-31", 67, 11.7, "2022-02-15", "20220215_064331_Q5T_U3ICLRISTAWYMW78.3", "11.7% above 4Q 2020 at $67", ""),
    ("2022-03-31", 59, 15.7, "2022-04-28", "20220428_062529_Q5T_0GOSIVT4V41IA9UQ.1", "increased 15.7% year-on-year to S$59", ""),
    ("2022-06-30", 76, None, "2023-07-28", C23, CH23, "from quarterly chart in 1H 2023 deck; 1H 2022 results gave only 1H (S$67)"),
    ("2022-09-30", 105, 101.9, "2022-10-27", "20221027_062200_Q5T_SD4DX5THI3Y88SJZ.1", "increased 101.9% year-on-year to S$105", ""),
    ("2022-12-31", 128, None, "2023-02-14", "20230214_064512_Q5T_NPZYR75K1ZB17483.3", "RevPAR for 4Q 2022 of S$128", ""),
    ("2023-03-31", 135, 129.2, "2023-04-28", "20230428_061508_Q5T_J3UB29U082PFCGKY.1", "increased 129.2% year-on-year to S$135", ""),
    ("2023-06-30", 131, None, "2023-07-28", C23, "RevPAR for 2Q 2023 of $131", ""),
    ("2023-09-30", 150, 43.6, "2023-10-25", "20231025_062253_Q5T_764CT4LO8FV9AQP0.1", "increased 43.6% year-on-year to S$150", "3Q 2023 (73.4% to S$139 is YTD)"),
    ("2023-12-31", 129, None, "2026-02-12", C25, "128\n129 131", "from quarterly chart in FY 2025 deck; FY 2023 results (14 Feb 2024) gave 2H (S$140)"),
    ("2024-03-31", 144, 6.7, "2024-04-30", "20240430_061822_Q5T_4Z4DI29NRQUU3WOK.1", "grew 6.7% year-on-year to S$144", ""),
    ("2024-06-30", 139, 6.0, "2024-07-30", "20240730_061346_Q5T_E1D2GUF5P78I8AZH.3", "grew 6.0% year-on-year to S$139", "2Q 2024 slide"),
    ("2024-09-30", 154, 2.8, "2024-10-30", "20241030_061936_Q5T_QZ5Z14B2QAHMDRMX.1", "increased by 2.8% year-on-year to S$154", "3Q 2024 (5.1% to S$146 is YTD)"),
    ("2024-12-31", 139, None, "2026-02-12", C25, "135 131 139 139", "from quarterly chart in FY 2025 deck; FY 2024 results (12 Feb 2025) gave 2H (S$147)"),
    ("2025-03-31", 135, -6.0, "2025-04-30", "20250430_063547_Q5T_49B6OSIS1WLAJ4R3.1", "6.0% decline in", ""),
    ("2025-06-30", 131, -5.3, "2025-07-30", "20250730_062137_Q5T_8KNTNV8MA9IYZA7R.3", "4.6% decline in ADR to S$164", "2Q 2025 slide: RevPAR 139 -> 131, (5.3)%; ADR (4.6)%"),
    ("2025-09-30", 148, -4.3, "2025-10-30", "20251030_063743_Q5T_1MHD3DWV8PBU8QN6.1", "ADR moderated to S$171", "3Q 2025 slide: RevPAR 154 -> 148, (4.3)%; ADR (5.4)%; (5.2% to S$138 is YTD)"),
    ("2025-12-31", 140, 0.7, "2026-02-12", C25, "The RevPAR performance for the fourth quarter was 0.7% higher year-on-year", "level from the deck's quarterly chart"),
    ("2026-03-31", 139, 2.5, "2026-04-30", "20260430_064203_Q5T_OLTNB5R7N6N3IGGM.1", "RevPAR increased 2.5% YoY to S$139", "Singapore hotels"),
    ("2026-09-30", 148, 0.0, "2026-10-29", "20261029_064646_Q5T_ZOG3CLZ7498AS3YP.1", "RevPAR remained stable at S$148", "Singapore hotels; slide shows 0.0%"),
]

ann = json.load(open(os.path.join(DATA, "announcements.json"), encoding="utf-8"))
links = {p["file"][:-4]: p["link"] for a in ann for p in a["pdfs"]}

rows = []
for pe, lvl, yoy, rel, f, phrase, note in R:
    txt = open(os.path.join(PDF, f + ".txt"), encoding="utf-8", errors="replace").read()
    flat = " ".join(txt.split())
    ok = all(" ".join(part.split()) in flat for part in phrase.split("\n")) if f != C23 or phrase != CH23 else None
    if f == C23 and phrase == CH23:
        raw = os.popen(f'"C:\\Program Files\\Git\\mingw64\\bin\\pdftotext.exe" -raw "{os.path.join(PDF, f + ".pdf")}" -').read()
        rawflat = " ".join(raw.replace("|", " ").split())
        ok = CH23 in " ".join(re.sub(r"[^\d ]", " ", rawflat).split())
    if not ok:
        raise SystemExit(f"phrase not found for {pe} in {f}: {phrase!r}")
    n = f"Singapore hotel portfolio RevPAR, S$; yoy_stated={'' if yoy is None else yoy}"
    if note:
        n += "; " + note
    rows.append({"period_end": pe, "reported_value": lvl, "release_date": rel,
                 "source_url": links.get(f, BASE + f + ".pdf"), "note": n})

with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["period_end", "reported_value", "release_date", "source_url", "note"])
    w.writeheader()
    w.writerows(rows)
print("rows written:", len(rows))
