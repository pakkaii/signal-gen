# Contact Energy: half-year operating profit from its own monthly reports (26 December 2026)

**Independently reviewed on 26 December 2026: the reviewer agrees with caution.** See `review.md`. Corrections from the review are marked below.

**Verdict: build with caution.** By the rules fixed beforehand it passed: 11 of 13 half-years won, 1.5% average miss against 6.9%. But a slightly harder simple forecast, found after the score, leaves 9 wins of 13, and 10 are needed. I hold it at caution. *(Review: that forecast is an ordinary one, so it decides. Averages of three or four halves both give 9 wins.)*

**Question.** Contact is one of New Zealand's big power producers and retailers. Each month it prints volumes, prices and unit costs. Do the December and June reports, added up, give the half-year EBITDAF (operating profit before interest, tax, depreciation and value changes) before the results?

**Short answer: yes, to within about NZ$5m, some 20 days early. Most of that is plain arithmetic.** Contact itself prints how to turn the table into the profit of its two businesses. The table lacks head-office cost and, until 2018, bottled gas. An investor learns that nearly the whole profit can be worked out before results day, and roughly how far it will land from the company's outlook. The test does not show that anything about Contact can be foreseen, or that analysts do not already do this sum.

## Scores

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (13)** | **1.48%** | **6.90%** | **11** |
| **The same, against the harder one found afterwards** | **1.48%** | **6.78%** | **9** |
| Last 8 counted | 1.29% | 7.38% | 7 |
| January 2016 to December 2019 (8) | 1.46% | 8.46% | 7 |
| January 2024 on (5, partly seen beforehand) | 1.52% | 4.41% | 4 |
| 2020 to 2023, not counted (8) | 1.93% | 22.90% | 8 |
| All 21 | 1.65% | 13.00% | 19 |

- **Hardest named beforehand:** the company's yearly outlook split by last year's shares; where there was no outlook, the average of the same half one and two years earlier. It was the best of 148 rivals and combinations, picked with hindsight.
- **Found afterwards:** the same, with the average of the last four halves where there was no outlook. We won 7 of the last 8 against it. An average of three halves gives the same: 6.83%, 9 wins. Profit was flat from 2016 to 2018, so averages did well then. We lost January to June 2016 and 2018, July to December 2016, and July to December 2025.
- **Without the five partly seen halves,** only 8 are left, too few for a verdict of their own.
- **One flipped win** against the named rival leaves 10 of 13, still a pass. Leaving out any single half also keeps the pass, but in one case with only 9 of 12.

**Other simple forecasts, 13 halves:**

| Simple forecast | Miss | We won |
|---|---|---|
| Last half | 9.48% | 12 |
| Average of year ago and last half | 10.15% | 11 |
| Year ago x growth in Contact's output | 11.17% | 12 |
| Year ago | 12.65% | 12 |
| Year ago x latest growth | 12.84% | 13 |
| Average of two years | 14.49% | 13 |
| Year ago x power price | 40.82% | 12 |

**The company's outlook,** on the 7 counted halves where it existed (our miss there 1.24%):

| Reading | Miss | We won |
|---|---|---|
| Split by last year's shares | 6.00% | 5 |
| January to June = year less first half; July to December = half the year | 6.05% | 5 |
| Less Contact's own "normal" first half | 6.82% | 6 |
| Raised by last year's beat | 6.85% | 5 |
| Year less first half; first half by last year's share | 7.29% | 4 |

It came close in January to June 2025 (year less first half: 366 against a reported 370). Contact gives one number, so top and bottom equal the middle. We called the right side of the outlook in 6 of 7 halves, and the right side of the year-ago figure in all 13.

## Does our formula earn its steps? (second grade)

| Shorter or other form | Miss | We won | Grade |
|---|---|---|---|
| Plain sum of the table | 6.25% | 11 | worth building |
| Gap of the last half instead of a year ago | 2.77% | 10 | worth building |
| Only the generation and trading part | 4.34% | 9 | caution |
| Ratio in place of difference | 1.28% | 6 | skip |

- **Unlike Meridian, the last step is needed.** The plain sum leaves out head-office cost, so it has run 7% to 10% too high since 2024. On its own it won only 5 of 13 against the hardest rival.
- **Difference or ratio makes no odds.** To the letter, the second grade is "skip" because of the ratio form.

## Method

**Forecast = sum of the table for the half + (year-ago reported profit less year-ago sum).** The year-ago sum comes from the same report, in the same layout, so changes of layout cancel. Nothing is fitted. One main version and three side versions.

- **To June 2018:** (netback less cost of energy) x sales. Netback is what a customer pays less network, metering and service costs. The December 2017 report says both numbers are divided by total sales.
- **From December 2018:** the sum printed in Contact's sheet "New operating segments" (January 2019).
- **January to June** is the twelve months less the first six.

**Settled before the rules were fixed:**
- **Which figure:** first print. "Underlying" where Contact prints it (2023 to 2025), because the table also leaves out one-off changes in a gas storage contract.
- **New accounting standards:** restated year-ago figures were printed in the December 2017 report itself, so they were used. *(Added in review: the same was done for January to June 2024, whose year-ago figure uses the July to December 2022 profit as restated in February 2024: 257, not 246.)*
- **Bottled gas, sold 30 November 2018:** in the figure up to December 2018, out from January 2019, for us and for every rival.
- **Manawa Energy, bought 11 July 2025:** in the table and the figure from that day. The outlook of August 2025 included it, so the rivals knew too.
- **What the report covers:** all six or twelve months, every time.

**Order (UTC, 26 December):** rules and scorer 14:41 (ea2a0d5), inputs 14:45 (eb1c68e), one run, unchanged, 14:46 (1b8633f, `out_first.txt`). The gaps are short, so only the commits themselves prove the order. Later looks are in `checks.py`.

## Timing

Forecast day = four days after the PDF was saved. Three 2025 and 2026 reports went online one to three days after saving. **Middle lead 20 days, shortest 9.** *(Correction, 26 December 2026: the company's own list of reports gives a date for each. Five counted reports were listed after they were saved, by one to three days, June 2019 on 26 July 2019. All were listed before our forecast day. One uncounted report, December 2023, was listed a day after it.)*

| Half | Report saved | Results | Days | Reported, NZ$m | Our miss | Hardest named rival |
|---|---|---|---|---|---|---|
| Jan-Jun 2016 | 28 Jul 2016 | 15 Aug 2016 | 14 | 269 | +1.0% | -0.4% |
| Jul-Dec 2016 | 27 Jan 2017 | 13 Feb 2017 | 13 | 261 | -1.1% | -2.1% |
| Jan-Jun 2017 | 19 Jul 2017 | 14 Aug 2017 | 22 | 233 | +2.6% | +15.2% |
| Jul-Dec 2017 | 30 Jan 2018 | 12 Feb 2018 | 9 | 236 | +1.3% | +9.7% |
| Jan-Jun 2018 | 20 Jul 2018 | 13 Aug 2018 | 20 | 245 | +3.0% | +3.3% |
| Jul-Dec 2018 | 18 Jan 2019 | 11 Feb 2019 | 20 | 291 | +2.0% | -14.1% |
| Jan-Jun 2019 | 23 Jul 2019 (last date in the text) | 12 Aug 2019 | 16 | 227 | +0.6% | +3.3% |
| Jul-Dec 2019 | 22 Jan 2020 | 10 Feb 2020 | 15 | 221 | +0.1% | +19.6% |
| Jan-Jun 2024 | 19 Jul 2024 | 19 Aug 2024 | 27 | 338 | +0.4% | +1.2% |
| Jul-Dec 2024 | 23 Jan 2025 | 17 Feb 2025 | 21 | 404 | +1.4% | -6.6% |
| Jan-Jun 2025 | 18 Jul 2025 | 18 Aug 2025 | 27 | 370 | +1.8% | +3.3% |
| Jul-Dec 2025 | 21 Jan 2026 | 16 Feb 2026 | 22 | 500 | +2.9% | -1.3% |
| Jan-Jun 2026 | 20 Jul 2026 | 10 Aug 2026 | 17 | 511 | +1.1% | -9.7% |

These stamps come from the company. No outside record of the day of posting was checked. No monthly report read prints a profit total for the group.

## Doubts

1. **Only 13 half-years.** One or two results decide between a pass and caution.
2. **We were too high in 12 of 13 halves,** usually by 1% to 3%. Head-office cost tends to grow and the table does not show it. *(Added in review: since July 2018 the missing part equals the head-office cost in the results slides to within NZ$1m, bottled gas aside. It rose from 28 to 52 between July to December 2023 and the same half of 2025.)*
3. **A $9m write-off** was moved out of July to December 2023 a year later. By our fixed rule the older year-ago profit was used for July to December 2024. With the newer one our miss there is +3.6%, not +1.4%; still a win. *(Correction, 26 December 2026: it touches January to June 2024 too. That 338 is a year without write-offs less a half with them. On one basis it is 329 and our miss is +3.2%, not +0.4%; still a win. The June 2024 report already told of $8m of write-offs. With both put right our average miss is 1.85%, wins unchanged.)*
4. **One-off costs.** July to December 2025 carried $22m of Manawa costs. They sit in the gap we carry forward.
5. **No analyst forecasts were compared,** and none of our rivals adjusts the outlook for rainfall.

## Next

**Set up on 27 December 2026.** `forecast_live.py` works it out with the tested formula, and the [scoreboard](../scoreboard/SCOREBOARD.md) will show it against the result. The battery line was read in the November report: battery output is already part of the total output the formula uses, so nothing needs adding.

**July to December 2026.** The report is due about 20 January 2027; results are expected on 15 February 2027 ([Quartr's calendar](https://web.quartr.com/m/events/729085)).

- **To beat:** NZ$500m (year ago); NZ$517m (outlook of NZ$1,045m for the year, split as last year); NZ$522m (half of it).
- **So far:** over the five months to November the table adds up to NZ$58m more than a year earlier. If December matches last December, that points to about NZ$558m. This is a part-period look, not a saved forecast.
- **Take care:** last year's $22m of Manawa costs should mostly not recur, which would add to it. *(Added in review: head-office cost was 52 in that half. The company's outlook for the year to June 2027 points to about 36 a half, so the fixed formula may come out about NZ$15m too low.)* The table has had a battery line since 2026; read it before the forecast. Show the ratio form beside the main one.

## Sources and terms

- **Contact Energy,** contact.co.nz: monthly operating reports, annual and half-year reports, results presentations. Pages are in `ebitdaf.csv` and `guidance.csv`. The site's legal pages carry only customer terms and "All rights reserved"; we found no rule on scripts or copying. The table stays on our computer; `lines_sha256.txt` fixes it.
- **Power price:** Electricity Authority Te Mana Hiko, www.emi.ea.govt.nz, monthly average for New Zealand, CC BY 4.0.
- **[Quartr](https://web.quartr.com/m/companies/17918):** the list of company events, and one search of 17 investor presentations for changes to the outlook. None was found between results.
- **Outlook wording:** in February 2016 Contact said it did not expect the year's profit "to be materially different to FY15". We counted that as an outlook equal to the year before. We found no profit outlook for the years to June 2017, 2018 and 2019.
- **Seen before the rules were fixed:** yearly profit for 2024, 2025 and 2026, a rough figure for July to December 2023, and rough misses of the outlook in the five halves from 2024. All from the checker's note. Results documents were on the disk and were read with every digit hidden.
- **Rule slips:** for contact.co.nz we relied on the robots file and terms read an hour earlier by the scout. For the Electricity Authority one page was opened before the copyright page was read, and robots requests were chained with the next page. Nothing was refused.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
