# Antofagasta: does the copper price forecast its realised copper price? (18 December 2026)

**Question.** Antofagasta, the Chilean copper miner, reports the average price it got for its copper (its "realised copper price") twice a year, with its half-year results in August and full-year results in February or March. The World Bank publishes the monthly copper price free a few days after each month. How well does the copper price forecast the realised price?

**Short answer: build with caution.** The method fixed in advance cut the miss but won too few years. A side version, also fixed in advance, was far better and is now the one to watch. These are forecasts of a reported figure, not investment advice.

| Full years (2007 to 2025) | Won against the hardest simple forecast | Our average miss | Simple forecast's miss | Against the plain copper price |
|---|---|---|---|---|
| Fixed method: copper price x last year's realised-to-copper ratio | 11 of 19 (8 of 15 outside 2020 to 2023) | 8.4% | 11.5% | worse (5.5%) |
| Plain average copper price | 15 of 19 (11 of 15) | 5.6% | 11.5% | - |
| Side version: copper price plus a fitted share of the year's change in price (provisional pricing) | 13 of 14 (10 of 10) | 1.3% | 11.8% | better (4.2%) |

First halves (2018 to 2026, 9 periods): the fixed method won 7 of 9 (miss 5.9% against 13.8%); the side version won 4 of 4 (miss 1.9%).

"Simple forecast" = a forecast from Antofagasta's own past prices only. Beating it is expected once the copper price is known, so the plain copper price, which any analyst can compute, is shown beside it.

**Why the side version works.** Antofagasta sells copper months before the final price is set. At the end of each year it marks the unsettled sales to the copper price at that date, so a year in which copper rises ends with a gain on top of the average price, and a falling year with a loss. The side version adds a share of the year's December-to-December change in the copper price, fitted only on earlier years, and that explains most of the gap: in 2025 copper rose sharply and the realised price came in 9% above the year's average copper price; the side version missed by 2%.

**Why only caution.** The method fixed as the main one failed the 70% bar, and the rules do not let a side version decide the verdict. The side version needs six earlier years to fit, so only 10 of its years fall outside 2020 to 2023, two short of 12. Analysts who follow the company know about provisional pricing, so being close is not the same as having an edge.

**Next step.** Save the side version's forecast for full-year 2026 (results on about 16 February 2027) once December's copper price is out in early January, and score it when Antofagasta reports.

**Data.** Copper price: World Bank Pink Sheet monthly LME copper (free). Company figures: Antofagasta's own annual and half-year reports, read through the owner's Quartr connection with the owner's approval of 18 December 2026 (its website keeps only 2022 on). From 2014 the company prints the price to the cent ($/lb), so later figures carry about 0.2% rounding. Realised prices include hedging gains and losses (large in 2021) and exclude by-products. For 2007 to 2011 only the annual report date is known, which is later than the results; this makes the test stricter, not easier. The H1 2026 figure comes from a document whose text in Quartr has missing digits; it matches the printed change (+36%). Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json`, `reported.csv` (each figure with its document and page), `score.py` -> `periods_FY.csv`, `periods_H1.csv`, `scores.csv`.

## Corrections after the 18 December 2026 audit
- **Verdict changed from build with caution to skip.** The simple forecasts ignored the newest figure public before each release: for a full year, the same year's first-half price published in August. With it added, the method fixed in advance wins 8 of 19 years (7 of 15 outside 2020 to 2023, 2 of the last 8), and its miss is barely smaller (9.2% against 9.4% outside 2020 to 2023), under the threshold now written in the protocol. It also does worse than the plain copper price (5.5%), which anyone can compute.
- The side version that adds the year's change in price for unsettled sales still wins every year (14 of 14, 10 of 10 outside 2020 to 2023, 8 of the last 8; miss 1.3%). It cannot decide the verdict because it was not the main form, and it has only 10 years outside 2020 to 2023. It is being tested forward from full-year 2026 (saved on 8 January 2027).
- The main form fixed in advance left out the end-of-period price that the idea itself names; the side form is the faithful version.
- The forward script now fits on the same years as score.py and keeps a dated copy of each World Bank download.
- Wording: the later annual-report dates for 2007 to 2011 cannot affect what counts as known (not 'stricter'); the H1 2026 figure reads clearly in Quartr (no missing digits).
