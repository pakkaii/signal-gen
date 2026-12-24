# Guangzhou Automobile Group (GAC): quarterly revenue from its own monthly sales notices (25 December 2026)

Independently reviewed the same day: it reproduces and the verdict stands. See [review.md](review.md).

**Question.** Each month GAC (2238 Hong Kong, 601238 Shanghai) publishes how many cars each of its makers sold. Do its own-brand cars (Trumpchi and Aion) give the quarter's revenue before the results?

**Short answer: build with caution.** Outside 2020 to 2023 the forecast's average miss was **9.6%**, against **12.2%** for the hardest simple forecast. It won **22 of 36** quarters (61%); a pass needs 26. **The recent record is poor: 3 of the last 8, with a larger miss than the simple forecast's.**

| Quarters | Our miss | "A year ago x latest growth" | Won | "Same as last quarter" | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **9.6%** | **12.2%** | **22 of 36** | 17.0% | 27 of 36 |
| 2013 to 2019 | 9.5% | 12.1% | 16 of 25 | 13.9% | 17 of 25 |
| 2024 on | 9.8% | 12.3% | 6 of 11 | 24.3% | 10 of 11 |
| **Last 8** (2024Q4 to 2026Q3) | **11.0%** | **9.7%** | **3 of 8** | 24.3% | 7 of 8 |
| 2020 to 2023 (not counted) | 8.9% | 15.1% | 10 of 16 | 16.5% | 13 of 16 |

Against the other two: "a year ago" 25 of 36 (its miss 20.4%); "average of the same quarter in the last two years" 32 of 36 (26.6%).

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue figure was put in a table. Nothing is fitted.

**Forecast = last quarter's revenue x (a x growth in own-brand cars sold + 1 - a)**

- **a** is passenger cars' share of revenue in GAC's newest half-year or yearly results (57% to 74%). The rest (dealers and other trade, parts, finance) is held at last quarter's level. Before March 2016 GAC did not print this split, so all revenue moves with cars.
- **Own-brand cars** come from makers whose accounts are inside group revenue. The Honda and Toyota ventures are not. We counted sales, not production.

Three side forms, fixed beforehand, did worse outside 2020 to 2023:

| Form | Miss | Won |
|---|---|---|
| The rest moves with Honda and Toyota venture sales | 10.6% | 21 of 36 |
| All revenue moves with own-brand cars | 12.0% | 17 of 36 |
| A year ago x car growth x last quarter's change in revenue per car | 18.7% | 11 of 35 |

## The main doubt

**Revenue does not follow car for car.** In January to March 2026 cars sold fell 15% from the quarter before, but revenue fell 32%: we were 31% too high. The next quarter we were 19% too low. Price cuts, mix and dealers' stocks are likely reasons, but we did not test them.

- **Without the worst quarter** (October to December 2013, 37% too high): 22 of 35, 8.8% against 12.2%.
- **Without January to June 2026,** half-seen beforehand: 22 of 34, 8.7% against 12.2%.
- **Without January to March 2025,** when the finance leasing unit left the group: 21 of 35, 9.7% against 12.2%.

## The figure and the count

- **Revenue** is "total revenue from operations" under Chinese rules, as first printed. The Hong Kong results print the same number: the eight half-years checked match. January to March is printed; the others are differences between running totals.
- **Notices start in March 2013.** Those for September to November 2015 listed kinds of vehicle, not makers. So July to September and October to December 2015 are not scored, and January to March 2016 starts from the average of the two.
- **Aion got its own line in 2021;** before that it was inside GAC Motor's. Gonow, a subsidiary, is included, and so is the new brand Aistaland from September 2026.

## Timing

Each of the 52 scored quarters has a dated notice on HKEXnews: see [timing.csv](timing.csv).

| Quarter | Notice | Results | Lead, days (middle value) |
|---|---|---|---|
| January to March | 2 to 13 April | 25 to 29 April | 15 to 27 (20) |
| April to June | 2 to 10 July | 23 to 30 August | 49 to 57 (53) |
| July to September | 8 to 12 October | 24 to 30 October | 14 to 21 (18) |
| October to December | 3 to 7 January | 25 to 31 March | 78 to 85 (84) |

- **Early news:** all 22 profit alerts, share plans and other papers downloaded were searched. None gives group revenue early, and no revenue target was found. On 15 March 2026 GAC printed preliminary 2025 revenue from making cars only, 12 days before the results.
- **Eight results dates** are one or two days before the English document, because the Chinese version seems to have come first. They come from Quartr's dates or from the time of Chinese filings we did not open. No win depends on them.
- **Not checked:** papers published only in Chinese, and analysts' forecasts.

## Checks and sources

- In every notice that prints a total, the makers add up to it. Every revenue figure is looked up by script in its document.
- Rules and scorer were committed first, then the figures, then the first score (`out_first.txt`, unchanged).
- [HKEXnews](https://www.hkexnews.hk/): notices, results and alerts. Its terms forbid scripts without permission; this rests on an owner-reported permission (21 December 2026), which we have not seen. Tables of cars stay local.
- Quartr: results dates, and which makers are subsidiaries.
