# USS: notes on the collected figures (22 December 2026)

All figures come from USS's own site. Rebuild: `get_data.py` (index, then `files data/list0.txt`, `list1`, `list2`, `list3`), `read_ja_segment.py` (needs pypdfium2), `build_extraction.py`. Checks: `check_extraction.py`.
Every quarter below is a calendar quarter. USS changed its own labels: "FY3/2022" is the year to March 2022, but from November 2022 the slides call the year to March 2027 "FY2026".

## Segment sales and fees (uss_reported.csv)
- 55 quarters, 2013Q1 to 2026Q3, no blanks.
- **Two different "auto auction sales" were printed until May 2016.** The bar chart in the slides included sales to other group companies (50,981 for the year to March 2015). The segment table and USS's plan count outside customers only (50,281). We use the outside-customer series throughout, the one the plan is stated in.
- 2013Q1 to 2016Q1: the English slides do not print that series by quarter, so sales come from the Japanese results reports of the same day (running totals, text and table agree in all 14). Fees come from the slides' running-total charts, read by position on the page; the same numbers are printed again as year-ago bars a year later. Apart from April-June quarters these are differences of running totals (`derived = yes`).
- From 2016Q2: running totals are in a table and the single quarter is printed too (chart, or a table since November 2022). The CSV has the printed quarter. USS cuts decimals, so it is equal to, or 1 below, the difference of running totals. Quarters therefore add up to 0 to 3 less than the printed year.
- No later restatement seen: year-ago and two-year-ago columns from August 2016 on match what was first printed.
- "First printed": the files on the site from before mid-2021 were re-uploaded in July 2021, and five newer slide files carry a file date 9 days to 3 months after their release (2021Q2, 2022Q4, 2024Q2, 2024Q4, 2025Q1). The numbers match the neighbouring releases, but a quiet correction cannot be ruled out.
- `results_date` is the date on the results report. From May 2021, for January-March and July-September quarters, the news page lists the slides (the only place with fees) one or two days later. Segment sales are in the report itself, in Japanese.

## Plans (uss_plan.csv)
- `given_on` is the date of the results report. Full-year segment plan found with every results release from February 2013 to November 2026, except May 2020: USS gave no forecast because of Covid. The first plan for the year to March 2021 came on 3 August 2020.
- **No half-year segment plan was found in any release.** The half-year plan in the November slides is for the whole group only. So plan less quarters reported works for January-March only.
- February releases mostly repeat the November plan. Only February 2025 and February 2026 raised it.
- Up to May 2016 the plan is the last column of the slides' five-year table; after that a slide "Forecast by Business Segment".
- The November and February slides for the year to March 2019 date the first plan "May 8, 2017". The release itself is dated 8 May 2018, so this looks like a misprint.

## Monthly counts (uss_monthly.csv)
- 165 months, no blanks. Months sum to the printed total in all 14 full years (to March 2013 to March 2026). No month changed on the following year's page.
- The quarterly notices published from January 2016 to October 2026 (44 quarters) print the same quarter totals as the sum of our months, so the counts were not revised after first release.

### When the last month's count came out
- Checked for 46 of 55 quarter-ends. **Earliest day 5, latest day 10 after quarter end**; always by day 10.
- 2015Q4 to 2026Q3 (44): dates on USS's news page. Day 10: 10 Jan 2023. Day 9: 9 Jan 2018 and 9 Jan 2024. All others day 5 to 7.
- 2015Q2 (6 Jul 2015) and 2015Q3 (5 Oct 2015): only from the date inside the exchange filing's number, seen in a web search, not opened.
- **2013Q1 to 2015Q1: no date found.** The news pages of those years list no counts. Of the scored quarters this affects only 2015Q1.
- For quarters before 2021 the dates are of the quarterly notice (quarter totals), not of the monthly page.
- The first two months of each quarter: dated from April 2021 only, day 3 to 9 after month end.

### Breaks
- **JAA and HAA Kobe** were bought on 24 August 2017. Slides state that both the counts and the results include them from **October 2017**. July-September 2017 has them in neither. So the jump is in 2017Q4 only, in sales and counts together.
- Counts leave out the motorcycle auctions (JBA), and so do the fee lines from the slides that carry that footnote. Segment sales include JBA, which was first consolidated with the end of December 2015 as its purchase date, so it adds to segment sales from 2016Q1 (USS put the effect at 220 million yen in 2016Q2).
- April 2021: new revenue accounting standard. USS says it had no effect on the statements.
- May 2026: joint Nagoya and Hokuriku auctions are counted as one auction. This changes the number of auctions, not cars. Shikoku is shown apart from HAA Kobe from April 2026; the total is unaffected.
- Fee rises seen while collecting (not a full list): buyer fee for satellite and internet bidders up 1,000 yen from July 2015; completion fee at 17 sites from February 2018, in mid-quarter.
- 5 July 2023: the quarterly notice was corrected the same day; the group total did not change. 11 May 2020: the April 2020 notice was corrected; its totals for the year match our months.
