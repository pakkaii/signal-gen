# DH Group (formerly Duna House): revenue from its own quarterly loan notices (24 December 2026)

Independently reviewed: see [review.md](review.md). The reviewer agreed with the verdict and found no input errors.

**Question.** DH Group is paid a commission for arranging home loans and selling homes in Hungary, Poland and Italy. A few days after each quarter it says how many loans it arranged and how much commission its agents earned. Does that give its revenue, about seven weeks before the results?

**Short answer: caution.** The notices make the forecast error about half as large as the best simple forecast's. But they do not win often enough: **11 of 19** quarters against the hardest rival, where a pass needs 14.

| Quarters | Our miss | "A year ago x latest growth" | Won | "Same as last quarter" | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **3.8%** | **7.1%** | **11 of 19** | 7.6% | 14 of 19 |
| 2018 and 2019 | 4.9% | 8.3% | 4 of 8 | 7.3% | 5 of 8 |
| 2024 on | 3.0% | 6.3% | 7 of 11 | 7.8% | 9 of 11 |
| Last 8 | 3.4% | 4.5% | 4 of 8 | 9.3% | 6 of 8 |
| 2020 to 2023 (not counted) | 3.0% | 27.1% | 15 of 15 | 14.5% | 13 of 15 |

- **Why not a pass?** Our scorer picks the hardest rival from the quarters before the last 8. It picked "same as last quarter", and the formula beats that well enough to pass (14 of 19, 6 of the last 8). But over all 19 quarters "a year ago x latest growth" was harder. The rule fixed beforehand says the formula must then beat that one too, and it does not.
- **Lead:** usually 51 days, shortest 43.
- **Direction:** it called the rise or fall from the quarter before correctly in 16 of 19.

Forecasts of a reported figure, not investment advice.

## The figure

**Services revenue:** loan broking plus property services, as first printed. Loan broking was about 93% of it in the last two quarters, and 90% to 92% in 2025.

Group revenue also holds sales of flats the company builds, which swing it badly. They were more than half of revenue in January to March 2018. The reports print them apart, so they are left out. In 2025 the company merged three property segments into one; the sum is the same thing before and after.

## The method

Fixed in `frozen_choices.json` before any volume or revenue table was read. Nothing is fitted.

**Forecast** = last quarter's Italian revenue x growth in Italian loans, + the rest of loan-broking revenue x growth in Hungarian and Polish loans, + property revenue x growth in agents' commission.

- **Exchange rates** need no separate source: the notices already give loans in forint.
- **Both quarters of each growth rate come from the same notice,** so later corrections do not disturb it.
- **Italy** was bought in January 2022. That first quarter is not scored, because no quarterly Italian revenue was public.
- **Spain** (bought into in November 2025) is left out of the commission, because its sales are not in group revenue.

## Does the country split help?

| Form | Miss | Against "a year ago x latest growth" | Against "same as last quarter" |
|---|---|---|---|
| **Our formula** | **3.8%** | 11 of 19 | 14 of 19 |
| One growth rate for all loans, property apart | 4.5% | 10 of 19 | 12 of 19 |
| Last quarter's revenue x growth in total loans | 6.0% | 11 of 19 | 10 of 19 |
| A year ago x growth in loans x change in revenue per loan | 6.5% | 9 of 19 | 11 of 19 |

Yes, a little. Most of the gain over the plain loan count comes from treating property apart; Italy apart adds the rest.

For information, not the verdict:
- **Loan broking alone:** miss 5.7% against 11.9%, won 13 of 19 against "a year ago x latest growth" and 14 of 19 against "same as last quarter".
- **Whole group revenue, flats held flat:** miss 10.9% against 13.3%, won 12 of 19. The flats spoil it, mostly before 2024: from 2024 on this miss is 3.95%.

## How fragile is it?

| Test | Against "a year ago x latest growth" | Against "same as last quarter" |
|---|---|---|
| Without October 2018 to March 2019 (bought a Polish broker; Hungary ended a savings subsidy) | 10 of 17, 2.9% / 6.2% | 13 of 17, 2.9% / 7.1% |
| Without January to March 2025 (segments merged) | 10 of 18, 3.7% / 7.0% | 13 of 18, 3.7% / 7.6% |
| Random error of 2% added to our forecast | about 12 of 19 | about 13 of 19 |

- **One win fewer** against "same as last quarter" (13 of 19, 68%) would miss the 70% bar there too.
- **It is three wins short** against the harder rival, so it is not "close to worth building".

## Weak points

- **Year-end pattern.** The forecast was about 5% too low in October to December of both 2024 and 2025, and about 5.5% too high in the quarter after each. Revenue per loan seems to rise at year end. A formula that allows for this may do better, but it was noticed after scoring, so it can only be tested on new quarters.
- **Steady growth helps the rival.** In the last 8 quarters revenue grew smoothly, and "a year ago x latest growth" missed by only 4.5%.
- **Two early quarters missed by over 10%:** October to December 2018 and January to March 2019, round the Polish purchase and the end of the Hungarian subsidy.
- **Italy's figure is the whole country's revenue,** including a small property business in 2022 and 2023.
- **Only 19 quarters count.** Eleven wins could be luck.

## Early news looked for

- **Yearly forecasts:** all nine papers give profit only, never this revenue. So there is no company target to beat.
- **Shareholder papers in November 2025 and 2026** hold accounts to September, published 15 to 17 days before the results. They cover only the parent company (HUF 0.3bn to 0.4bn in nine months), not the group.
- Other papers between notice and report were checked by title only. Analysts' notes and press interviews were not checked.

## Checks

- **Reading:** in every loan and commission chart the countries add up to the printed total. The workbooks print the same volumes from 2020 on. They match apart from small revisions and two large ones: Polish loans for April to June 2020 (first HUF 37.7bn, later 42.9bn) and Polish commission for April to June 2026 (first HUF 1,160m, later 1,041m). The first print is used. For 2017 to 2019 there is no such cross-check.
- **Revenue:** all 39 quarters add up to the printed group total.
- **By hand:** one commission chart (October to December 2025) and one quarter's revenue (July to September 2021), both listed in `frozen_amendment.json`.
- **Order kept in the public record:** rules and scorer, then inputs, then the first score (`out_first.txt`).

## For a live forecast

The next notice, for October to December 2026, should come about 8 January 2027. A December 2026 notice speaks of preparing accounts in euro; if that starts, the forint figures here would need converting.

## Sources

DH Group's [publications page](https://dh.group/kozzetetelek): 39 quarterly notices, 39 reports with workbooks, 9 yearly forecasts. Its robots file allows scripts, and no terms or copying notice was found on the pages opened. The Budapest exchange's site was down (error 502) and was not used.
