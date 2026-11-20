# Avis Budget Group: does the car rental price index forecast Americas revenue per day?

## Verdict

**build with caution:** the price index forecast had a smaller average miss than the simple forecast, with and without 2020 to 2023, but it was closer in only 64% of quarters (25 of 39, and 14 of 22 without 2020 to 2023), short of the 70% needed for "worth building".

## What was tested

- **Figure:** Avis's Americas revenue per day (RPD: rental revenue divided by days rented), year-on-year change, as printed in each quarterly earnings release. Both the current and the year-earlier value come from the same release, so the 2018 switch from "time and mileage" RPD to total RPD does not break the series.
- **Signal:** the US consumer price index (CPI) for car and truck rental, not seasonally adjusted, averaged over the quarter's three months, against the same months a year earlier.
- **Periods:** 47 quarters, Q1 2015 to Q3 2026. The first 8 are used only to fit, so 39 quarters are tested (Q1 2017 to Q3 2026).

## Data used

| Source | Series | Range | URL | CSV Name? |
|---|---|---|---|---|
| BLS public API v1 (keyless) | CUUR0000SETA04, CPI car and truck rental, not seasonally adjusted (CUSR0000SETA04, seasonally adjusted, also saved) | Jan 2005 to Oct 2026, monthly | https://api.bls.gov/publicAPI/v1/timeseries/data/ | Yes, "BLS data" |
| ALFRED (FRED's archive) | Release dates of the all-items CPI (CPIAUCNS), used to date each car rental CPI release | 2005 to 2026 | https://alfred.stlouisfed.org/series/downloaddata?seid=CPIAUCNS | Yes, "FRED" |
| SEC EDGAR | Avis earnings releases (exhibit 99.1 of each results 8-K) | Oct 2014 to Nov 2026 | https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000723612&type=8-K | Outside source (the company's own filings) |

FRED does not carry this index: `fredgraph.csv?id=CUUR0000SETA04` returns "not found", and FRED's search lists no car and truck rental CPI. So the series came from the BLS API instead. The BLS bulk download site (download.bls.gov) refused the script, and that was not worked around. The not-seasonally-adjusted CPI is not revised after release, so the values used are what was public at the time.

## Method

1. Took Americas RPD for the three months, and the year-earlier value, from each release (`build_reported.py`, `reported.csv`).
2. Averaged the CPI index over each quarter and compared it with the same months a year earlier. October 2025 was never published (US government shutdown), so Q4 2025 uses November and December only.
3. Fitted a straight line, RPD change against CPI change, on all earlier quarters only (an expanding window, at least 8 quarters), and used it to forecast each next quarter.
4. Simple forecast: "same year-on-year change as last quarter".
5. Repeated with 2020 to 2023 left out of both fitting and testing.
6. Dated each quarter's final CPI month by the first CPI release after the quarter ended, and compared it with Avis's release date.

## Results

"pp" is percentage points of year-on-year growth.

| | Quarters tested | Price index closer | Average miss: price index | Average miss: simple | Correlation |
|---|---|---|---|---|---|
| All quarters | 39 | 25 (64%) | 2.6 pp | 6.0 pp | 0.98 |
| Without 2020 to 2023 | 22 | 14 (64%) | 1.6 pp | 2.0 pp | 0.57 |

Correlation measures how closely the two changes move together (1 = in lockstep). It is 0.98 over all 47 quarters and 0.57 without 2020 to 2023.

What the numbers say:

- **The direction is right and the big moves are caught.** In 2021 the index rose 93% year on year in Q2, when Avis's RPD rose 68%. The simple forecast missed that quarter by 56 pp and the price index by 11 pp. Most of the "all quarters" advantage comes from 2020 to 2022.
- **In normal years the edge is small.** Outside the pandemic years Avis's RPD moves only about a fifth to three quarters as much as the index (the fitted slope runs from 0.2 to 0.75). In 2024 the index fell 7% to 11% while Avis's RPD fell 1% to 6%. The fit corrects for this only slowly.
- **Partly a coin toss quarter by quarter:** 64% wins in both cuts.

## Lead

- The quarter's last CPI month was published before Avis's release in all 47 quarters. The median gap was 21 days, the shortest 3 days (Q3 2025, when the shutdown delayed the September CPI to 24 October 2025) and the longest 40 days (fourth quarters, which Avis reports in February).
- **Earlier company disclosures checked:** there are no monthly figures. From 2014 to 2018, Avis gave full-year Americas pricing guidance (for example "pricing expected to be largely unchanged"), which is a full-year range, not the quarter's figure. On 23 April 2020 a preliminary release gave a total-company RPD range of $50 to $51 for Q1 2020. That was after the March CPI (10 April 2020), and it was total company, not Americas. So the company does not publish the figure before the signal is complete.

## Limits and next steps

- The index measures prices quoted to US consumers. Avis's Americas figure also includes Canada and Latin America, corporate and contract rates, and exchange rates, which is one reason the slope is well below 1.
- 22 quarters outside the pandemic is a small sample. A 14 to 8 split is not clearly better than chance.
- Worth trying: a fit on 2015 to 2019 and 2024 onward only, a check of whether Hertz's Americas RPD tracks the same index, or monthly index data within the quarter to forecast before the quarter ends.
- Scripts: `get_data.py` (downloads), `build_reported.py` (writes `reported.csv`), `analyse.py` (prints the results; quarter-by-quarter forecasts in `data/forecasts.csv`).
