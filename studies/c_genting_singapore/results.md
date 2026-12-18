# Genting Singapore: do visitor arrivals forecast its revenue? (18 December 2026)

**Question.** Genting Singapore owns Resorts World Sentosa (casino, hotels, Universal Studios). Singapore publishes monthly visitor arrivals about 31 days after each month; Genting reports each quarter's revenue 37 to 55 days after it ends. Do arrivals forecast revenue?

**Short answer: skip.** Arrivals lost to simple forecasts in almost every quarter. These are forecasts of a reported figure, not investment advice.

| Quarters | Won against the hardest simple forecast | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| From 2024 (outside 2020 to 2023) | 3 of 11 | 14.1% | 8.4% |
| Last 8 | 2 of 8 | 10.0% | 3.8% |
| All, 2022 Q2 to 2026 Q3 | 4 of 18 | 60% | 11.2% |

Method fixed before the company's figures were collected (`frozen_choices.json`): revenue a year earlier x growth in Singapore's air arrivals x the recent drift between the two. Arrivals by air and land, and arrivals from China alone, did as badly (1 to 5 wins).

**Why it fails.** From 2024 arrivals grew a steady 0% to 15% a year, while Genting's revenue swung from -20% to +62%. Most of its revenue is casino winnings, which move with how much a few big gamblers bet and with luck ("win rate"), as the company itself says each quarter. The test could only reach 11 quarters outside 2020 to 2023, one short of the minimum of 12, but it loses so clearly that more quarters would not change the answer.

**Data.** Arrivals: Singapore Department of Statistics on data.gov.sg (air, dataset d_d51bb6d1c330bf86d65de412a1daf86a; land d_52c69f33b24be7c6da27652fd2e0d308). Each month taken as public 31 days after it ends (unverified before 2026). Company figures: Genting's own quarterly business updates and half-year and full-year results, read through the owner's Quartr connection with the owner's approval of 18 December 2026, because Genting's website and the exchange's announcement list refused our script. Half-year totals match the sum of the quarters, so nothing was restated. Quartr holds Genting's reports from 2021 only. Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json`, `reported.csv` (each figure with its document), `score.py` -> `quarters.csv`, `scores.csv`.

## Corrections after the 18 December 2026 audit
- Air arrivals grew between -9% and +44% a year from 2024, mostly 0% to 15% (not 'a steady 0% to 15%'). Q2 and Q4 values were checked against the half-year and full-year totals. Only 11 quarters fall outside 2020 to 2023; the skip rests on how clearly it loses.
