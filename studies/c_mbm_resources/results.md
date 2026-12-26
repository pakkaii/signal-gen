# MBM Resources: car dealer revenue from Malaysia's public car register (26 December 2026)

**Draft, not yet independently reviewed.**

**Question.** MBM Resources (5983, Kuala Lumpur) sells Perodua, Volvo and Volkswagen cars. A government file lists every car registered in Malaysia, by make. Does counting those makes give the company's quarterly car revenue before it reports?

**Short answer: caution.** The count cuts the average miss by about a third and won 24 of 35 quarters. A pass needs 25, so it is one short. A second warning: since 2024, counting all cars of every make has done slightly better than counting the group's own makes. Knowing the make has added nothing lately.

| | Won | Our miss | "Average of the last four quarters" misses by |
|---|---|---|---|
| **Outside 2020 to 2023 (counted)** | **24 of 35 (69%)** | **4.5%** | **6.6%** |
| Before 2020 | 17 of 24 | 5.3% | 6.9% |
| 2024 on | 7 of 11 | 3.0% | 6.0% |
| **Last 8** | **6 of 8** | **2.8%** | **6.7%** |
| All, with 2020 to 2023 | 38 of 51 | 5.5% | 14.3% |

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any reported figure was put in a table. Nothing is fitted.

- **Figure:** revenue of the Motor Trading segment for the quarter, as first printed. It is 82% to 90% of group revenue and keeps the same meaning throughout. Group revenue includes a one-off property sale in 2015 and drops a wheel plant in 2019, so it is only a second figure here.
- **Forecast:** this quarter's registrations x the segment's revenue per registered car over the last four quarters.
- **Weights:** a Perodua counts 1, a Volvo 20, a Volkswagen 4. These are guesses about price and about the group's share of each make. The company prints only percentage changes by make, not units.
- **Forecast date:** ten days after the quarter ends. The company reports 38 to 49 days later, usually 45.
- **Quarters:** January 2014 to September 2026, 51 in all, 35 outside 2020 to 2023. None was left out.

**Rivals that use no registrations:** twelve, named beforehand. They are last quarter; a year ago; a year ago x latest growth; averages of the last three, four and six quarters; a two-year average; last quarter x usual season; and four combinations. "Average of the last four" was the hardest. "Same as last quarter" missed by 9.1%, "a year ago" by 8.8%. The company gives no revenue target.

## Does the make matter?

| Rival or version | Its miss, counted | We won | Its miss, last 8 | We won, last 8 |
|---|---|---|---|---|
| All cars of every make, same formula | 6.4% | 21 of 35 | 2.8% | 3 of 8 |
| Perodua only, no weights | 5.2% | 17 of 35 | 3.3% | 5 of 8 |

- **Against the whole market the grade is also caution,** but since 2024 we won only 3 of 11 (3.0% against 2.5%).
- **The whole-market count works largely because Perodua is about 40% of it.** Counting only makes the group does not sell misses by 8.6%, worse than no signal. This was looked at after the score.
- **Second grade, against our own shorter formulas: skip.** Our weights cut the average miss a little but did not win more often than counting Perodua alone. A live forecast could use Perodua only.
- The three-ratio form suggested at the start (a year ago x growth in registrations x latest growth in revenue per car) missed by 8.0%, worse than no signal.

## How fragile is it?

- **One more win would have met every mark.** One fewer leaves it at caution.
- **Taking out any single counted quarter:** 24 times still caution, 11 times "worth building". Never skip.
- **Without the quarters around the 2015 and 2018 tax changes:** 20 of 30, 4.3% against 6.2%.
- **Without quarters I had seen something about:** 14 of 21, 5.0% against 6.4%.
- **Group revenue instead of the segment:** 23 of 35, 5.8% against 8.4%, last 8: 5. Also caution.
- **Other weights, tried afterwards:** 20 to 25 of 35, miss 4.6% to 5.2%.
- **Letting only 80% of revenue move with registrations, tried afterwards:** 26 of 35, 4.4%, 7 of the last 8. That would meet the marks, but it was chosen after seeing the score and does not count. It is a fair idea to fix now and test on new quarters. The Tan Chong test pointed the same way.

## Where it goes wrong

- **The dealers' share moves.** Revenue per weighted car fell about a fifth from 2014 to 2023 and has risen since. The formula follows with a delay.
- **Year-end is too high.** Forecasts for October to December run 3.8% high on average. The worst were 2015Q2 (16% too high), 2019Q4 (14%) and 2014Q4 (12%).
- **Not everything is a counted car.** Servicing, spare parts, and Daihatsu and Hino trucks are in the segment but not in the file. Mitsubishi (sold until about 2019) and one Jaecoo dealership (from August 2024) were left out on purpose.

## Next live forecast

October to December 2026. The December registrations should be out around 10 January 2027. The company has reported the fourth quarter between 20 and 28 February. The file we hold ends on 30 November. No schedule was set up.

## Weak points

- **The register is today's copy.** Later corrections cannot be seen, and we cannot show that this file was public in earlier years. The ten-day delay comes from one file stamp.
- **Others can do this too.** The car industry association publishes sales by make each month.
- **Five of the 51 segment figures were read by eye** (2023Q3, 2024Q3 to 2025Q2), because table rows are shifted in the text of those reports. Each matches a sentence in the same report. The figures for 2011Q4 and 2012Q1, used only as inputs, come from later reports.
- **Fourth-quarter figures are often revised** in later reports, mostly by 1% to 5%, and by 10% for 2012. First prints are used. The planned rerun with restated year-ago figures leaves our score and the hardest rival's unchanged, because neither uses them.
- **Effects of Lunar New Year and Eid were not tried** as a separate rival.

## What was seen before the rules were fixed

- The idea note gave the segment's revenue for April to June 2015 and its fall on the year.
- While checking brand names in reports with the numbers masked, I read words such as "slight decline" for many quarters from 2022 on. All 21 affected quarters are listed in the frozen file.
- Yearly registrations by make were on screen. No quarterly count was.

## Sources and terms

- **Registrations:** [data.gov.my](https://data.gov.my/data-catalogue/registration_transactions_car), Road Transport Department Malaysia, CC BY 4.0. Files reused from the Tan Chong test and summed by us.
- **Revenue and dates:** the company's own [quarterly reports](https://mbmr.listedcompany.com/financials.html) and list of announcements. The [terms](https://mbmr.com.my/terms-of-use/) say the information "may not be reproduced without our prior consent except for private use (non-commercial)". The owner ruled this is private use. Reports and ringgit tables stay local; only scores are published. The robots file allows general scripts. 98 requests, 10 seconds apart, none refused.
- **Presentations are not used.** They say they may not be "reproduced or recorded without prior written permission". One was downloaded before I read that line, seen only with numbers masked, and deleted.
- **A slip:** `revenue.csv`, with the company's figures, went into the local commit c555ef6. My first attempt to take it out (7c8f703) did not work; it was removed in the commit after 4958ad8. It is still in the local history. The owner should decide what to do about it before any push.

## Order of work (UTC, 26 December 2026)

| Step | Commit | Time |
|---|---|---|
| Rules and scorer | a34780f | 15:19 |
| Inputs | c555ef6 | 15:32 |
| Failed attempt to take the figures out | 7c8f703 | 15:32 |
| First score, once, unchanged | 2c65788 | 15:33 |

**Versions tried:** before the score, one main formula, four shorter ones and four whole-market ones. After it, the second figure and ten looks in `checks.py`. First output: `out_first.txt`; later: `out_motor_restated.txt`, `out_group_first.txt`, `out_group_restated.txt`, `out_checks.txt`.

Forecasts of a reported figure, not investment advice.
