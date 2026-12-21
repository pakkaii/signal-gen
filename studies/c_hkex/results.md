# Hong Kong Exchanges and Clearing (HKEX): quarterly revenue from its own turnover and HIBOR (21 December 2026)

**Question.** HKEX runs Hong Kong's stock and derivatives markets. It publishes its daily share-trading value (turnover) every day, and it reports revenue 3 to 8 weeks after each quarter. A large part of its revenue is fees charged on trades. Another part is interest earned on the cash deposits that traders must lodge (margin funds). Do turnover and the Hong Kong interbank interest rate (3-month HIBOR) forecast its revenue?

**Short answer: skip.**
- The method fixed in advance beat "same as last quarter" in **8 of 15 quarters outside 2020 to 2023**. Its average miss was only 6% smaller: **7.0% against 7.4%**.
- Before the last 8 quarters it won 2 of 7 and missed by more than the simple forecast.
- On the quarters the idea scout had not seen it won 4 of 11, again with a larger miss.
- It did well in the last 8 (6 of 8, 5.0% against 8.9%), but 4 of those were seen.

These are forecasts of a reported figure, not investment advice.

**Access.** HKEX's website terms forbid scripted access without its written permission. On 21 December 2026 the owner reported having that permission for this research; the permission itself was not seen. The HKMA allows non-commercial use of its data with credit; HIBOR data is from the Hong Kong Monetary Authority (api.hkma.gov.hk).

**The method** (frozen before any HKEX figure was collected):
- revenue = last quarter's trading and clearing fees × (turnover this quarter ÷ last quarter)
- \+ last quarter's interest income on margin and clearing-house funds × (3-month HIBOR this quarter ÷ last quarter)
- \+ everything else (listing fees, data fees and so on) from the same quarter a year earlier.

**Which revenue figure.**
- The figure is "core business revenue": revenue and other income without the investment income on HKEX's own corporate funds, which swings with markets. This is HKEX's current definition.
- The frozen rule: use it only if it can be worked out for at least 80% of quarters from 2010, otherwise use total revenue. It can be worked out for 55 of 67 (82%).
- That count needed three figures both extractions missed (the 2012 half-year and nine-month corporate investment income, and a Q1 2015 line), which the review found. Before that correction the count was 53 of 67 and the first run used total revenue. That run is kept and shown below.
- HKEX printed core revenue on an older definition from 2020 to mid-2021. The current definition is used throughout, which keeps the series consistent.

| Against 'same as last quarter' (the hardest simple forecast) | Won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023 (from 2010)** | **8 of 15** | **7.0%** | **7.4%** |
| Outside 2020 to 2023, before the last 8 | 2 of 7 | 9.2% | 5.6% |
| Not seen by the scout | 4 of 11 | 8.5% | 7.3% |
| Last 8 quarters (2024Q4 to 2026Q3) | 6 of 8 | 5.0% | 8.9% |
| All scored quarters, 2010 to 2026 | 17 of 29 | 6.4% | 8.4% |

**Only 15 quarters outside 2020 to 2023 can be scored.** In most quarterly reports of 2010 to 2012 and 2016 to 2019, HKEX did not print the interest income on margin and clearing-house funds, so the method cannot be built for those quarters.

## What the side checks show (they cannot change the verdict)

- **Turnover alone, scaling only the fee share of last quarter's revenue:** 24 of 37 outside 2020 to 2023 (65%), miss 30% smaller, and 20 of 33 on quarters not seen. It can be scored on more quarters, because it does not need the interest line.
- **The same method with the "everything else" part taken from last quarter, not a year ago:** 16 of 21 (76%), miss 39% smaller, 12 of 17 not seen. The year-ago choice hurt the fixed method, especially in 2015Q3 (a 24.8% miss). That quarter's revenue also included a one-off HK$445m gain on selling a property.
- **Filling the missing interest line from a combined "investment and sundry income" line** that every report prints (sundry is a few HK$ million): 21 of 32, miss 24% smaller, 17 of 28 not seen.
- **The first run, on total revenue before the corrections:** 14 of 28, miss 11% smaller. It met the caution line only because of the four seen quarters; without them, 10 of 24.

These side forms do better than the fixed method. But they were looked at after the fixed method had been scored, and choosing one now would be hindsight. The simplest, turnover only, could be fixed now and tested forward.

## Checks (`checks.py` → `checks_output.txt`; two independent reviewers)

- **Figures.**
  - Two independent extractions of 77 results announcements (2007 to 2026) agree on all 190 rows.
  - A reviewer matched every value to the PDFs and re-read 15 by hand.
  - Derived quarters agree with every three-month column HKEX printed.
  - Turnover and HIBOR match their source files exactly.
  - Q3 2026 rebuilds to HKEX's printed 7,467m core revenue.
- **Turnover tracks the fee lines** (correlation 0.95), but fees moved only about 0.65% for each 1% change in turnover.
- **Two flaws in `score.py`, which was not edited after its first run:** it also scored 2009, though the frozen period starts in 2010, and it counted quarters with no reported figure as losses. Its own printouts (`score_first_run.txt`, `score_corrected_run.txt`) therefore differ from the official counts above, which come from `checks.py`.
- **Seen quarters.** The scout saw the Q3 2026 release (2025Q3, 2026Q1 to Q3). Its year-to-date figures could also expose 2025Q1 and Q2. Either way, the unseen record fails.
- **Lead.** It is assumed, not measured: the forecast date is taken as 3 days after the quarter ends. Results came 16 to 61 days after that (median 39).
- **Undeclared earlier views.** The scout's log also shows a few undeclared requests: the archive index page, the Stock Connect daily page and a few HIBOR rows. None gives HKEX's quarterly figures.

## Data

- `reported.csv` (`build_reported.py`): figures from HKEX's results announcements on HKEXnews (stock 388), cumulative columns as first published.
  - Two extractions are in `extraction/`; the review's corrections are in `extraction/corrections.csv`.
  - The combined investment-and-sundry lines used only in a side check are in `extraction/combined_lines.csv`.
- `turnover_daily.csv` (`signals.py`): HKEX securities statistics archive, total trading value (HKD), 2005 to November 2026. It includes non-HKD securities from November 2010.
- `hibor_daily.csv`: HKMA daily 3-month HIBOR fixing, 1996 to November 2026. Source: Hong Kong Monetary Authority.
- The two daily series are not published in this repository: HKEX's terms forbid redistribution, and the permission is for research use. `signals.py` rebuilds them from the downloaded files.
- `score.py` → `score_first_run.txt` (total basis, before the corrections), `score_corrected_run.txt`, `periods.csv`, `scores.csv`.
- `get_data.py`, `get.log`, `requests_log.csv`.
