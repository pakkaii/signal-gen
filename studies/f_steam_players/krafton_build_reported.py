"""Write reported/krafton_reported.csv: Krafton's PC platform revenue by quarter (KRW billion).

Hand-collected: every row carries its own source and a plain statement of how sure it is.
Krafton's own site (www.krafton.com, where the earnings decks with the five-quarter platform
table live) answers HTTP 403 to scripts, and the Korean filing viewer (DART) bars scripts in
robots.txt, so the only company-owned sources a script could read were the press room
(press.krafton.com) and one Japanese release on PR Times. The rest comes from news reports of
the company's release, and is marked.
Verification levels used in the note column:
  COMPANY    = read directly in a Krafton release (press room / PR Times)
  NEWS       = read directly in a news report of the release (URL given)
  UNVERIFIED = seen only in a web-search summary of a news report or of the company deck;
               the page itself was not read. Confirm by hand in the deck on krafton.com.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "reported", "krafton_reported.csv")
PR = "https://press.krafton.com/"
IR = "https://www.krafton.com/en/ir/ (earnings deck; site blocks scripts, read by hand)"
Q, FY, H1 = "pc_revenue_quarter", "pc_revenue_full_year", "pc_revenue_half_year"
U = "KRW billion"

# period_end, figure, value, release_date, release_date_source, derived, source_url, note
R = [
 ("2021-03-31", Q, 66.0, "", "unknown (before the August 2021 listing; no quarterly release)",
  "yes: full-year 2021 (399.0) minus Q2, Q3 and Q4 2021",
  "https://www.venturesquare.net/848576",
  "UNVERIFIED in part: depends on the unverified Q2 2021 value. Cross-check: Q1 2022 (106.1) was described as up 61% on the year, which gives 65.9."),
 ("2021-06-30", Q, 88.6, "2021-08-12", "from the date printed on the company's 2Q21 deck as shown in a web-search result (not read directly)",
  "no", IR,
  "UNVERIFIED: web-search summary of the company's 2Q21 earnings deck (PC KRW 88.6bn, up 23.1% on the year). First results after the 10 August 2021 listing."),
 ("2021-09-30", Q, 129.5, "2021-11-11", "exact (news report published the same day)",
  "no", "https://www.inven.co.kr/webzine/news/?news=264758",
  "NEWS: Inven report of the results call, 11 Nov 2021: PC 1,295 (KRW 100 million), up 112% on the year."),
 ("2021-12-31", Q, 114.9, "2022-02-10", "exact (company press room release dated 10 Feb 2022; news report of 11 Feb gives the PC figure)",
  "no", "https://www.venturesquare.net/848576",
  "NEWS: Q4 PC 1,149 and full-year PC 3,990 (KRW 100 million)."),
 ("2021-12-31", FY, 399.0, "2022-02-10", "exact (company press room release dated 10 Feb 2022)",
  "no", "https://www.venturesquare.net/848576", "NEWS: full-year 2021 PC 3,990 (KRW 100 million)."),
 ("2022-03-31", Q, 106.1, "2022-05-12", "estimated: English press room posting is dated 13 May 2022; the Korean release is believed to be 12 May 2022 (not confirmed)",
  "no", PR + "KRAFTON-INC-REPORTS-RECORD-REVENUE-OF-4057-MILLION-USD-FOR-Q1-2022",
  "UNVERIFIED in won: the company release read directly gives PUBG PC sales only in dollars (USD 82.3 million, up 61%). The won figure 1,061 (KRW 100 million) is from a web-search summary of the Korean release. Cross-check: Q1 2023 (178.5) was reported as up 68%, which gives 106.3."),
 ("2022-06-30", Q, 88.6, "2022-08-11", "exact (company press room release and news report both dated 11 Aug 2022)",
  "yes: Q3 2022 (131.1) divided by 1.48, because the company said Q3 was up 48% on Q2; rounding of the percentage leaves about +/-0.3",
  PR + "KRAFTON-INC-REPORTS-Q3-2022-REVENUE-OF-4338-BILLION-KRW-3204-MILLION",
  "UNVERIFIED, APPROXIMATE: no source gave the Q2 2022 PC figure in won. Not a reported number."),
 ("2022-09-30", Q, 131.1, "2022-11-10", "exact (Korean news report 10 Nov 2022 17:36; English press room posting dated 11 Nov 2022)",
  "no", PR + "KRAFTON-INC-REPORTS-Q3-2022-REVENUE-OF-4338-BILLION-KRW-3204-MILLION",
  "COMPANY: 'PUBG: BATTLEGROUNDS on PC ... increasing 48% QoQ to 131.1 billion KRW'. A news report (https://dealsite.co.kr/articles/94271) gives the same figure as the PC platform line."),
 ("2022-12-31", Q, 139.2, "2023-02-08", "exact (news reports 8 Feb 2023; English press room posting dated 9 Feb 2023)",
  "yes: full-year 2022 (465.0) minus Q1, Q2 and Q3 2022; inherits the uncertainty of Q1 and Q2",
  PR + "KRAFTON-INC-REPORTS-2022-SALES-OF-1854-TRILLION-KRW-147-BILLION-USD",
  "UNVERIFIED, APPROXIMATE. Cross-check: Q4 2023 (167.1) was reported as up 20.1% on the year, which gives 139.1. Includes PC sales of The Callisto Protocol (released 2 Dec 2022)."),
 ("2022-12-31", FY, 465.0, "2023-02-08", "exact (news reports 8 Feb 2023; English press room posting dated 9 Feb 2023)",
  "no", PR + "KRAFTON-INC-REPORTS-2022-SALES-OF-1854-TRILLION-KRW-147-BILLION-USD",
  "COMPANY: '465 billion KRW ... in PC sales, up 17% YoY'."),
 ("2023-03-31", Q, 178.5, "2023-05-09", "exact (company press room release and news report both dated 9 May 2023)",
  "no", "https://news.bizwatch.co.kr/article/mobile/2023/05/09/0038",
  "NEWS: PC 1,785 (KRW 100 million), up 68% on the year. The company release says PC was 33% of total sales of 538.7."),
 ("2023-06-30", Q, 117.0, "2023-08-09", "exact (company press room release dated 9 Aug 2023)",
  "no", IR,
  "UNVERIFIED: web-search summary of a review article (PC 1,170, mobile 2,449, console 190, other 61 in KRW 100 million). Cross-check: the four 2023 quarters add to the full-year 583.9."),
 ("2023-09-30", Q, 121.3, "2023-11-07", "exact (company press room release dated 7 Nov 2023)",
  "no", IR,
  "UNVERIFIED: web-search summaries (PC and console together 1,333; PC 1,213). Also matched one read of a third-party copy of the company's 3Q24 deck on investgame.net, whose terms forbid automated access, so it was not fetched again. Cross-check: Q4 2023 was reported as up 37.8% on Q3, which gives 121.3."),
 ("2023-12-31", Q, 167.1, "2024-02-08", "exact (company press room release and news report both dated 8 Feb 2024)",
  "no", "https://www.gamevu.co.kr/news/articleView.html?idxno=31103",
  "NEWS: PC 1,671 (KRW 100 million), up 37.8% on the quarter and 20.1% on the year."),
 ("2023-12-31", FY, 583.9, "2024-02-08", "exact (company press room release and news report both dated 8 Feb 2024)",
  "no", "https://www.gamevu.co.kr/news/articleView.html?idxno=31103", "NEWS: full-year 2023 PC 5,839 (KRW 100 million), up 25.6%."),
 ("2024-03-31", Q, 243.7, "2024-05-08", "exact (company press room release dated 8 May 2024)",
  "no", PR + "KRAFTON-achieves-record-high-sales-of-6659-billion-KRW-3904M-GBP-in-1Q",
  "UNVERIFIED split: the company release read directly gives PC and console together (255.2). PC 2,437 and console 115 (KRW 100 million) are from web-search summaries of Korean news. Cross-check: the four 2024 quarters add to the full-year 941.9."),
 ("2024-06-30", Q, 191.3, "2024-08-12", "exact (company press room release dated 12 Aug 2024)",
  "no", IR,
  "UNVERIFIED: web-search summary of Korean news (mobile 4,999, PC 1,913, console 88, other 70 in KRW 100 million); the company release read directly gives no platform figures."),
 ("2024-09-30", Q, 274.3, "2024-11-07", "exact (company press room release dated 7 Nov 2024)",
  "no", IR,
  "UNVERIFIED: web-search summary of a broker note (PC 2,743, up 126.1% on the year and 43.4% on the quarter); the company release read directly gives no platform figures."),
 ("2024-12-31", Q, 232.6, "2025-02-11", "exact (company press room release and news reports dated 11 Feb 2025)",
  "no", IR,
  "UNVERIFIED: web-search summary of Korean news (PC 2,326, up 39.2%). Cross-check: Q4 2025 (287.4) was reported by the company as up roughly 24%, which gives about 232."),
 ("2024-12-31", FY, 941.9, "2025-02-11", "exact (news report 11 Feb 2025 17:53)",
  "no", "https://m.inven.co.kr/webzine/wznews.php?site=pc&l=150664&p=37&idx=302957",
  "NEWS: full-year 2024 PC 9,419 (KRW 100 million), up 61%."),
 ("2025-03-31", Q, 323.5, "2025-04-29", "exact (company press room release dated 29 Apr 2025)",
  "no", PR + "KRAFTON-ACHIEVES-RECORD-HIGH-QUARTERLY-SALES-IN-Q1-2025",
  "COMPANY: 'PC (323.5B KRW)'. Includes the first four days of inZOI early access (released 28 March 2025)."),
 ("2025-06-30", H1, 543.2, "2025-07-29", "exact (company press room release dated 29 Jul 2025)",
  "no", PR + "KRAFTON-ACHIEVE-RECORD-HIGH-REVENUE-IN-THE-FIRST-HALF-OF-2025",
  "COMPANY: 'KRW 543.2 billion from PC' for the first half."),
 ("2025-06-30", Q, 219.7, "2025-07-29", "exact (company press room release dated 29 Jul 2025)",
  "yes: first-half 2025 (543.2) minus Q1 2025 (323.5)",
  PR + "KRAFTON-ACHIEVE-RECORD-HIGH-REVENUE-IN-THE-FIRST-HALF-OF-2025",
  "COMPANY (derived). Cross-check: Q2 2026 (560.4) was reported as up 155.1%, which gives 219.7."),
 ("2025-09-30", Q, 353.9, "2025-11-04", "exact (company press room release dated 4 Nov 2025)",
  "no", PR + "KRAFTON-RECORDS-QUARTERLY-REVENUE-OF-KRW-8706-BILLION-IN-Q3-2025",
  "COMPANY: 'PC (KRW 353.9 billion)'."),
 ("2025-12-31", Q, 287.4, "2026-02-09", "exact (company press room release dated 9 Feb 2026)",
  "no", PR + "KRAFTON-RECORDS-ANNUAL-REVENUE-OF-KRW-33266-TRILLION-IN-2025",
  "COMPANY: 'fourth quarter PC revenue reached KRW 287.4 billion'. Includes MIMESIS (early access from 27 Oct 2025)."),
 ("2025-12-31", FY, 1184.6, "2026-02-09", "exact (company press room release dated 9 Feb 2026)",
  "no", PR + "KRAFTON-RECORDS-ANNUAL-REVENUE-OF-KRW-33266-TRILLION-IN-2025",
  "COMPANY: 'KRW 1.1846 trillion from PC'. The four 2025 quarters add to 1,184.5."),
 ("2026-03-31", Q, 363.9, "2026-04-30", "exact (news report 30 Apr 2026; the company's Japanese-language release followed on 11 May 2026)",
  "no", "https://prtimes.jp/main/html/rd/p/000000380.000082433.html",
  "COMPANY: Krafton Japan's release on PR Times, 'PC 3,639' (KRW 100 million). Same figure in https://www.invenglobal.com/articles/21490/ on 30 Apr 2026. The English release is not in the press room."),
 ("2026-06-30", Q, 560.4, "2026-07-29", "exact (news report 29 Jul 2026; results call the same day at 16:00 Korea time)",
  "no", "https://www.invenglobal.com/articles/24249/krafton-reports-73-revenue-growth-in-first-half-subnautica-2-sees-stable-launch",
  "NEWS: 'PC Q2: KRW 560.4 billion (+155% YoY)'. Subnautica 2 early-access launch quarter (5 million units in 22 days). The company's English release is no longer in the press room (HTTP 404 on 22 Nov 2026)."),
 ("2026-09-30", Q, 238.9, "2026-11-10", "exact (company press room release dated 10 Nov 2026)",
  "no", PR + "KRAFTON-ANNOUNCES-THIRD-QUARTER-2026-RESULTS",
  "COMPANY: 'KRW 238.9 billion from PC (-32.5% YoY)'."),
]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["period_end", "figure_name", "reported_value", "unit", "release_date",
                "release_date_source", "derived", "source_url", "note"])
    for pe, fig, val, rd, rds, der, url, note in R:
        w.writerow([pe, fig, "%.1f" % val, U, rd, rds, der, url, note])

q = {r[0]: r[2] for r in R if r[1] == Q}
print(len(q), "quarters,", sum(1 for k in q if not ("2020" <= k[:4] <= "2023")), "outside 2020 to 2023")
for y, fy in [(r[0][:4], r[2]) for r in R if r[1] == FY]:
    s = sum(v for k, v in q.items() if k[:4] == y)
    print(y, "sum of quarters %.1f" % s, "full year %.1f" % fy, "difference %.1f" % (s - fy))
