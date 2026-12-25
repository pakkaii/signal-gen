# ENAV: quarterly en-route revenue from Italy's billed traffic (25 December 2026)

**Verdict: too few quarters to judge** (11 counted, 12 needed). The forecast itself is very close. Against the simple forecasts it would meet the win and miss bars. Against ENAV's own guidance and early traffic remarks it won 7 of 11, or 6 to 9 depending on how some remarks are read. Only one quarter has dated proof that the last month was out in time. Independently reviewed: see `review.md`.

**Question.** ENAV runs Italy's air traffic control. Airlines are billed for "service units" (distance flown combined with aircraft weight) at a fixed price per unit. Eurocontrol publishes both. Do they give ENAV's quarterly en-route revenue before the results?

**Short answer: yes, to within 0.4% on average,** because it is nearly the invoice itself. The hardest simple forecast missed by 2.25%.

| Quarters | Our miss | Hardest simple forecast | Won | Company's own number, the closer one | Won |
|---|---|---|---|---|---|
| **Counted (Q1 2024 to Q3 2026)** | **0.39%** | **2.25%** | **10 of 11** | **1.05%** | **7 of 11** |
| Last 8 | 0.41% | 2.22% | 7 of 8 | 0.81% | 4 of 8 |
| Without Q3 2026 (partly seen beforehand) | 0.38% | 2.12% | 9 of 10 | 0.97% | 6 of 10 |
| 2021 to 2023 (not counted) | 0.93% | 30.2% | 12 of 12 | none collected | |
| All 23 | 0.66% | 16.8% | 22 of 23 | | |

- **Hardest simple forecast:** a year ago x change in the unit rate x last quarter's traffic growth.
- **Others:** last quarter 27.0%, year ago 8.2%, year ago x latest growth 3.7%, two-year average 12.1%, rate change only 7.5%, rate x the regulator's traffic plan 2.6%.
- **Company's own number** means last year's revenue, moved by the price change and by the traffic growth ENAV itself has stated. Its full-year traffic guidance missed by 2.3% and we won 10 of 11. Its early remarks about one or two months missed by 1.1% (9 quarters), and we won 6 of 9.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` and committed at 17:36:05 on 25 December. The working log shows the first ENAV report opened at 17:36:08. Nothing is fitted.

**Forecast = service units in the quarter x unit rate x last reported quarter's ratio of revenue to that product**

The ratio is about 0.9 because part of the price goes to other bodies. It has stayed between 0.892 and 0.914 since 2022. Side versions, which cannot decide the verdict:

| Version | Miss | Won against simple | Won against the company's number |
|---|---|---|---|
| Ratio of the same quarter a year ago | 0.16% | 11 of 11 | 9 of 11, last 8: 6 |
| The same, with its latest drift | 0.22% | 11 of 11 | 8 of 11, last 8: 5 |
| First two months only (about a month earlier) | 0.42% | 10 of 11 | 8 of 11, last 8: 5 |

**The main version may have been the wrong pick.** The ratio is slightly seasonal, highest in summer, so it runs low in the second and third quarters and mostly high in the fourth and first. The year-ago ratio did better on these 11 quarters, but worse in 2021 to 2023 (1.94% against 0.93%). Any switch must start its own count with Q4 2026.

## Doubts

1. **This is not the revenue investors see.** The regulator's "balance" then takes money back or adds it. In Q1 2025 billed revenue rose 17.1%, but en-route revenue after the balance fell 0.6%.
2. **The input is public and analysts use it.** On ENAV's 2025 and 2026 calls they cite Eurocontrol's traffic data and forecasts. We did not compare with analysts' forecasts.
3. **Tiny differences decide the company-number record.** All four losses are by less than 0.7 points. With 1% random error in our forecast, wins against the company's number fall to 6 of 11. Against the simple forecast they stay at 9. The reading of spoken remarks matters too:

   | Remark read another way | Won of 11 | Last 8 |
   |---|---|---|
   | As in this study | 7 | 4 |
   | Q2 2026: 5.1% growth (Eurocontrol's forecast) in place of 4.1% (ENAV's budget), both said on one call | 6 | 3 |
   | Q1 2025: 7.1% for three months in place of 7.35% for two | 8 | 5 |
   | Q4 2025: 5.9% so far in place of 6.2% for the year | 8 | 5 |

4. **Dated proof of posting is thin** (below).

**One unusual quarter.** Leaving out any single quarter keeps our miss at 0.15 to 0.18 of the hardest simple forecast's. The one loss is Q2 2025 (0.38% against 0.15%).

## Why only 11 quarters

Quartr starts with Q1 2020. The 2018 and 2019 reports were not reachable in a permitted place:
- **ENAV's site** limits copying to "personal, non-commercial, use only".
- **The official storage site** (emarketstorage) bars robots.
- **MarketScreener** refused our request.
- **aerobernie.com**, which reprints ENAV releases, forbids reproduction.

2019 figures appear beside the 2020 ones, but without 2018 there is no year-ago rival. For information, the formula missed the last three quarters of 2019 by 0.4% to 0.7%.

**Q4 2026 would be the 12th quarter** (results expected 25 March 2027). Another win would make 11 of 12 against the simple forecast, and 8 of 12 (67%) with company numbers in, on our reading of the remarks.

**Live, with October and November only** (+5.0% on a year earlier): EUR 197m to 198m for the quarter, against 191.2m a year ago.

## Live forecast for October to December 2026

Set up on 25 December 2026, before the quarter ended. `forecast_live.py` runs the test's own code on Eurocontrol's file once December is posted (mid-January) and saves one row before ENAV's results (about 25 March 2027, Quartr's estimate). Its check rebuilds all 364 tested values with none different. Three lines are on the [scoreboard](../scoreboard/SCOREBOARD.md):

- **The main formula** against the hardest simple forecast: EUR 203.6m, already fixed.
- **The main formula against ENAV's own guidance** of about 7% traffic growth in 2026: EUR 200.9m. ENAV gave no October figure on its November call ([transcript](https://web.quartr.com/m/events/673399)).
- **The year-ago-ratio version,** which did better in the test and starts its own count here.

## Timing

Eurocontrol bills in the middle of the next month. The six dated issues found carry dates 14 to 17 days after month end; their files were last saved 15 to 21 days after. We assume the 25th.

| Quarter | What shows the third month was out by the 25th | Results | Days |
|---|---|---|---|
| Q1 2024 | timetable only | 14 May 2024 | 19 |
| Q2 2024 | timetable only | 5 Aug 2024 | 11 |
| Q3 2024 | timetable only; ENAV said October arrived on the morning of 14 November | 14 Nov 2024 | 20 |
| Q4 2024 | timetable only | 1 Apr 2025 | 66 |
| Q1 2025 | timetable only; ENAV said April arrived on 14 May | 14 May 2025 | 19 |
| Q2 2025 | timetable only | 31 Jul 2025 | 6 |
| Q3 2025 | timetable only; the August issue is dated 16 September | 12 Nov 2025 | 18 |
| **Q4 2025** | **issue dated 14 January, file saved 15 January 2026** | 23 Mar 2026 | 57 |
| Q1 2026 | billing calendar: 11 April; on one call ENAV said both "the second half of April" and "only at the end of April" | 12 May 2026 | 17 |
| Q2 2026 | billing calendar: 14 July | 3 Aug 2026 | 9 |
| Q3 2026 | billing calendar: 13 October (the September file was later overwritten) | 12 Nov 2026 | 18 |

- **Middle lead: 18 days.** With two months only, about a month more.
- **Revisions: none found.** In three older issues, every month of the year matched the later issue exactly. The dashboard file we used differs from them by at most 0.34% in any month; using the issues instead gives 0.38%.
- **Fourth-quarter figure:** the March press releases do not print en-route revenue. On the 2024 and 2026 calls ENAV gave its growth, enough to work it out. For April 2025 we could not confirm it. Using the third quarter's ratio for every first quarter gives 0.50%, still 10 of 11.
- **Rate:** set for the calendar year; Italy's does not change monthly. ENAV's reports show the same rates for 2021 to 2026.

## Sources and terms

- **Eurocontrol** service units: [monthly file](https://www.eurocontrol.int/ServiceUnits/Dashboard/DataDownload/MonthlyEnRouteSUComponents.xlsx) and [follow-up files](https://www.eurocontrol.int/publication/en-route-service-units-monitoring); rates: the sheet behind [its unit rates page](https://www.eurocontrol.int/ServiceUnits/Dashboard/EnRouteUnitRates.html). The site's [disclaimers](https://www.eurocontrol.int/info/disclaimers) and [terms of use](https://www.eurocontrol.int/info/privacy-and-website-terms-use) set no limit on use. The notice in the file, in full:

  > © European Organisation for the Safety of Air Navigation (EUROCONTROL) This data is published by the EUROCONTROL Aviation Intelligence Unit in the interest of the exchange of information. It may be copied in whole or in part providing that this copyright notice and disclaimer are included. The information may not be modified without prior written permission from the EUROCONTROL Aviation Intelligence Unit. The information does not necessarily reflect the official views or policy of EUROCONTROL, which makes no warranty, either implied or express, for the information contained in this document, including its accuracy, completeness or usefulness.

  "May not be modified" could cover sums, so **Eurocontrol's units and rates are not published here**, monthly or quarterly. `rates.csv` and `periods.csv` stay on our computer; `periods_public.csv` has our forecasts in euros and the results only.
- **Quartr**: ENAV's own figures and remarks, one link per value in `revenue.csv`, `guidance.csv` and `early_traffic.csv`. Early remarks are for flights, not service units, in four of nine quarters. "Slightly below 6%" was entered as 5.9%.
- **Seen before the rules were fixed:** January to September 2026 en-route revenue, the 7% guidance for 2026, Q1 2019 revenue (a search summary), Italy's service units for 2024 to 2026, and all rates.
- **Rule slips:** several Quartr calls were sent at once. That brought a 429, so three March slide decks were not read.
- **Full-year release dates** are the dates of the results calls. The 2025 annual report's own file is stamped 14 April 2026, still before 25 April.
