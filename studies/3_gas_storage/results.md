# Study 3: European gas storage against gas prices

## 1. Verdict

**Supported for the price level, Weak as a timing signal.** Outside the crisis years, how far EU storage sits from normal explains about half of the European gas price level (R² 0.45 without 2020-2023). It explains almost none of the month-to-month moves and does not predict the next three months.

## 2. What was tested

- Question: how much of the monthly European gas price is explained by EU storage compared with normal for that time of year, and which months sit far off that line?
- Period and region: February 2015 to August 2026 (139 months), the 27 EU countries summed.

## 3. Data used

- **Eurostat database** (CSV Name), dataset `nrg_stk_gasm`, https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_stk_gasm?format=JSON
  - Series: closing stock, national territory (`STKCL_NAT`), million m³, January 2014 to August 2026.
  - I summed the 27 countries because Eurostat's own EU total is missing for 2019 to 2021. The sum matches that total exactly in every month where both exist.
  - This stock excludes cushion gas (gas that stays in the ground permanently). It falls to 29 bcm (billion cubic metres), below the 38 to 41 bcm of cushion gas reported separately, so it is working gas.
- **World Bank Pink Sheet** (CSV Name), "Natural gas, Europe", $/mmbtu, file `CMO-Historical-Data-Monthly.xlsx` from https://www.worldbank.org/en/research/commodity-markets.
  - Used February 2015 to August 2026; the file runs to October 2026.
  - It is the Dutch TTF hub price from April 2015 and a blended import price before that.
- **AGSI gas storage** (CSV Name): not used, because the API answers "Invalid or missing API key".
- **Outside sources**: the news pages linked in the misses table, used only to explain what happened in 2026.

## 4. Method

1. Monthly average stock = the mean of the previous and current month-end stocks.
2. Normal = the average stock in the same month over the previous five years. Before 2019 fewer years exist; 2015 uses 2014 only.
3. Gap = stock minus normal. A negative gap means storage is emptier than usual.
4. Fitted a straight line of price against gap. R² is the share of the price's swings the line explains (0 to 1). Correlation is how closely the two move together (-1 to 1).
5. Repeated the fit on monthly changes, on the next three months' price change, and with other gap definitions.

## 5. Results

**Price against storage gap (bcm)**

| Sample | Months | Correlation | R² | $/mmbtu per bcm below normal | R² of monthly changes |
|---|---|---|---|---|---|
| All, 2015 to Aug 2026 | 139 | -0.41 | 0.17 | 0.34 | 0.01 |
| Without 2020-2023 | 91 | -0.67 | 0.45 | 0.22 | 0.03 |
| Without 2021-2023 | 103 | -0.72 | 0.52 | 0.23 | 0.00 |
| 2015-2019 | 59 | -0.66 | 0.44 | 0.09 | 0.01 |
| 2024 to Aug 2026 | 32 | -0.62 | 0.39 | 0.16 | 0.01 |
| 2020-2023 | 48 | -0.44 | 0.20 | 0.44 | 0.02 |

- **Other gap definitions**:
  - The result holds with the gap as a % of normal (R² 0.41 without 2020-2023) and against the log of price (0.48).
  - It is weaker when normal is the 2014-2025 average for that month (0.14).
  - Using only months with a full five-year normal (2019 and 2024 to 2026) gives 0.63.
- **No lead**: this month's gap explains none of the next three months' price change (R² 0.04 for all years, 0.00 without 2020-2023).
- **The price floor moved up**: with storage above normal, prices averaged $4.56 in 2016 and $4.80 in 2019, but $10.96 in 2024.

**Biggest misses ($/mmbtu: price minus the line fitted on all months, unless marked)**

| Month | Gap (bcm) | Price | Line | Miss | What was happening |
|---|---|---|---|---|---|
| 2022-08 | -4.6 | 70.04 | 13.72 | +56.3 | Russian pipeline cuts and a scramble to refill storage |
| 2022-09 | -2.3 | 59.10 | 12.93 | +46.2 | Nord Stream 1 shut, then the pipelines were sabotaged |
| 2022-07 | -6.9 | 51.33 | 14.49 | +36.8 | Nord Stream 1 maintenance, then reduced flows |
| 2022-10 to 12 | +1 to +9 | 36 to 39 | 9 to 12 | +25 to +27 | Storage full, but Russian supply lost for good |
| 2022-03 | -16.4 | 42.39 | 17.66 | +24.7 | Russia invades Ukraine |
| 2021-12 | -25.2 | 38.03 | 20.62 | +17.4 | Low Russian deliveries before the war |
| 2015-04 to 08 | -14 to -18 | 6.4 to 6.8 | 17 to 18 | about -11 | Falling oil-linked contract prices. The 2015 normal rests on 2014 only |
| 2026-08 | -20.5 | 21.11 | 13.03 (line without 2020-23) | +8.1 | Shipping disruption cut Qatari LNG after a June explosion at Ras Laffan ([Kpler](https://www.kpler.com/blog/geopolitical-risk-to-keep-lng-prices-elevated), [S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/electric-power/081726-eu-gas-storage-passes-60-full-but-still-lags-recent-years-gie)) |
| 2026-03 | -15.7 | 17.91 | 12.00 (line without 2020-23) | +5.9 | Iran war, Strait of Hormuz LNG disruption ([S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/lng/030926-european-gas-price-jumps-near-eur70mwh-as-iran-war-enters-second-week)) |

- The 2015 to 2022 notes are general market history, not checked against a source here.
- In 2025 storage sat 10 to 13 bcm below normal, yet the price fell from 15.34 (February) to 9.48 (December).

## 6. What this means for the company ideas

- **Equinor**: build with caution. Its gas sells largely at hub prices, so the gap should track gas revenue, but the company link is untested and oil matters as much.
- **Var Energi**: build with caution. Same logic, but it is more oil-weighted.
- **Yara**: build with caution. Gas is its main ammonia cost, but fertiliser prices and plant shutdowns also drive margins.
- **Centrica**: skip for now. Its heavy hedging and its mix of supply, trading and storage blur the price link.
- **Uniper**: skip. It is hedged, and its results are dominated by the 2022 losses and state ownership.

## 7. Limits and next steps

- **A free AGSI key** (needs registration, not done) would give daily storage by country from 2011, in % of capacity. That would allow:
  - the daily normal the study asks for;
  - full five-year normals from 2016;
  - data past August 2026.
- **Pink Sheet prices are monthly averages**, so there is no timing within the month.
- **ENTSOG flows were not used.** The CSV marks the site as not readable by an automated reader.
- **The certainty is overstated.** Slow-moving monthly levels make the p-values look stronger than they are.
- **The line shifts between periods**, so it must be refitted on recent years.
- **Next**: test each company's realised gas price or gas cost against the gap.

Figures come from `analyse.py`; the full output is in `analyse_output.txt`.
