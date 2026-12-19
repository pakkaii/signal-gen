# US railroads: do their own weekly carloads forecast quarterly revenue? (19 December 2026)

**Question.** Union Pacific, CSX and Norfolk Southern report their revenue about three weeks after each quarter. Every week each railroad files its carloads (cars loaded, by 22 commodity groups) with the Surface Transportation Board (STB), the US rail regulator, which publishes them free. Revenue should be roughly carloads times revenue per car, plus a fuel surcharge that follows the diesel price with a delay.

**Short answer: build with caution for all three, and the test is weaker than planned.**
- The method roughly halves the miss of the best simple forecast for all three railroads.
- It wins only 64% to 73% of quarters outside 2020 to 2023.
- Every quarter scored had been seen before the method was written.
- The unseen 2015 to 2017 record the idea scout planned to use does not exist. These are forecasts of a reported figure, not investment advice.

| Fixed method: carloads x last quarter's revenue per car x fuel term | Outside 2020 to 2023 (2017 to 2026) | Our average miss | 'Same as last quarter' miss | Last 8 quarters |
|---|---|---|---|---|
| Union Pacific | 14 of 22 (64%) | 1.64% | 2.64% | 7 of 8 |
| CSX | 16 of 22 (73%) | 1.13% | 2.90% | 6 of 8 |
| Norfolk Southern | 16 of 22 (73%) | 1.08% | 2.66% | 6 of 8 |

'Same as last quarter' was the hardest of seven simple forecasts for each railroad, fixed on 2017 to 2024. The fuel term adds little:
- The same method without it wins 15, 15 and 16 of 22.
- The method with it beats the version without it in only 14, 16 and 12 of 22 quarters.
- It does lower the average miss (for example 1.08% against 1.41% for Norfolk Southern).

**Why only caution.**
- *No unseen test.* The method and its fuel constants were written by the idea scout after seeing 2017 to 2026. The plan was to score them first on the weekly files each railroad filed from 2014 to early 2017. Those files turn out to have no carloads: they hold only service measures (train speed, dwell, cars on line) and grain figures. The weekly carloads by commodity begin with the STB's consolidated file in late March 2017. Files from October 2014, March 2015 and March 2016 were checked; the rest of the download was stopped. So every scored quarter is in-sample.
- *At the bar.* CSX and Norfolk Southern pass with 16 of 22, two quarters above 70%. Union Pacific fails at 14 of 22, but its miss is 38% smaller and it wins more than half, which is the protocol's caution rule.
- *Lead is short and assumed.* The quarter's last week is filed about a week after the quarter ends, and results follow about two weeks later. The railroads' weekly volumes are also published elsewhere within days, so this is not hidden information.

**What would change it.** A forward test: save the weekly STB files after each quarter and score the next quarters (2026Q4 results come in late January 2027) for all three, pooled with Canadian Pacific Kansas City (also queued). The consolidated file runs to 16 December 2026. The STB page still lists per-railroad weekly files, but whether they continue after the consolidated file is unverified.

**Data.**
- STB EP 724 rail service data: the consolidated weekly file through 16 December 2026, item 11 'Weekly Carloads by 22 commodity groups', row Total. A copy was saved by the idea scout on 18 December 2026.
- EIA monthly US No. 2 diesel retail price (a scout copy of the same date).
- Quarterly revenue as first filed in SEC XBRL (data.sec.gov), dated to the filing. Fourth quarters are the year less the first three quarters. CSX before 2018 is under the older 'SalesRevenueNet' tag.
- Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json`, `get_data.py`, `revenue.py` -> `revenue.csv`, `score.py` -> `quarters.csv`, `scores.csv`, `score_first_run.txt`.
