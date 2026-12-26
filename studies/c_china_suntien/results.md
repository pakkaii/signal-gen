# China Suntien Green Energy: monthly wind power output in Hebei from NOAA's open wind record (26 December 2026)

Draft, not yet independently reviewed.

**Verdict: build with caution, and a weak one.** Over 35 months the wind forecast missed by 10.0%, against 11.8% for the hardest forecast without wind, and won 22 of 35 (63%; a pass needs 70%). It has been worse than that rival in the last 8 months: 3 won, 12.3% against 10.9%.

**It hangs on a thread.** After the score I tried eight more mixes of the simple forecasts. One of them missed by 10.62%, and against that one the verdict would be skip. It was built with hindsight, so the verdict stays, but a reviewer may see it differently.

**Question.** China Suntien (0956 Hong Kong, 600956 Shanghai) owns wind farms, mostly in Hebei, the province around Beijing. Each month it says how much power they made. Can anyone who looks at the wind know that number first?

| Period | Our miss | Hardest rival's miss | Won |
|---|---|---|---|
| **All 35 months, January 2024 to November 2026** | **10.0%** | **11.8%** | **22 of 35** |
| Last 8 | 12.3% | 10.9% | 3 of 8 |
| 2024 | 9.0% | 12.1% | 9 of 12 |
| 2025 | 9.8% | 13.0% | 8 of 12 |
| 2026 | 11.3% | 10.2% | 5 of 11 |
| Without quarter-end months | 11.3% | 13.4% | 15 of 24 |

- **"Same month last year"** missed by 14.0%; we won 22 of 35. The average of the same month in the last three years missed by 12.1%; we won 23.
- **The wind does show the farms.** Yearly changes in wind and in output move together closely (correlation 0.82, where 1 is perfect).
- **Direction:** right side of last year's figure in 27 of 35 months.
- **Lead:** 4 to 18 days in ordinary months (middle 7), 11 to 28 in quarter-end months (middle 26), counted from two days after month end.
- **What it is worth:** Hebei wind was 71% of the group's power in 2025, and wind and solar were 31% of revenue. So this figure is about **22% of group revenue** (my estimate: it assumes the same price everywhere). The rest is mostly gas. Wind and solar earned RMB 1.61bn of the 2.01bn net profit.

Forecasts of a reported figure, not investment advice.

## The formula

Fixed in `frozen_choices.json` before any output figure was tabled.

**Output in the same month last year x (wind now / wind then)^k x growth in farm size.**

- **Wind:** average wind speed 10 metres above ground, from the map squares over the farms. Each area is weighted by its farm capacity at the end of 2019, the last year the company split it by city: Zhangjiakou 1,626 MW, Chengde 1,419 MW, the coast and the south 507 MW.
- **k** says how strongly output follows wind. It is learned from earlier months only, and stayed between 1.35 and 1.45.
- **Growth in farm size:** the last three months' output against a year before, corrected for wind.
- **Forecast date:** five days before each notice.

## The rivals

25 forecasts without wind were named first. They include last year, averages of 2 and 3 years, recent growth, last month with the usual season, averages of the last 1 to 12 months, and mixes.

The hardest uses a **free public count**: another wind company, China Longyuan, prints its own Hebei output each month. It was out five days before Suntien's notice in 13 of the 35 months, mostly quarter ends. In those 13 months the wind adds little: 7.8% against 8.1%. In the other 22 it adds more: 11.3% against 14.0%.

China's national wind output is printed mid-month, too late for most months. It was not tested.

## Second grade: do our extra steps help?

No. **Without the growth step the formula is better** (9.4%).

| Version | Miss | Won against the hardest | Last 8 |
|---|---|---|---|
| **Main** | **10.0%** | **22** | **3** |
| No growth step | 9.4% | 21 | 3 |
| k = 1 | 10.2% | 22 | 4 |
| Growth not corrected for wind | 14.1% | 17 | 4 |
| Plain box, no farm weights | 11.9% | 20 | 3 |
| Side: k fixed at 1.5 | 10.1% | 21 | 3 |
| Side: last two years as base | 8.9% | 22 | 4 |
| Side: growth of 12 months | 9.2% | 21 | 5 |

None reaches a pass. A live forecast should drop the growth step, or use two years as the base.

## Main doubt

**Switch-offs.** The grid can order farms to stop, and wind cannot show it. The big misses fit that, though I could not prove it: 36% too high in February 2024, 30% too high in August 2026. Others went the other way (23% too low in October 2026). Leaving out any single month keeps the verdict at caution.

**Old quarters, beside the verdict:** from April 2017 to 2019 the formula (k fixed at 1.5) missed by 18.3%, **worse** than "same quarter last year" at 15.7%, and won 5 of 11. Farms were being added quickly then.

**Was the wind in print?** NOAA's record became official in March 2026 (from a search summary, not opened), and the files for earlier months were written in February 2026. For 2024 and 2025 an investor would have used NOAA's older record, which I did not test.

## Next live forecast

December 2026. The wind is complete about 2 January 2027. The notice covers the whole fourth quarter and is likely between mid and late January (the last three came on 24 to 29 January). Take off October and November to get December.

## Checks

- **Reading:** all 91 notices were read by script. Each printed growth rate was set against the older notice: 39 of 44 months and 34 of 35 quarters agree within 0.05%. The rest are Suntien's later restatements of about 3%, in late 2022 and early 2023, and one of 0.3%. First-printed figures are used.
- **Quarter-end months** are the quarter less two months. Against the running totals, 23 of 25 agree; the others differ by 0.8% and 0.3%.
- **The formula was written a second time** and gave the same miss (`out_checks.txt`).
- **Order (UTC, 26 December):** rules and scorer 15:21:26, inputs 15:27:51, first score 15:28:49.
- **Seen before the rules were fixed:** whole-group yearly output for 2016 and 2024 and Hebei's share in one month. No Hebei output figure.

## Sources

- **[NOAA CORe](https://www.cpc.ncep.noaa.gov/products/CORe/archive.html):** "The analyses from CORe are in the public domain" (NOAA's guide). 139 requests, 65 MB, 10 seconds apart.
- **[HKEXnews](https://www.hkexnews.hk/):** permission reported by the owner on 21 December 2026, not seen by us. 102 requests, 10 seconds apart. Notices and output tables stay on our computer; `fingerprints.json` proves which tables were scored.
- **Farm sizes and revenue:** annual reports 2019 and 2025. Positions of counties on the map are from general knowledge.
