# China Shenhua and China Coal Energy: quarterly revenue from their own monthly sales volumes (23 December 2026)

**Question.** China Shenhua and China Coal Energy are two of China's biggest listed coal companies. Each publishes, every month, how many tonnes of coal it sold (Shenhua also the electricity it sold, China Coal its chemicals). Do those volumes give the quarter's revenue before the results?

**Short answer: build with caution, for both.**

| Company | Won outside 2020 to 2023 | Last 8 | Our miss | Hardest simple forecast's miss | Verdict |
|---|---|---|---|---|---|
| **China Shenhua** | **33 of 47 (70.2%)** | 7 of 8 | 5.0% | 10.4% | **Caution, close to worth building** |
| **China Coal** | **22 of 38 (58%)** | 5 of 8 | 8.1% | 11.0% | **Caution** |

- **Shenhua meets every condition we fixed in advance, but by a single win.** 70% was needed. The independent reviewer advised holding it at caution, and we agree. That is a judgement made after seeing the result, not the frozen rule's own output.
- **China Coal was the check on Shenhua:** same method, nothing changed. It cut the average miss by a quarter but did not win reliably.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any volume, price or revenue was read. Nothing is fitted.

- Take last quarter's revenue.
- Multiply it by the change in volumes sold since last quarter. Each product counts at its average price in the last full year (coal and electricity for Shenhua; own coal, traded coal and chemicals for China Coal).
- The forecast date is the day the notice for the quarter's last month comes out.

A **win** means our miss was smaller than the hardest simple forecast's. For Shenhua that is "same quarter a year ago times latest growth"; for China Coal, "same as last quarter".

| Quarters | Shenhua won | Our miss | Rival's | China Coal won | Our miss | Rival's |
|---|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **33 of 47** | **5.0%** | **10.4%** | **22 of 38** | **8.1%** | **11.0%** |
| 2016 on, outside 2020 to 2023 | 21 of 27 | 5.4% | 11.0% | 15 of 27 | 7.7% | 9.0% |
| Last 8 (2024Q4 to 2026Q3) | 7 of 8 | 9.9% | 14.4% | 5 of 8 | 5.2% | 8.9% |
| 2020 to 2023 | 7 of 16 | 6.6% | 7.8% | 10 of 16 | 8.8% | 15.0% |

**Lead:** Shenhua 4 to 73 days, usually about two weeks. China Coal 7 to 73 days, usually about three.

**Added coal price (cannot rescue a verdict):** correcting for the world coal price gave Shenhua 31 of 47 and China Coal 22 of 38 (miss 7.3% instead of 8.1%). Neither changes the verdict.

## How fragile is Shenhua's pass?

One lost win puts it under 70%. The reviewer tried the reasonable alternatives:

| Change | Won outside 2020 to 2023 | Meets every condition? |
|---|---|---|
| As scored | 33 of 47 (70.2%) | Yes |
| Leave out the three 2011 quarters rebuilt by hand | 31 of 44 (70.5%) | Yes |
| Leave out all of 2026 (takeover year) | 31 of 44 (70.5%) | Yes |
| Leave out April to June 2018 (no June notice exists) | 32 of 46 (69.6%) | **No** |
| Leave out April to June 2026 (mixed accounts) | 32 of 46 (69.6%) | **No** |
| Judge against "same as last quarter" instead | 36 of 47, but 4 of the last 8 | **No** |

- **The 7 of the last 8 flatters it.** The rival had become a weak one. Against "same as last quarter" it won 4 of the last 8.
- **April to June 2026 is a win in name only.** Shenhua took over other businesses in March 2026. We missed by 41% and the rival by 42%.
- **The volumes do carry information.** They explain revenue changes beyond the usual seasonal pattern, about one for one at Shenhua and two thirds at China Coal (reviewer's test).

## What went wrong on the way

- **The first Shenhua run was wrong** (`out_shenhua_first.txt`: 31 of 47, average miss 20%, a skip). The March 2011 notice prints single months only, and we had read them as totals for the year so far. That spoiled three quarters. We first left them out (`out_shenhua_no2011.txt`), then rebuilt them from the single-month notices of the time. The fix came after we had seen the first result, so we show both.
- **We had left out Shenhua's own yearly revenue target**, which our rules say to score. Less nine months of actual revenue, it gives October to December. The reviewer caught this. The targets are far too low as a rule: they missed by 34% on 9 quarters, against 11% for the usual rival. Nothing changes.

## Weak points

- **Prices.** The method holds prices at last year's average, so it is late when coal prices jump: 20% too low in October to December 2016 for Shenhua, and 13% to 18% too low through late 2021.
- **China Coal has gaps.** It did not print revenue in several quarterly reports, so April 2011 to September 2013 has no scored quarters after 2011Q2.
- **Judgement calls:** coal-fired electricity prices stand in for Shenhua's average electricity price in 2011 to 2013 (not printed), and the July 2018 notice stands in for the missing June one.
- **Accounting:** some fourth quarters are a full year less nine months, restated a year later. The first-printed figures give the same score.
- We did not compare with analysts' forecasts.

## Checks (independent reviewer)

- Rebuilt both forecasts with separate code: every quarter matches.
- Searched every volume, price and revenue figure in its source document, and read every miss over 10% by eye: no scored number is wrong.
- Every input was public on its forecast date.
- **Our own check after the review:** we read all 59 profit alerts and similar announcements since 2011. Eight print revenue. Six of those were already our results dates; the other two (Shenhua's for 2010, China Coal's for 2011) concern quarters we do not score. None gave revenue away before a forecast date.

## Sources

- Monthly operating notices and results announcements: [HKEXnews](https://www.hkexnews.hk/), read by script. This rests on permission from HKEX that the project owner reported on 21 December 2026, for academic research. The documents themselves are not republished here.
- [World Bank commodity prices](https://www.worldbank.org/en/research/commodity-markets) (Australian coal) and European Central Bank exchange rates, for the side line only.
- Files: `revenue_*.csv` hold the revenue scored and `out_*/periods.csv` each quarter's forecast. The volume and price tables stay on our computer because of HKEX's terms; the scripts rebuild them.
