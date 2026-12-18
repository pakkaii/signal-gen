# Suburban Propane: does cold weather forecast its propane sales? (18 December 2026)

**Question.** Suburban Propane sells heating propane in about 40 US states. Its winter sales depend on how cold it is. NOAA (the US weather service) publishes free daily "heating degree days" (a count of how cold each day was), already weighted by where homes heat with propane. Suburban reports its gallons about 40 days after each quarter. Does the weather forecast them?

**Short answer: build with caution, weakly.** The weather cuts the average miss over the whole period, but it wins too few winters, and it lost 6 of the last 8. These are forecasts of a reported figure, not investment advice.

Only the two heating quarters were scored (October to December and January to March, about 60% of the year's gallons). Method fixed before any company figure was read (`frozen_choices.json`): gallon growth fitted to growth in national propane-weighted degree days, using only earlier winters.

| Heating quarters | Won against the hardest simple forecast | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| All, fiscal 2012 to 2026 | 15 of 26 | 5.4% | 8.3% |
| Outside 2020 to 2023 | 9 of 18 | 5.5% | 7.7% |
| Last 8 | 2 of 8 | 5.8% | 4.7% |

**Why it falls short.** The fit learned from 2009 to 2016, when Suburban's volume fell about 3% a year regardless of weather (customers using less, lost accounts). That decline has eased, so since 2024 the forecast has come in 4% to 11% too low every winter. Weather explains the direction well: in the big swings (2012, 2016, 2021, 2025) the forecast was close to or better than the simple ones.

**Versions shown alongside, chosen after the fact so they cannot count:** degree days for New England, the Middle Atlantic and the Pacific only (Suburban's main areas) won 20 of 26 and 13 of 18 outside 2020 to 2023, but still only 4 of the last 8. The "drift" form used in other studies won 18 of 29.

**Lead.** The weather for the whole quarter is known the day it ends; Suburban reports about 40 days later. Suburban publishes no volume figure before its results.

**Checks and limits.** Gallons were read from 60 of Suburban's results releases on SEC EDGAR (2008 to 2026); the year-earlier figure printed in each release matches the first announcement every time. Fiscal 2013 is left out because the August 2012 purchase of Inergy's propane business doubled volumes. Quarter start dates are taken as 90 days before the printed quarter end. NOAA's degree-day files are not in the project's original source list; they are free US government data. Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json`, `get_data.py`, `parse.py` -> `reported.csv`, `score.py` -> `quarters.csv`, `scores.csv`.

## Corrections after the 18 December 2026 audit
- The reader skipped every fourth-quarter figure from fiscal 2016 (different wording), so 'same growth as the last quarter' used a stale quarter. Fixed: the hardest simple forecast is now stronger. Fixed method: 15 of 27 winters (5.4% against 7.5%), outside 2020 to 2023 11 of 19 (5.5% against 7.2%), last 8: 2 of 8. The verdict stays build with caution, weakly (smaller miss by more than 10% and at least half the periods won outside 2020 to 2023, the threshold now written in the protocol).
- 'Outside 2020 to 2023' here uses fiscal-year labels (fiscal 2024 Q1 is October to December 2023).
- One summer quarter (2025 Q3) had been misread; summer quarters are not scored. The count of releases is 62, not 60.
