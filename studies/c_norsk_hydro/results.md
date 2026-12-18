# Norsk Hydro: does the aluminium price forecast its realised aluminium price? (19 December 2026)

**Question.** Norsk Hydro, the Norwegian aluminium producer, reports each quarter the average aluminium exchange (LME) price it realised on its own metal ("realised LME price", USD per tonne), with its results about 3 to 7 weeks after the quarter. Hydro says its realised price follows the market price with a delay of about 1.5 to 2 months. It has also fixed the price on part of its output in advance ("strategic hedges") and discloses how many tonnes and at what price. The World Bank publishes the monthly aluminium price free. How well does the market price, delayed and adjusted for the hedges, forecast the figure?

**Short answer: build with caution.** The method fixed in advance is far closer than any forecast from Hydro's own past figures. Hydro also publishes, with each set of results, the price at which it has already sold about half or more of the next quarter (its "booking"). Against that booking the method wins only narrowly, and that win rests on choices made after seeing some of the data. These are forecasts of a reported figure, not investment advice.

| Fixed method: market price delayed 1.5 months, less the hedge effect | Wins | Our average miss | Other forecast's miss |
|---|---|---|---|
| Against Hydro's own booking, outside 2020 to 2023 (2012 to 2026) | 31 of 41 | 0.78% | 1.96% |
| Same, before the last 8 quarters | 24 of 33 | 0.82% | 1.71% |
| Same, last 8 quarters | 7 of 8 | 0.63% | 3.03% |
| Against the booking, all quarters including 2020 to 2023 | 39 of 57 | 0.99% | 2.05% |
| Against the hardest forecast from Hydro's own past figures ("same growth as last quarter"), outside 2020 to 2023 | 37 of 40 | 0.74% | 4.03% |
| Same, last 8 quarters | 8 of 8 | 0.63% | 4.02% |

**Why the booking is the real test.** The project's rules count a company's own published number for the figure as one of the simple forecasts. Hydro's booking says, for example, "about 59% of fourth-quarter production priced at USD 3,148". It already includes the hedges, and it is public about five weeks before this method's forecast date. It misses by about 2% on average, against 4 to 12% for forecasts from past figures. The method fixed in advance treated the booking as a separate comparison; the reviewers ruled that the rules make it the headline.

**Why only caution.**
- *Hangs on one quarter.* Against the booking, before the last 8 quarters, the method won 24 of 33, exactly the 70% needed: one more loss would fail. Eight of the 31 wins outside 2020 to 2023 are by under USD 12.5 a tonne, half the booking's own rounding.
- *Chosen after seeing data.* The idea scout who wrote the method had seen 8 of the quarters (2017, July to September 2025, and 2026) and the misses of the plain delayed price there. Removing every seen quarter leaves 23 of 33 against the booking (69.7%), just under the bar.
- *Sensitive to the exact delay.* Hydro says 1.5 to 2 months. With 1.75 months the record against the booking falls to 28 of 41 (68%); with 2 months, 30 of 41. Without the hedge term, 23 of 33 before the last 8. Against the past-figure forecasts every delay from 1 to 2.5 months passes.
- *Noise.* With 1% random error added to the monthly prices, the bars against the booking still hold in only 45% of trials (100% against the past-figure forecasts).
- *Not a market edge.* This is Hydro's own published recipe: its stated delay, plus the hedge tonnes and prices it discloses. Analysts compute it. At most it improves on Hydro's partial booking.

**Checks that held.**
- No input is used before it was public. Only reports published before each forecast date (the 4th of the quarter's third month) are used. Hydro's 2019 first-quarter report came late, on 5 June 2019, after a cyber attack, and is left out of the next forecast.
- The World Bank prices match Hydro's own printed quarterly LME cash averages within 0.4% in 33 quarters. The one exception is a misprint by Hydro.
- Two independent extractions agreed on all 59 quarters. The reviewers re-read every quarter.
- Recent misses are mixed in sign: the average since 2024 is close to zero.
- Lead: about 7 weeks from the forecast date to the results (44 to 93 days). This is assumed, not measured: the World Bank's publication day was not observed.

**Corrections on review.**
- April to June 2021 was first published as USD 2,236, before Hydro began including the hedges in the figure. It was restated to 2,210 in the next report. reported.csv now has 2,236. This changes only the all-quarter count (from 50 to 53 of 56 against the past-figure forecast). The first run is kept in `score_first_run.txt`; the corrected run is `score_corrected_run.txt`.
- Hydro stated a delay of 3 to 4 months in 2012 and 1.5 to 2 months only from early 2013. The method uses 1.5 months throughout. With the delay stated at the time, the 2012 quarters would score better.
- Hedge rows: 2021 has no price in Hydro's documents before October 2021, so those quarters carry no hedge term. One holdout win, October to December 2024, depends on which of two printed hedge tonnages is used (USD 1.3 margin).

**Next step.** Score the October to December 2026 forecast when Hydro reports (about early February 2027). Its booking is 59% at USD 3,148. Any move to worth building needs three or more fresh quarters that beat the booking, not only the past-figure forecasts.

**Data.**
- World Bank Commodity Price Data (Pink Sheet), monthly aluminium price, free.
- Hydro's quarterly reports and presentations from hydro.com: yearly archives for 2012 to 2017, then each quarter's results page. Figures are taken as first printed, with dates from the financial calendar or news page.

**Files.** `frozen_choices.json`, `get_data.py`, `worldbank_aluminium_monthly.csv`, `reported.csv` (each quarter's figure, production, booking and date), `hedges.csv` (each quarter's hedge with its source), `score.py` -> `quarters.csv`, `scores.csv`, `score_first_run.txt`, `score_corrected_run.txt`, `checks.py` -> `checks_output.txt`. Note that checks.py's "2-month" and "1-month" lines are really 2.5-month and 0.5-month delays; the reviewers' delay grid is quoted above.
