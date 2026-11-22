# CEZ: does Czech grid data forecast CEZ's reported generation?

> **Independent review, 22 November 2026:** the nuclear-output pass below was downgraded to "no lead": CEZ's own plant bulletins give year-to-date nuclear output every working day, and their 1 October 2026 figures sum exactly to the nine-month output CEZ reported on 12 November. See `studies/REVIEW_OF_PASSES.md`.

## Verdict

**worth building:** for CEZ's nuclear output in the first three quarters of each year. Czech nuclear generation from Energy-Charts beat the simple forecast in 33 of 34 quarters (18 of 18 without 2020 to 2023), with an average miss of 0.011 TWh against 0.735 TWh. Q4 nuclear has no lead, because CEZ publishes full-year nuclear output on 1 or 2 January. For total generation the signal is only build with caution.

## What was tested

- **Figure:** CEZ Group's quarterly gross electricity generation, both total and nuclear, Q1 2015 to Q3 2026, giving 47 quarters. "Gross" means before the plants' own use. CEZ reports Q1, H1, nine months and full year as running totals from January. Q2, Q3 and Q4 were therefore derived by subtraction: Q2 = H1 − Q1, Q3 = 9M − H1, Q4 = FY − 9M. Values are as first reported.
- **Signal:** Czech public net generation from nuclear and from lignite (brown coal) on Energy-Charts, summed over each quarter. "Net" means after the plants' own use.
- **Tested:** 34 quarters (Q2 2018 to Q3 2026; the simple forecast needs five earlier quarters), after 8 quarters used for the first fit.

## Data used

- **Energy-Charts** (CSV Name), keyless API: `https://api.energy-charts.info/public_power?country=cz`. It gives hourly data to 2024 and 15-minute data from 2025, from 1 Jan 2015 to 30 Sep 2026. At most 0.65% of time steps in any quarter had a gap. The data come mainly from ENTSO-E.
- **CEZ results** (outside source): the "Electricity balance" sheet of each quarter's results spreadsheet on cez.cz (from 2018), or the appendix of the results presentation (2015 to 2017). One URL per value is in `data/reported_collected.csv`, `reported.csv` and `reported_nuclear.csv`.

## Method

1. Summed Energy-Charts power over each calendar quarter in Prague time, to get TWh.
2. Derived CEZ's single quarters from its running totals.
3. **Nuclear:** fitted CEZ nuclear = a + b × Energy-Charts nuclear on earlier quarters only, refitting each quarter (an "expanding window").
4. **Total:** fitted CEZ total = a + b × nuclear + c × lignite. This was done both with an expanding window and with only the last 8 quarters (a "rolling window"), because CEZ's share of Czech lignite changes as plants close or change hands.
5. **Simple forecast:** the same year-on-year growth as last quarter, since output is seasonal.
6. Repeated the test without 2020 to 2023.

## Results

| Test | Quarters | Signal won | Average miss: signal vs simple | Correlation of year-on-year changes |
|---|---|---|---|---|
| Nuclear, all | 34 | 33 (97%) | 0.011 vs 0.735 TWh (0.1% vs 9.5%) | 1.00 |
| Nuclear, without 2020 to 2023 | 18 | 18 (100%) | 0.010 vs 0.737 TWh | 1.00 |
| Total, expanding fit, all | 34 | 14 (41%) | 0.840 vs 0.725 TWh | 0.59 |
| Total, rolling 8-quarter fit, all | 34 | 19 (56%) | 0.669 vs 0.725 TWh (4.8% vs 5.2%) | 0.59 |
| Total, rolling fit, without 2020 to 2023 | 18 | 11 (61%) | 0.652 vs 0.716 TWh | 0.74 |

- **CEZ nuclear ÷ Energy-Charts nuclear** stayed between 1.051 and 1.066 in every quarter, averaging 1.059. That ratio is simply gross over net output, because CEZ owns both Czech nuclear plants, Dukovany and Temelín.
- **Total generation** also includes hydro, gas, renewables, plants abroad and CEZ's part of Czech lignite only, so the signal explains much less of it.

## Lead

- **Signal:** the Energy-Charts data for a quarter are complete within a day of quarter end. The last point for Q3 2026 is 30 Sep 23:45.
- **CEZ's results:** 38 to 45 days after quarter end for Q1 to Q3, and 71 to 81 days for the full year.
- **The company gives Q4 away.** A CEZ press release on 1 or 2 January states the year's nuclear output; for example, 32.066 TWh on 1 Jan 2026 matched the later results. With the nine-month figure already public, that hands over Q4 nuclear at the same moment the signal completes, so **no lead** for Q4.
- **Other CEZ disclosures:** its nuclear plant bulletins sometimes give year-to-date output in MWh, but irregularly. No monthly or quarterly nuclear volume release was found for Q1 to Q3.
- **The edge is public.** The same reactor data are on ENTSO-E in near real time, so anyone following Czech power data knows this number. It is an easy, accurate forecast, but probably not one the market misses.

## Limits and next steps

- **Volume is not profit.** CEZ sells most output ahead at fixed prices, and a windfall tax applies, so this forecasts generation, not earnings.
- **Revised data.** The backtest uses today's Energy-Charts data. ENTSO-E figures can be revised after the fact, but the stable nuclear ratio suggests revisions are small.
- **Total generation.** The lignite link drifts as CEZ's share of Czech coal output changes.
- **Would ENTSO-E help?** Yes, for total generation. ENTSO-E gives generation by unit, so CEZ's own lignite units could be summed instead of the national figure. Its API needs a free token requested by email, and it was not registered here. It would add nothing for nuclear, where the national figure already matches.
- **Scripts:** `get_data.py`, `make_reported.py`, `analyse.py`.
