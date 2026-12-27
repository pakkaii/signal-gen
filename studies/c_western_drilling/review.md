# Independent review: Western Energy, drilling revenue

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Build with caution. I agree with the tester's word.** Alberta's daily rig list cut the average miss from 9.2% to 6.1%, so it does tell you Western's drilling revenue early. But the best simple forecast that ignores Western's own line was still closer in 6 of 19 quarters, so we won 68%, short of the 70% a pass needs.

| Grade | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| **A, the verdict** | K3: Canadian revenue per rig-day of all contractors, last three quarters | 6.1% | 9.2% | 13 of 19 | 6 | **build with caution** |
| B, our extra steps | S3: last quarter as the base | 6.1% | 9.0% | 11 of 19 | 5 | build with caution |

**What it adds beyond the study on days: almost no new evidence.** It is the same list, company and 19 quarters, with 13 wins in both (13 of the 19 quarters end the same way in both tests), and the misses of the two tests move together (correlation 0.76). New is only that the count carries through to dollars when the price per day is taken from last year and the US part is held still. Count the two as one result.

## One correction to the draft: two wins short, not one

The frozen bar for a pass says "and still so with one win flipped". With 14 of 19 that fails (13 of 19 is 68%). A pass needed 15. The tester's scorer does not apply this to its side lines, so three statements in the draft were too kind:

- "with any one quarter removed it is caution (13 times) or a pass (6 times)": it is caution all 19 times. In six of them we reach 70%, but not with one win flipped.
- "without Q2 2025 it would pass": 13 of 18 is caution.
- "worth building" in `out_first.txt` for the 23 quarters with 2023 added: 17 of 23 is caution too.

## What I checked

1. **Score rebuilt with my own code** from the raw lists and the reports: 13 of 19, 6.12% against 9.20%, last eight 6, the same as the tester. Our forecast differs by at most 0.002% in any quarter. All 34 rivals were rebuilt; the only gap above 0.3% is I6 in Q1 2023, which is not counted.
2. **Revenue.** My own reader took all 222 values (37 quarters: segment revenue, days and price per day in both countries, exchange rate) from the report text. None differs from the tester's table. I read the tables of 15 reports myself, 10 of them for counted quarters, and looked at the printed page for Q2 2019 and Q2 2025. No segment revenue was changed a year later. Results dates are the report's date or the day after.
3. **Rig-days.** For six quarters (Q2 2017, Q2 2018, Q3 2019, Q4 2024, Q2 2025, Q3 2026) my day-by-day count equals the frozen count exactly, for Western and for all contractors. Only one contractor name on the tested lists belongs to Western.
4. **Order.** Rules 16:14:16, table 16:15:47, inputs 16:17:02, score 16:19:26 (UTC). The frozen file never changed. The first score differs from the full output kept on our computer by one line, the US share by quarter; its fingerprint matches.
5. **The amendment** came before the score and is right: from Q3 2019 the company's price per day includes charges passed on for others, so two reports no longer compare. It touches one side version and two rivals, not our formula or K3.
6. **What git cannot prove.** The revenue table was written 44 seconds after the rules were committed. A program can do that, but only the tester's word says that no revenue was read before. The reports had been on disk since 26 December.
7. **Known beforehand, and stated:** the days result (13 of 19), three quarters' change in days, and the direction of revenue in 18 quarters. So the formula was chosen knowing that the list works. Without the three quarters: 11 of 16, caution.

## Is the industry total really free?

The frozen file says so, and so did the frozen file and the review of the days study. The project's own rules do not settle it: they name prices, rates, working days, season and company guidance as free steps, not a count of all rigs. It was fixed beforehand, so it stands. The other reading would give "worth building" (16 of 19 against 14.1%, also with one win flipped). I do not use it to raise the verdict. Taking Western's own rigs out of the total changes nothing: 9.9%, 13 of 19.

## Rivals that were missing

I committed a list of 21 before scoring them (`review_rivals.md`, a955a11), with the rule that they can lower the verdict but not raise it. The tester's own hindsight mixture was added.

| Forecast | Miss | We won |
|---|---|---|
| Tester's mixture, half K3, half rigs running (seen before) | 7.4% | 11 of 19 |
| **Middle one of five simple forecasts** | **9.0%** | **11 of 19** |
| Western's share of all rig-days x a year-ago price moved by its latest change | 9.1% | 16 |
| Half K3, half year ago x growth of all rigs | 9.3% | 12 |
| Share of all rig-days over three quarters x last quarter's price per day | 10.4% | 12 |
| Year ago x growth in all wells started | 13.7% | 14 |
| Last four quarters x this quarter's usual share | 21.9% | 15 |
| Rigs the last report says are running x days x price | 22.0% | 15 |
| Half the change in the Alberta gas price | 26.2% | 16 |

None brings it down to "skip". The middle-of-five is a shade harder than K3 and leaves the word where it is. **Guidance:** I searched all reports; none gives a number for revenue, days or price.

## How firm

| Test (against K3) | Won | Our miss / its miss | Word |
|---|---|---|---|
| Before 2020 | 5 of 8 | 6.7% / 11.0% | too few |
| Since 2024 | 8 of 11 | 5.7% / 7.9% | too few |
| One more win (14) | | | caution |
| One, two or three fewer wins | | | caution |
| Four fewer wins | | | skip |
| Without our two best (Q2 2018, Q4 2019) | 11 of 17 | 6.1% / 7.3% | caution |
| Second quarters | 2 of 5 | 10.8% / 11.1% | too few |
| Other quarters | 11 of 14 | 4.5% / 8.5% | hindsight only |
| Notice counted for 15 to 45 days instead of 30 | 11 to 14 | 6.3% to 7.8% / 9.2% | caution each time |

The mean gain is 3.1 points with a standard error of 2.4, so luck cannot be ruled out.

## Timing: which lists were public

- **Daily lists:** the regulator puts them online each day and keeps about a week there. All 1,089 lists of 2017 to 2019 were saved on their run date or the day after, and 1,620 of 1,749 since 2022. The rest carry a later save date, mostly four whole months (November 2025, July, September and October 2026). So daily access is likely, not proven, and somebody had to collect the files every week.
- **Monthly bundles:** in 13 of 19 quarters the last bundle was saved more than five days before results (7 to 56 days). In six it was saved 3 to 41 days **after** results: Q1 and Q2 2018, Q2 and Q3 2019, Q2 2024 and Q2 2025. A bundle can be saved again, so these are latest possible dates.
- **With only the bundles in hand on the day:** 13 of 19, 6.5%, caution. Built after the score.
- **Q4 2019:** no lists of January 2020 on disk, as the draft says. Without that quarter 12 of 18, caution.

## Private tables

No committed file here holds a series by period and contractor. The revenue table and the forecasts by quarter are kept out of git and were never in it. Nothing had to be moved. The signed misses by quarter in `out_first.txt` are our own scores.

## Corrected in results.md

Status and verdict line; two wins short, not one; the three statements above; the harder rivals; the timing; what the order of work can and cannot prove.

## Not confirmed

That the daily files were on the public page each day; that no revenue was seen before the rules; the owner's ruling on private use, which I take as reported; whether the list changed on 2 November 2026 still counts Western the same way.

## My own limits

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. My first reading let in two garbled lines of one October 2025 list and put K3 at 9.17%; without them it is 9.20%, and no win changed. I had first misread the gas price and one report's days, and fixed my reader, not the tester's numbers.

Forecasts of a reported figure, not investment advice.
