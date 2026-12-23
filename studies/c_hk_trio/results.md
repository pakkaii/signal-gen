# Great Wall Motor, China Southern Airlines and BYD: quarterly revenue from their own monthly notices (23 December 2026)

**Question.** Each month, Great Wall and BYD (Chinese carmakers) publish how many vehicles they sold, and China Southern (one of China's biggest airlines) publishes how much passenger and cargo traffic it carried. Do those counts give the quarter's revenue before the results?

**Short answer: build with caution, for all three. Great Wall is close to worth building.**

| Company | Won outside 2020 to 2023 | Last 8 | Our miss | Hardest simple forecast's miss | Verdict |
|---|---|---|---|---|---|
| **Great Wall Motor** | **27 of 36 (75%)** | 5 of 8 | 4.8% | 12.2% | **Caution, close to worth building** |
| **China Southern** | **18 of 26 (69%)** | 5 of 8 | 2.7% | 6.9% | **Caution** |
| **BYD** | **11 of 18 (61%)** | 5 of 8 | 6.2% | 10.8% | **Caution** |

- **Great Wall meets every condition, with nothing to spare in the last 8 quarters.** It needed 5 and got 5. A rule fixed before we read any figure says that a pass one lost quarter would undo is recorded as caution.
- **China Southern misses the 70% line by one win, and its edge has faded.** In the last 8 quarters its average miss was 5.0%, against 4.8% for the simple forecast.
- **BYD is closer on average but not reliable from quarter to quarter.**

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any volume or revenue was read. Nothing is fitted in the main forecasts.

- **Great Wall:** last quarter's revenue x the change in vehicles sold.
- **BYD:** the same, but only for the car share of revenue (43% to 81%, from its latest half-year or full-year results). The rest, mostly phone parts and assembly, is held at last quarter's level.
- **China Southern:** revenue in the same quarter a year ago x the growth in traffic, with each kind of traffic counted at last year's average fare, x last quarter's yearly change in revenue per unit of traffic. It looks back a year because air fares are seasonal.

The forecast date is the day the notice for the quarter's last month comes out. A **win** means our miss was smaller than the hardest simple forecast's. For all three that is "same quarter a year ago times latest growth".

| Quarters | Great Wall won | Miss, ours / rival's | China Southern won | Miss | BYD won | Miss |
|---|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **27 of 36** | **4.8% / 12.2%** | **18 of 26** | **2.7% / 6.9%** | **11 of 18** | **6.2% / 10.8%** |
| Last 8 (2024Q4 to 2026Q3) | 5 of 8 | 4.7% / 9.6% | 5 of 8 | 5.0% / 4.8% | 5 of 8 | 6.7% / 13.2% |
| 2020 to 2023 | 11 of 16 | 7.1% / 29.5% | 14 of 16 | 10.8% / 36.4% | 13 of 16 | 8.9% / 19.7% |

**Lead before the results:** Great Wall 4 to 86 days, usually about 17. China Southern 11 to 75, usually about 30. BYD 19 to 85, usually about 29.

**Fuel price (China Southern, cannot rescue a verdict):** adjusting for the yuan price of oil changed the average miss from 2.71% to 2.68% and won the same 18 quarters. By design it needed 12 earlier quarters to learn from, and it was switched on in only 3 of the 26. So this says little about whether fuel helps.

## How fragile are the verdicts?

- **Great Wall is otherwise sturdy.** The reviewer found that it meets the conditions against each of the four simple forecasts, with the record ended at any of six earlier points, and with every forecast shifted by up to 2%.
- **China Southern is on the edge of 70%.** One quarter (2016Q2) was lost by 0.04 points. Using the revenue line of the international accounts up to 2018, which is slightly higher, gives 20 of 26. It would still be caution, because the last 8 quarters fail.
- **BYD's close calls were losses.** Raising every forecast by 1% would have passed, but we only know that afterwards.

## Weak points

- **Prices and mix are not in the car forecasts.** Notices count vehicles, not what they sold for. Great Wall's 2018Q3 was 17% too high; BYD's 2025Q1 was 17% too high and 2026Q2 13% too high.
- **China Southern's latest forecast was poor:** 13% too high for July to September 2026. It assumes last quarter's yearly change in fares carries on.
- **BYD used two sets of accounting rules until 2021.** We used Chinese rules throughout, as its first- and third-quarter reports do. For 2018 to 2020 the April to June figures, and for 2019 to 2021 the October to December ones, come from documents published later. That gives some forecasts a figure our files do not show was public at the time. With only what the files show was public, BYD wins 10 of 18 (7.1% against 10.4%); with the figures as printed then, 11 of 18. Both are still caution (reviewer's runs).
- **BYD's definition of its car business changed in 2022,** when batteries moved into it.
- **Notices published only in Chinese were not read.** One could have given revenue earlier than our dates.
- We did not compare with analysts' forecasts.

## Other rival forecasts looked for

- **Great Wall** gives targets for vehicles sold, not revenue, in its results documents and 2012 to 2019 annual reports. Five share-plan notices give no revenue target either.
- **BYD's** staff share plans set a least yearly revenue growth (30% for 2022, 20% for 2023 and 2024, 10% for 2025 and 2026). A floor does not pin a quarter, so it is only a check: it missed by 13.2% on 11 quarters against 12.3% for the usual rival, and nothing changes (`out_byd_floors.txt`). The reviewer spotted these; we had missed them.
- **China Southern:** none found.

## Checks

An independent reviewer rebuilt all three forecasts with separate code, and every main and simple forecast matches. They re-read 131 of the 133 volume notices with a different tool and looked up every revenue figure in its source document, and found no wrong figure.

The reviewer corrected two dates. A Great Wall alert of 12 January 2017 gave a range for 2016 revenue, and a BYD alert of 30 January 2023 gave a floor for 2022. Both results dates were moved earlier. No win or verdict changed. First outputs are kept (`out_*_first.txt`).

## Forward test

Forecasts of October to December 2026 will be saved before the results by `forecast_live.py`: Great Wall and BYD on 7 January 2027, China Southern on 18 January. Rehearsed on July to September 2026, the script gave the same three forecasts as the test. Results are scored on the [scoreboard](../scoreboard/SCOREBOARD.md). One result does not change a verdict.

## Sources

- Notices, results and alerts: [HKEXnews](https://www.hkexnews.hk/). The site's terms forbid scripts without permission. The owner reports written permission from HKEX for academic research (21 December 2026), which we have not seen. Volume and fare tables are not republished.
- Oil price: World Bank Pink Sheet. Exchange rates: European Central Bank.
