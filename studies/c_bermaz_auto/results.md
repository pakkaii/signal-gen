# Bermaz Auto: revenue from Malaysia's public car register (26 December 2026)

**Independently reviewed 26 December 2026: verdict lowered one step, facts corrected below** ([review](review.md)).

**Verdict: build with caution, close to worth building.** The numbers pass every bar. The cap comes from what had been seen: our own earlier notes had set revenue beside car counts for 3 of the last 8 quarters, and for 6 with the year-ago quarters they were compared with. Eneva and Adani Power were held at caution with 3 of 8 seen. **Correction (review, 26 December 2026):** the draft said "worth building".

Counting the group's cars in Malaysia's public register gave a miss of 6.2%, against 13.7% for the best simple forecast ("same as last quarter"). It won **25 of 32** counted quarters and 7 of the last 8, usually 31 days before the results.

**But our exact formula does not earn its extra step.** Last quarter's revenue per car did slightly better than our four-quarter average (5.8% against 6.2%, second grade: skip). The register is what works, not our refinement.

| Quarters | Won | Our miss | "Same as last quarter" misses by |
|---|---|---|---|
| **Outside 2020 to 2023** | **25 of 32 (78%)** | **6.2%** | **13.7%** |
| **Last 8** | **7 of 8** | **5.2%** | **11.5%** |
| Before 2020 | 14 of 20 | 7.1% | 14.5% |
| 2024 on | 11 of 12 | 4.7% | 12.5% |
| 2020 to 2023 (not counted) | 12 of 16 | 5.9% | 23.9% |

A pass needs 23 of 32 and 5 of the last 8. With one or two wins flipped the numbers still pass; with three they do not.

**Two more warnings from the review:**

- **The open file is young.** Its catalogue entry was first added on 25 May 2024, so 22 of the 32 quarters ended before it. On the 10 that ended after it, we won 9, 5.2% against 13.3%.
- **One harder rival would also give "build with caution".** A forecast that learns from past quarters how revenue follows the whole car market misses by 12.4% to 13.0%, and we won only 21 or 22 of 32. It does not decide the verdict by itself: before 2020 it had learned that revenue falls when the market grows. If it may not do that, we won 24 of 32.

## The question

Bermaz Auto (BAUTO, 5248, Kuala Lumpur) sells Mazda cars in Malaysia and the Philippines, and has also sold Kia, Peugeot and XPeng. A government file lists every car registered in Malaysia by date and maker. Does counting the group's cars give its quarterly revenue before it reports?

This is a real count of sales. It is not the company's own sum, and the company prints no car numbers beforehand. But it is no secret: anyone can download the file, and brand sales also reach the press.

## The method

Fixed in `frozen_choices.json` before any revenue figure was listed. Nothing is fitted.

- **Forecast:** 75% is this quarter's cars times the average revenue per car of the last four quarters. The other 25% stays at last quarter's revenue, for service, parts and the Philippines. The 75% was carried over from the Tan Chong Motor test and is a guess.
- **Figure:** group revenue of the three months, as first printed.
- **Forecast date:** 11 days after the quarter ends. On 10 December 2026 the files ran to 30 November.
- **Quarters:** January 2015 to October 2026, 48 in all, 32 counted.

**A brand counts only while a subsidiary sells it,** because only then is it in group revenue. The dates come from the company's reports:

| Brand | Counted | Why |
|---|---|---|
| Mazda | whole period | official models only, 233 private imports left out |
| Peugeot | 1 February 2021 to 30 November 2023 | awarded to an associate in December 2020, which became a 55% subsidiary on 8 June 2021 (corrected) |
| Kia | 1 April 2021 to 28 November 2025 | stake in the distributor, then the agreements ended |
| XPeng | 14 March 2024 to 16 November 2026 | award, then operations ceased |

**Correction, 26 December 2026 (review):** this page said "early in 2021". By our own rule Peugeot should count only from 8 June 2021. No counted quarter changes. In 2020 to 2023 our miss would be 5.7% instead of 5.9%.

The factories that assemble Mazda and Kia are associates, so their sales are not in group revenue. Deepal was also awarded, but none appears in the register.

## Rivals

Nineteen forecasts that do not use the make were named beforehand. The hardest is the same with or without the seven that use the whole car market.

| Rival | Average miss, counted | Last 8 | We won |
|---|---|---|---|
| **Same as last quarter** | **13.7%** | 11.5% | 25 of 32 |
| Half that, half "year ago x latest growth" | 15.3% | 10.9% | 23 of 32 |
| Half last quarter, half market total x average revenue per car | 15.6% | 12.3% | 23 of 32 |
| Average of the last three / four / six quarters | 17.8% / 18.4% / 19.9% | 16.0% / 18.0% / 25.4% | 25 / 25 / 24 of 32 |
| Last quarter x growth in all cars registered | 17.5% | 7.2% | 27 of 32 |
| Year ago x latest growth | 19.6% | 13.6% | 27 of 32 |
| Same quarter a year ago | 25.0% | 30.7% | 25 of 32 |

- On the last 8 quarters alone the hardest was last quarter x market growth. Ours still won 6 of 8, 5.2% against 7.2%.
- Eight more rivals were tried after the score. None beat "same as last quarter" on the counted quarters. **Correction (review, 26 December 2026):** rivals that learn the market's effect from past quarters do; see the warnings at the top.
- No report gives a revenue or sales target, so there is no company forecast to beat.

## Second grade: do our steps earn their place?

| Version | Miss, counted | Last 8 | Won against "last quarter" |
|---|---|---|---|
| **Our formula** | 6.2% | 5.2% | 25 of 32, 7 of 8 |
| With last quarter's revenue per car only | **5.8%** | **4.5%** | 23 of 32, 6 of 8 |
| Last quarter's revenue x growth in cars | 6.8% | 5.8% | 23 of 32, 6 of 8 |
| All revenue moved with cars | 8.2% | 6.3% | 23 of 32, 7 of 8 |
| Year ago x growth in cars | 11.7% | 10.0% | 18 of 32, 6 of 8 |
| Mazda only | 7.4% | 10.2% | 24 of 32, 6 of 8 |
| Side: rough price per model | 5.6% | 5.5% | 27 of 32, 7 of 8 |
| Side: Malaysia and the Philippines apart | 6.6% | 5.0% | 18 of 25, 7 of 8 |
| Side: year ago x growth in cars x change in revenue per car | 9.7% | 7.9% | 22 of 32, 6 of 8 |

Nine versions were scored; the verdict uses only the first. **Counting the added brands matters:** with Mazda alone the last-8 miss doubles.

## Why it works

- **Sales swing a lot.** Revenue moved 15% or more in 10 counted quarters. The formula won all 10 (8.0% against 27.0%).
- **Revenue per car is fairly steady,** changing about 6% a quarter.
- An earlier note rejected this idea on five quarters. It compared each with a year before, which is one of the weakest ways to use the count.
- The twin test on Tan Chong Motor got only 18 of 31. New Nissans had become a small part of its revenue.

## How fragile is it?

| Test | Won | Miss, ours / rival's |
|---|---|---|
| Without the 5 quarters earlier scouts compared | 22 of 27 | 5.4% / 14.4% |
| Without those and 6 more partly seen | 16 of 21 | 5.6% / 13.8% |
| Without all six odd quarters | 20 of 26 | 5.8% / 13.0% |
| Without any one odd quarter | 24 or 25 of 31 | 6.0% to 6.3% / 13.2% to 13.9% |
| Without 7 quarters touched by missing reports | 20 of 25 | 6.2% / 13.9% |
| 50% moved by cars instead of 75% | 27 of 32 | 6.9% / 13.7% |
| Last 3 days of the quarter missing | 25 of 32 | 7.0% / 13.7% |
| First two months only | 23 of 32 | 8.7% / 13.7% |
| First month only | 15 of 32 | 12.8% / 13.7% |

- **Odd quarters, named beforehand and kept in the count:** April and July 2015 (new goods and services tax), July and October 2018 (tax holiday June to August), July 2024 (unsold Peugeots handed back), January 2026 (unsold Kias bought back).
- **The tax holiday** made the forecast 11% too high in both quarters. In October 2018 it still beat a rival that was 30% off.
- The first two months only are enough to pass, about two months before the results.

## Weak points

- **Cheaper cars fool it.** It was 16% too high in April and July 2026, when revenue per car fell. It was too high in 6 of the last 8 quarters. Rough model prices cut those two misses to 13% and 11%.
- **The Philippines is not in the count.** It was about 7% of revenue lately but about 30% in the nine months to January 2018, more than the rules assumed.
- **The register is today's copy.** Later corrections cannot be seen. **Correction (review, 26 December 2026):** the site's public change log dates the first entry to 25 May 2024. Forecasts for quarters before that could not have come from this file, unless an earlier copy existed elsewhere. The makers' association had counts by make then, and the company quoted them.
- **The 11-day delay is assumed for older quarters.** Since July 2024 the last month was posted 6 to 12 days after quarter end, twice on day 12 (added by the review). The shortest lead is 26 days, so a delay about two weeks longer would not matter.
- **Three reports (October 2016, January and April 2017) are gone from the company's site (404).** Their revenue comes from the next year's reports and their dates are assumed.
- **Not checked:** whether the exchange, the parent group or the press gives this revenue earlier. The exchange's site is barred to us.

## Next live forecast

**Set up on 27 December 2026.** `forecast_live.py` works it out with the tested formula, and the [scoreboard](../scoreboard/SCOREBOARD.md) will show it against the result. The simpler form is saved beside it.

- **Quarter:** November 2026 to January 2027.
- **Data:** about 10 January 2027 for the first two months, about 10 February for all three.
- **Results:** about 9 to 16 March 2027, going by past years.
- **Use the simpler form:** last quarter's revenue x (75% x growth in cars + 25%), with the price-weighted version beside it. XPeng counts only to 16 November.
- **So far:** November 2026 shows 946 Mazdas and 10 XPengs, against 1,396 Mazdas a year earlier. One month alone is not a usable forecast.

## Order of work and rules

| Step | UTC, 26 December 2026 | Commit |
|---|---|---|
| Rules and scorer | 14:57:34 | 7a8f968 |
| Inputs | 15:01:00 | d76baca |
| First score, unchanged (`out_first.txt`) | 15:01:21 | 083e9b7 |

- **Rule broken:** inputs and first score were committed about 20 seconds apart, in the same minute. The rules ask for real time between them. The order is right, and neither the rules nor the scorer changed.
- **Seen beforehand, by this tester:** no revenue amount. **Correction (review, 26 December 2026):** our scouts of 18 December had read amounts, with car counts, for April, July and October of 2025 and 2026, and July and October of 2018 and 2019. They had also opened the report that prints January 2025 and January 2026. Without the first ten we won 17 of 22 (5.4% against 14.1%); without all twelve, 15 of 20 (5.8% against 14.2%). Earlier notes gave percent changes for five quarters: July and October 2019, and April, July and October 2026. The last two are the ones the 18 December scout compared. Direction words were also seen for October 2025 and January 2026. That cars swing more than revenue was therefore known when the 75% was kept.
- The reports were read only with amounts masked until the rules were fixed. **Correction (review, 26 December 2026):** this page said all were downloaded before the rules. The last 12 requests came after them.
- **Checks:** in all 34 quarters where it can be tested, our quarters add up exactly to the printed year to date.

## Sources

- **Cars:** [data.gov.my](https://data.gov.my/data-catalogue/registration_transactions_car), Road Transport Department Malaysia, CC BY 4.0. Added up by us; no new download.
- **Revenue, brand dates and results dates:** Bermaz Auto's [quarterly reports](https://www.bauto.com.my/investor.php?check=bursa). Its terms say content "may not be reproduced without our prior consent". Permission reported by the owner, 26 December 2026, for private use; we have not seen it. Reports and the revenue table stay local (`revenue_sha256.txt` holds the table's hash). The changes by quarter in `out_first.txt` would let someone nearly rebuild the table from one published figure (found by the review; for the owner to decide before a push). The site has no robots file (404). 53 reports are listed; 50 were readable.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
