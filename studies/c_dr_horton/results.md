# D.R. Horton: do resale pending sales, Zillow new-home sales or Lennar's orders forecast net sales orders?

## Verdict

**build with caution:** only Redfin's pending sales in D.R. Horton's states, used to adjust last quarter's growth, beat the simple forecast on average (miss 11.3 against 12.5 points; 5.5 against 6.2 without 2020 to 2023). It won only 21 of 39 quarters, and the gain is not statistically clear. Zillow, Lennar and the combinations did not beat the simple forecast.

**Recorded in `ideas.csv` as skip (review note, 20 Nov 2026).**
- **Selection.** The one version that beat the simple forecast was the best of six. Its edge was small (t 1.5) and it won only about half the quarters, so it is more likely luck than signal.
- **Pitfall confirmed.** In 14 of 48 quarters, resale and D.R. Horton's orders moved in opposite directions, the opposite of what the idea assumed.
- **Terms.** Redfin's Terms of Use forbid automated downloading without permission, so `get_data.py` no longer fetches the Redfin files. Download them by hand to rerun.

## What was tested

- **Figure:** year-on-year growth in D.R. Horton's quarterly net sales orders (homes contracted, minus cancellations). 48 quarters, from the quarter ending Dec 2014 (fiscal 2015 Q1) to Sep 2026.
- **Simple forecast:** same growth as last quarter.
- **Signals**, year on year:
  1. Redfin pending sales (homes going under contract), summed over the quarter, for the US and for 15 states in D.R. Horton's sun-belt regions.
  2. Zillow's US new construction sales count.
  3. Lennar's new orders for its quarter ending one month earlier.
  4. Combinations of these.

## Data used

- **D.R. Horton and Lennar earnings releases**, SEC EDGAR 8-K exhibit 99.1 (CSV: EdgarTools / SEC EDGAR, fetched directly): orders in homes and release dates, 2013 to 2026. One URL per value is in `reported.csv` and `data/lennar_orders.csv`.
- **Redfin Data Center** (CSV Name): pending sales, monthly, not seasonally adjusted, national and states, Jan 2012 to Oct 2026. Files: `https://redfin-public-data.s3.us-west-2.amazonaws.com/redfin_data_center/housing_market/monthly/country.csv` and `all_states.csv`. The old `redfin_market_tracker/*.tsv000.gz` paths now return "forbidden".
- **Zillow Research data** (CSV Name): new construction sales count, raw, US row, Jan 2018 to Sep 2026. File: `https://files.zillowstatic.com/research/public_csvs/new_con_sales_count_raw/Metro_new_con_sales_count_raw_uc_sfrcondo_month.csv`.
- **D.R. Horton fiscal 2025 10-K:** the states in each reporting region.

**Terms.**
- **Redfin:** the Data Center pages carry no licence or citation note. Redfin's general Terms of Use (redfin.com/about/terms-of-use) limit use to personal, non-commercial purposes, forbid redistribution, and forbid scraping or automated crawling without written permission. So "free with attribution" in `open-signal-sources.csv` is not confirmed. Here, the files behind the download button were fetched once each, for a private study. Ask Redfin before running a regular pipeline.
- **Zillow:** its public-data page says the data is free for public use, consistent with its Terms of Use, with "proper and clear attribution of all data to Zillow". zillow.com refused automated page reads (HTTP 403), so its full Terms of Use were not read. The CSV itself downloads normally.

## Method

1. Took each quarter's orders, and the first date they were published, from the releases.
2. Built the signals:
   - **Redfin:** the quarter's three months.
   - **Zillow:** the first two months only. Each month appears about six weeks after it ends (September 2026 on 16 Nov, after D.R. Horton's 29 Oct release).
   - **Lennar:** four quarters in 2018 were dropped, because the CalAtlantic merger inflates their growth.
3. Fitted two links on earlier quarters only (an expanding window, at least 8 quarters):
   - **Level:** growth = a + b × signal growth.
   - **Change:** last quarter's growth plus b × the change in signal growth.
4. Compared each with the simple forecast, with and without 2020 to 2023. "t" is a rough significance test of the smaller miss; about 2 or more would be convincing.

Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Output: `data/analyse_output.txt`.

## Results

Correlation (how closely two series move together, from −1 to +1) with D.R. Horton's growth:

| Series | Correlation |
|---|---|
| Redfin US | +0.48 |
| Redfin states | +0.51 |
| Zillow | +0.42 |
| Lennar | +0.44 |
| Last quarter's own growth | +0.67 |

Average miss, in percentage points of growth. "Wins" counts the quarters where the signal was closer.

| Signal (change link) | All: wins | Miss, signal vs simple | t | Without 2020-23: wins | Miss, signal vs simple |
|---|---|---|---|---|---|
| Redfin, D.R. Horton states | 21 of 39 | 11.3 vs 12.5 | 1.5 | 13 of 23 | 5.5 vs 6.2 |
| Redfin, US | 21 of 39 | 11.6 vs 12.5 | 1.2 | 9 of 23 | 5.7 vs 6.2 |
| Zillow new construction | 9 of 22 | 16.1 vs 15.4 | −0.9 | 3 of 6 | 11.0 vs 8.5 |
| Lennar new orders | 16 of 33 | 15.2 vs 14.2 | −1.8 | 10 of 17 | 8.1 vs 7.4 |
| Redfin US + Lennar | 16 of 32 | 14.5 vs 14.6 | 0.1 | 9 of 16 | 7.9 vs 7.7 |
| Redfin + Zillow + Lennar | 10 of 20 | 12.0 vs 13.5 | 0.7 | 1 of 4 | 10.3 vs 7.6 |

The level link did worse for every signal. For example, Redfin US won 20 of 39 with a miss of 14.2 against 12.5, and Lennar won 14 of 35 with 16.2 against 13.5.

**The pitfall shows clearly.** In 14 of 48 quarters, resale contracts and D.R. Horton's orders moved in opposite directions. From April to December 2023, D.R. Horton's orders rose 35% to 39% while resale contracts fell 4% to 15%; builders were buying down mortgage rates while existing owners held on. D.R. Horton's growth ran 38 points above resale growth in 2023, and 40 points above in 2020.

## Lead

- **D.R. Horton** first publishes orders 7 to 43 days after the quarter ends (median 25).
  - Twice it published preliminary results with orders very early: 9 Oct 2018 and 7 Apr 2020.
  - It gives no monthly orders and no order guidance.
- **Redfin's** monthly file now appears a few days after each month ends (October's on 3 Nov), so the quarter is usually complete about three weeks before D.R. Horton reports. Redfin's past publication dates were not checked.
- **Lennar** reported before D.R. Horton every quarter, by 6 to 57 days (median 36).
- **Zillow's** last month of the quarter arrives after D.R. Horton reports.

## Limits and next steps

- **No past versions.** Redfin and Zillow are today's data; Redfin revises recent months for about four weeks.
- **Short Zillow history:** only 6 test quarters outside 2020 to 2023.
- **Simple state basket.** The 15 states are summed without weights; Louisiana has no Redfin pending data. Weighting by D.R. Horton's regional orders, which its releases give, may help.
- **Missing driver.** A mortgage-rate or builder-incentive term might catch gaps like 2023's.
- **Some luck in the best result.** Twelve versions were tried, and the best was picked from them.
