# Adani Power: does the government's daily generation report forecast its units sold? (19 December 2026)

**Question.** Adani Power, India's largest private coal power company, reports how much electricity it sold each quarter ("units sold", in billion units, BU; 1 BU = 1 billion kilowatt-hours) with its results, 24 to 45 days after the quarter ends. India's Central Electricity Authority (CEA) publishes a free daily generation report, plant by plant, the day after each day. Adding up Adani's own plants in that report should count most of what it sells.

**Short answer: build with caution, close to worth building.** The method fixed in advance beat every simple forecast by a wide margin and clears every bar. It is held at caution because three of the last eight quarters were seen before the method was fixed, so the last eight are not a clean holdout. It moves up if the next three quarters (results due about late January, late April and late July 2027) hold. These are forecasts of a reported figure, not investment advice.

| Fixed method: Adani's plants in the CEA report x last quarter's ratio of units sold to that sum | Wins | Our average miss | Simple forecast's miss |
|---|---|---|---|
| All quarters, against the average of the last four quarters (2018 to 2026) | 26 of 29 | 1.9% | 14.4% |
| Outside 2020 to 2023, same simple forecast, same quarters | 11 of 14 | 2.0% | 9.2% |
| Outside 2020 to 2023, against "same as last quarter" (the hardest simple forecast before the last eight quarters) | 16 of 17 | 1.8% | 10.1% |
| Last 8 quarters, against the average of the last four quarters | 6 of 8 | 1.9% | 6.4% |
| Last 8 quarters, against the hardest simple forecast on them (seasonal average) | 6 of 8 | 1.9% | 5.7% |

"Simple forecast" = a forecast from Adani's own past figures only; seven kinds were scored, plus two that know when plants were added (last quarter's or last year's figure scaled by capacity). The method won 16 of 17 and 7 of 8 against the capacity-aware one.

**Why it works.** Units sold are what the plants generate minus what they use themselves, so a sum over the company's own plants moves almost one for one with sales. The ratio between them changes slowly, and taking it from the last quarter absorbs what the report does not see. The biggest gap is Godda, the plant in Jharkhand that exports to Bangladesh: it is not in the report and adds about 9% since mid-2023.

**Lead.** Measured, not assumed. The CEA files for quarter ends were last changed 0 to 3 days after the quarter ended since 2022 (up to 9 days in 2018), and none has been changed since. Results came 24 to 41 days after quarter end where the release date is printed (for example 26 January 2026 for October to December 2025). So the forecast is ready about three weeks before the results. No earlier volume announcement by Adani was found on its investor page (other channels unverified).

**Why only caution.**
- *Not a clean holdout.* The figures for July to September 2025, April to June 2026 and July to September 2026, and the 2026 plant sums, were seen when the idea was found. On the five unseen quarters of the last eight the method won 4 of 5 against the average of the last four quarters and 3 of 5 against the seasonal average (miss 2.2% against 4.8%).
- *Thin against one simple forecast.* Against the average of the last four quarters the pass rests on 11 of 14: two flipped quarters would fail it (2025Q3 and 2025Q4 won by under 2.5 points). Against "same as last quarter" it would take five.
- *Plant dates.* Each acquired plant is counted from a fixed quarter. Moving the 600 MW Korba (Pathadi) plant one quarter either way leaves exactly 10 of 14 and 5 of 8, on the bars. Moving Raipur, Raigarh and Pathadi earlier together fails the 70% bar against that simple forecast (9 of 14), though not against "same as last quarter" (13 of 14).
- *Muthiara.* Adani counts the 1,200 MW Muthiara plant (Coastal Energen, held 49% through Moxie Power) in its capacity. Whether its output is in units sold is unverified. Added from October 2024, the method fails both bars (9 of 14, 4 of 8); added from July 2024 or always, it passes. The method fixed in advance leaves it out.
- *Noise.* The bars still hold in 84% of trials with 2% random error added to each quarter's plant sum, and in 61% at 3%.
- *The ratio is drifting up* (0.93 in early 2023 to 1.16 now) as plants outside the report grow; recent misses lean low (7 of 11 since 2024). A version that follows the drift did worse.

**Review.** Three independent reviewers (future data, source figures, verdict against the rules) all reached caution. They found:
- every company figure matches Adani's own documents;
- the right report rows and column in all 34 files;
- no use of future data that changes the result.
They also found two plant dates that Adani's own documents contradict:
- Raigarh is in the figures from early 2020, not late 2020.
- Butibori joined on 7 July 2025, not in April.
Correcting both changes no win (26 of 29, 11 of 14, 6 of 8; outside miss 2.0%, last-8 miss 2.2%). Dahanu (500 MW, in the report, operated by Adani from about September 2024) was also left out; adding it leaves the wins unchanged. The scored record keeps the dates as fixed.

**Next step.** On 1 January 2027 run `forecast_live.py 2026-12-31` to save the forecast for October to December 2026 before Adani reports (late January), then score it. Repeat for March and June 2027. Three clean quarters that hold move the verdict to worth building.

**Data.** CEA daily generation report (dgr2) from npp.gov.in, one file per quarter end 2018 to 2026 (the 31 March 2020 file is missing: 404 on 29, 30 and 31 March, so January to March 2020 is not scored). Adani Power's releases and presentations from its investor-downloads page. Ten quarters' figures come from the next year's comparative columns because the quarter's own document is not on the site or has no volume (2018Q2 to 2018Q4, 2021Q1, 2022Q2 to 2023Q2, 2024Q3). For 2018Q2 to 2018Q4 that comparative was the first time the figure was printed, so the forecasts for 2018Q3 to 2019Q1 did not have last quarter's figure in real time (dropping them: still 13 of 14 against "same as last quarter"). Restatements found are small (24.1 to 24.2 BU, 22.1 to 22.2 BU) except one quarter restated for acquired plants, where the first figure is used.

**Files.** `frozen_choices.json`, `get_data.py`, `stations.py` -> `stations_april_to_date.csv`, `reported.csv` (each figure with its document), `score.py` -> `quarters.csv`, `scores.csv`, `score_first_run.txt`, `checks.py` -> `checks_output.txt`, `forecast_live.py` -> `live_forecasts.csv`.
