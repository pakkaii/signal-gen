# Builders FirstSource: do single-family housing starts forecast net sales?

## Verdict

**skip:** single-family starts, in the same quarter or one quarter earlier, did not beat "same growth as last quarter" in any cut. At best (one quarter earlier, merger quarters removed) they were closer in 12 of 35 quarters, with an average miss of 10.2 pp against 7.8 pp for the simple forecast. They also lose on the company's own "core organic" growth, which strips out acquisitions and lumber prices.

## What was tested

- **Figure:** quarterly GAAP net sales, year-on-year change. Current and prior-year values come from the same earnings release.
- **Signal:** US single-family housing starts, not seasonally adjusted, summed over the quarter, against the same quarter a year earlier. Both versions use the values as published the day before each company release.
  - **Same quarter:** starts in the quarter being reported.
  - **Delayed:** starts in the previous quarter (materials are delivered after a start).
- **Periods:** 52 quarters, Q4 2013 to Q3 2026. After the first 8 used for fitting, 41 (same quarter) or 44 (delayed) were tested.

## Data used

| Source | Series | Range | URL | CSV Name? |
|---|---|---|---|---|
| FRED / ALFRED | HOUST1FNSA, single-family starts, not seasonally adjusted, monthly. Latest values, plus 56 past versions as published before each release, and the dates of each Census starts release | 1959 to Oct 2026; versions from Feb 2014 | https://fred.stlouisfed.org/graph/fredgraph.csv?id=HOUST1FNSA and https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=HOUST1FNSA&vintage_date=YYYY-MM-DD | Yes, "FRED" (the data are Census's, "Census economic indicators") |
| SEC EDGAR | Builders FirstSource earnings releases (exhibit 99.1 of each results 8-K) | Feb 2014 to Oct 2026 | https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001316835&type=8-K | Outside source (the company's own filings) |

HOUST1F (seasonally adjusted) was also saved but not used.

## Method

1. Took three-month net sales, and the prior-year value, from each release (`build_reported.py`). From 2020 on, the same script also takes the company's split of growth into core organic sales, acquisitions and commodity (lumber) prices (`data/sales_split.csv`).
2. Summed starts over each quarter, using the version published the day before the release. Revisions are small: on average the first-published and latest year-on-year changes differ by 0.7 pp.
3. Fitted a straight line, sales growth against starts growth, on earlier quarters only (an expanding window, at least 8 quarters), and forecast each next quarter.
4. Simple forecast: "same year-on-year growth as last quarter".
5. Repeated without 2020 to 2023, and without the 8 quarters swamped by two mergers: ProBuild (closed July 2015) and BMC (closed January 2021). Each doubled to tripled sales.

## Results

"pp" is percentage points of year-on-year growth.

| Cut | Starts | Quarters | Starts closer | Avg miss: starts | Avg miss: simple | Correlation |
|---|---|---|---|---|---|---|
| All quarters | same quarter | 41 | 6 (15%) | 60.9 | 21.5 | 0.41 |
| All quarters | delayed | 44 | 9 (20%) | 54.7 | 20.2 | 0.52 |
| Without 2020 to 2023 | same quarter | 24 | 2 (8%) | 60.4 | 17.5 | 0.48 |
| Without 2020 to 2023 | delayed | 27 | 5 (19%) | 52.8 | 15.9 | 0.48 |
| Without merger quarters | same quarter | 32 | 13 (41%) | 11.0 | 8.3 | 0.54 |
| Without merger quarters | delayed | 35 | 12 (34%) | 10.2 | 7.8 | 0.66 |
| Without both | same quarter | 20 | 6 (30%) | 8.3 | 4.9 | 0.59 |
| Without both | delayed | 23 | 7 (30%) | 7.3 | 4.6 | 0.63 |

The delayed version tracks sales a little better (correlation 0.66 against 0.54) but still loses.

## How much acquisitions and lumber explain

The company has given its own split every quarter since Q1 2020, so this can be shown from its disclosures for Q1 2020 to Q3 2026 (27 quarters):

- On average, the part of sales growth that is **not** core volume was 21.9 pp. This part is headline minus core organic: acquisitions including BMC, lumber prices and selling days. Lumber prices alone averaged 9.3 pp; for example, they added 51.8 pp in Q2 2021 and took off 16.2 pp in Q2 2023. Acquisitions other than BMC averaged 3.9 pp.
- The starts forecast's miss moves with that non-volume part (correlation 0.53), so acquisitions and lumber explain roughly half of what goes wrong.
- **Removing them does not rescue the signal.** Forecasting core organic growth directly (16 to 19 test quarters, Q1 2022 to Q3 2026), starts were closer in 2 of 16 quarters (same quarter; average miss 10.8 pp against 5.3 pp) and 6 of 19 (delayed; 8.9 pp against 5.1 pp). The test window is short and was fitted on 2020 to 2021 only. Core organic growth correlates with starts at 0.65 (same quarter) and 0.68 (delayed), but last quarter's growth is a better guide.
- Before 2020 the releases describe commodity effects and "sales volume" in varying words, without a consistent acquisitions figure. That period was not split.

## Lead

- In 50 of 52 quarters, the quarter's last month of starts was out before the company reported. The median gap was 16 days; it was 6 to 8 days in 2014 to 2015 and 34 to 44 days for fourth quarters.
- **No lead in Q3 and Q4 2025:** the shutdown delayed September 2025 starts to 9 January 2026 and December 2025 starts to 18 February 2026, after the company's releases. The lead was only 1 to 2 days in Q1 2026 and Q4 2018.
- The delayed version is complete about three months earlier.
- **Earlier company disclosures:**
  - On 3 February 2016 a preliminary release gave Q4 2015 sales of "approximately $1.45 billion", 14 days after the December starts.
  - On 6 April 2020 the company affirmed Q1 2020 sales "up between 6 to 10 percent" per selling day. That was before the March starts (16 April 2020).
  - Since 2021 it has given full-year sales guidance, which after the Q3 release roughly implies Q4 sales. This was not tested.

## Limits and next steps

- Net sales mix single-family, multi-family and repair work, prices and acquisitions. Starts measure only one volume driver, and sales growth persists from quarter to quarter, which is why the simple forecast is hard to beat.
- Worth trying: starts as an addition to the simple forecast (a two-input fit), or forecasting the company's single-family core organic growth, given since 2022, from starts.
- Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Quarter-by-quarter forecasts are in `data/forecasts_same_quarter.csv` and `data/forecasts_lagged.csv`.
