# Genmab DARZALEX royalty: notes on the collected figures

Collected 22 December 2026. No forecast, ratio or comparison was made here.
Files are written by `studies/c_genmab/build_extraction.py`, which also runs the sum checks.

## What is covered

| File | Rows | Gaps |
|---|---|---|
| genmab_reported.csv | 43 quarters, 2016Q1 to 2026Q3 | none |
| jnj_darzalex.csv | 43 quarters, 2016Q1 to 2026Q3 | none |
| genmab_guidance.csv | 52 dated entries for 2016 to 2026 | 4 have no royalty figure (below) |
| usd_dkk.csv | 47 quarters, 2015Q1 to 2026Q3 | none |

## Genmab royalty: what is first-printed

- 2020Q1 to 2026Q3, and the full years 2016 to 2025: read in Genmab's own reports on Quartr.
- 2016Q1 to 2019Q3 running totals: **seen only in web search summaries** of Genmab's own releases. The pages were not opened. Four were checked directly elsewhere: 2018Q1 (309.8) and 2019Q1 (502.2) in the July 2019 US share-listing filing, and the 2019 first half (1,169) and nine months (2,033) as comparatives in the 2020 reports. The rest (2016Q1, first half and nine months; 2017Q1, first half and nine months; 2018 first half and nine months) have no second check, except that quarters are the differences up to a year total that was read.
- The dates of the 2016 to 2019 interim reports also come from web searches.
- These are marked `first_printed=yes` because the text quoted is the original release; the note on each row says it was a search summary.
- Quarters printed alone: every first quarter, 2022Q3, and all second and third quarters from 2023Q2. All others are differences of first-printed running totals. Fourth quarters are never printed alone in the reports read.
- Figures are whole millions, so a difference can be off by 1. 2024Q3 is printed alone as 3,787, while the running totals give 3,786.

## Breaks

1. **Patent correction, January 2024 (affects 2023Q4).** J&J told Genmab it had been overpaying on sales in countries without a patent. Genmab revised past years in its 2023 annual report ([note 1.4](https://web.quartr.com/m/sources/s45462471013)). The 2023 year total is after the correction, while the first-printed nine months are before it. So 2023Q4 = 11,265 - 8,081 = **3,184 mixes two bases** and carries the whole nine-month correction of 81. On the later basis it is 11,265 - 8,000 = 3,265. The file uses 3,184, following the frozen rule.

   | DKK m | First printed | Later |
   |---|---|---|
   | Year 2021 | 6,135 | 6,070 |
   | Year 2022 | 10,056 | 9,966 |
   | 2023Q1 | 1,952 | 1,932 |
   | 2023Q2 | 2,952 | 2,923 |
   | 2023Q3 | 3,177 | 3,145 |
   | Nine months 2023 | 8,081 | 8,000 |

   Quarters up to 2023Q3 are before the correction; 2024Q1 onward are after it.

2. **Halozyme share (injected version).** The nine-month 2020 report says J&J began taking this off in the second quarter of 2020. Genmab's estimates of the amount: 21 in the first nine months of 2020, 80 in 2020, 64 in 2021Q1, 146 in the first half of 2021, 270 in nine months of 2021, 421 in 2021. The first-half 2020 report does not mention it. A web search summary says an arbitration ruling in April 2022 let J&J keep doing so. The 2024Q1 report says the rate of this deduction fell after Halozyme's European patents expired in March 2024.
3. **Deductions where there is no patent.** Named as a separate factor from the 2023 annual report onward.
4. **Exchange rates inside the contract.** Sales outside the US are turned into dollars at a yearly fixed rate (the Currency Hedge Rate). Genmab says this helped 2022 and hurt 2023.
5. **Currency.** Kroner to 2024Q4, US dollars from 2025Q1. Later dollar comparatives: 2024Q1 347, 2024Q2 538, 2024Q3 557, year 2024 2,019, year 2023 1,635.
6. **Other product lines.** Only DARZALEX is used. Total royalties are larger (Arzerra, TEPEZZA, Kesimpta and others).

## J&J sales

- First-printed in J&J's own release table for 38 of 43 quarters.
- 2016Q1 to 2016Q3: comparatives from the release one year later. DARZALEX was not a separate line in the 2016Q2 and 2016Q3 tables. For 2016Q1 a search found no DARZALEX figure, but the table was not opened. Genmab's May 2016 report gave US$ 101.9m for 2016Q1 (search summary), against 101 at J&J.
- 2024Q4: Quartr's copy of the release has no product table. 3,084 is the comparative one year later, and equals the printed year less the first-printed nine months.
- 2025Q3: Quartr's copy of the release has no product table. 3,672 is from J&J's quarterly filing for that quarter, not the release itself.
- Dates: 2020Q2 uses the filing date, 16 July 2020 (Quartr's event date is wrong). 2024Q2 is 17 July 2024 (event), while the filing shows 16 July.

## Guidance

Latest DARZALEX royalty guidance found before each J&J January results day:

| Year | Given | Royalty, m | How it was seen |
|---|---|---|---|
| 2016 | 2016-12-20 | DKK 400-450 | search summary |
| 2017 | 2017-11-29 | DKK 930-1,100 | search summary |
| 2018 | 2018-11-14 (set 2018-02-21) | DKK about 1,750 | figure read; that it was kept, search summary and 2018 annual report |
| 2019 | 2019-11-06 | DKK 3,000 | search summary |
| 2020 | 2020-11-04 | DKK 4,075-4,475 | read |
| 2021 | 2021-11-10 | DKK 5,800-6,200 | read |
| 2022 | 2022-11-09 | DKK 10,000-10,300 | read |
| 2023 | 2023-11-07, repeated 2024-01-10 | DKK 11,300-11,500 | read |
| 2024 | 2024-11-06 | DKK 13,700-14,000 | read |
| 2025 | 2025-11-06 | US$ 2,300-2,400 | read |
| 2026 | 2026-11-05 | US$ about 2,830 | read |

- Single figures (2018, 2019, early 2025, all 2026) have low and high left blank and only the midpoint filled.
- No royalty figure found, left blank: 9 Aug 2016, 2 Nov 2016, 6 Feb 2017 and 28 Jul 2023. None is the latest before a January results day.
- 2025 guidance is printed to one decimal of a billion, so its midpoint (2,350) is coarse.
- Several "kept" entries (May 2016, Nov 2017, Aug and Nov 2018, May 2019) rest on a statement that guidance was unchanged; the royalty figure was not repeated in what was seen.

## Exchange rate

Kroner per dollar = (kroner per euro) / (dollars per euro) for each European Central Bank reference day, then the plain average over the quarter. Source: the copy on disk in `studies/c_airbus/data/eurofxref-hist.zip`, which runs to 20 November 2026. No download was needed.

## Checks

- Genmab quarters sum to the first-printed years for 2016 to 2025; 2024 is 1 over from rounding. 2026 sums to the printed nine months.
- J&J quarters sum exactly to the printed years for 2016 to 2025 and to the printed nine months of 2026.
- Every Genmab report date is after the J&J date for the same quarter.

## Access

- www.genmab.com: robots.txt allows scripts, but the terms page (https://www.genmab.com/terms-of-use) is built in the browser and the saved copy holds no terms text. A web search summary of the US site's legal notice (https://www.us.genmab.com/legal-notice) says downloading is for non-commercial personal use only and that contents may not be copied or reproduced; this is a paraphrase, as the page was not opened. In doubt, the site was not used. Five requests were made to it, all logged in `requests_log.csv`, and no figure came from it.
- ir.genmab.com, GlobeNewswire and SEC pages were not opened. Some appeared in web search results; two guidance rows for 2019 link to GlobeNewswire pages as the citation only.
- Quartr answered "too many requests" several times when many pages were asked for at once. Those reads were sent again after the wait it named.
