# Arendals Fossekompani: hydropower revenue from the river and the power price

*Tested and independently reviewed on 2 January 2027 (`review.md`). The verdict stands. Corrections are listed at the end.*

## Verdict

**Caution.** River flow times the power price forecast this line about twice as well as the best simple forecast. Our average miss was 8%. The hardest simple forecast missed by 16 to 17%. Ours was closer in 13 of 17 quarters by one measure and in 11 of 17 by the other. "Worth building" needs 12 of 17 and must survive losing one win, so in practice 13 of 17, with 6 of the last 8. The second measure falls two wins short, and the lower word counts.

Caution was also the most this test could give, as the tester read the rule. Without that limit the word would still be caution. The scouts had already seen the company's revenue, output and average price for all 11 recent quarters, though never the river flow.

Much of this is arithmetic. The company sells what its two plants make at the day's market price. The price is public. What is new is that a public river gauge shows what the plants made, five to eight weeks before the company says so.

## What was tested

Arendals Fossekompani is a Norwegian investment company listed in Oslo. It owns two river power stations on the Nidelva, Bøylefoss and Flatenfoss, and sells their power on the day-ahead market, where tomorrow's price is set hour by hour. The figure is the quarterly "revenue and other income" of this business, AFK Vannkraft. In the first nine months of 2026 it was 10 to 17% of group revenue, and in the first half most of group operating profit.

**The formula, fixed beforehand:** revenue a year ago, times the value of the river this quarter, divided by its value in the same quarter a year ago. The value of the river is added up hour by hour:

- **Water:** flow at the gauge Rygene, times 0.868, because the gauge lies below the plants and gets extra water from side streams. The share comes from catchment areas.
- **Turbine limit:** Bøylefoss can take 124 m³ a second and Flatenfoss 140. More water than that runs past and earns nothing. Both numbers, and the energy per m³, come from the water directorate's public list of plants.
- **Price:** the hourly price of zone Norway 2, in euro, turned into kroner at the day's rate.
- **Announced work at Flatenfoss:** the plant counts half in late 2025 and not at all from mid-May to mid-November 2026. The reports speak of one turbine under repair and of dam work, with output "somewhat" and "slightly" lower. They do not say the plant stands still; that is the tester's reading.

Nothing was fitted to the company's figures.

**Forecast day:** the 5th day after the quarter. The company reported 33 to 55 days later. For January to March 2018 the report date was not found.

**Counted:** 17 quarters: January to September of 2018 and 2019, and January 2024 to September 2026.

## Result

| | Ours | Hardest simple forecast | Won | Last 8 | Word |
|---|---|---|---|---|---|
| Miss as a share of the quarter itself | **8.1%** | 17.4% | 13 of 17 | 6 of 8 | bar for worth building met, capped at caution |
| Miss as a share of the average quarter | **8.1%** | 15.7% | 11 of 17 | 5 of 8 | caution |

**The hardest simple forecast** uses "normal water": what the river usually brings in that season, against what it brought in the past quarters, times the price. It was picked afterwards as the best of about 620 named beforehand, which favours the rivals.

**Other simple forecasts** (share of the quarter itself, then share of the average quarter; best of each kind):

| Kind | Miss |
|---|---|
| With normal water | 18.6%, 15.8% |
| With reservoir levels of the whole zone | 21.4%, 18.3% |
| With the output of the whole zone | 22.1%, 17.9% |
| With the power price only | 22.9%, 18.3% |
| With the company's own words on the year | 24.7%, 18.7% |
| Past figures only | 28.7%, 22.6% |
| Year ago | 32.2%, 32.8% |
| Last quarter | 42.4%, 34.4% |

**By period:**

| | Ours | Hardest | Won |
|---|---|---|---|
| 2018 and 2019, 6 quarters, revenue not seen before the rules | 5.4%, 5.3% | 10.4%, 9.7% | 5, 4 |
| From 2024, 11 quarters, revenue seen before | 9.6%, 8.8% | 21.1%, 17.2% | 8, 7 |
| 2023, 4 quarters, not counted, daily prices | 9.9%, 8.8% | 23.2%, 18.3% | 3, 3 |

The six unseen quarters point the same way, but six are too few for a verdict of their own. 2022 could not be scored because the quarters of 2021 were not at hand.

**Leaving out any one quarter** changes little: our miss stays at 0.39 to 0.61 of the rival's.

## Second grade: shorter forms with the river

These do not change the verdict. The extra steps of the formula do not all earn their place.

| Form | Miss | Won against the hardest simple forecast |
|---|---|---|
| Last four quarters pooled, daily prices | 6.9%, 7.2% | 14, 13 |
| No base at all: the value of the river itself | 7.5%, 7.2% | 12, 12 |
| Bøylefoss only | 7.2%, 7.0% | 13, 11 |
| Without the rule on stops | 7.3%, 7.1% | 13, 11 |
| Daily instead of hourly | 7.6%, 7.7% | 14, 13 |
| Quarter averages | 8.2%, 8.3% | 12, 12 |
| **Main form** | **8.1%, 8.1%** | **13, 11** |
| Last quarter as the base | 9.1%, 9.7% | 11, 11 |
| No turbine limit | 14.0%, 12.7% | 9, 7 |
| Price alone | 30.4%, 24.2% | 6, 5 |
| Flow alone | 37.5%, 36.5% | 4, 4 |

Three steps matter: water, price and the turbine limit. Hourly data adds nothing, so a live version can use daily files. The rule on stops made the forecasts slightly worse. Some of these forms would have met the full bar on both measures. They were not the main form, so that does not count.

## Checks after the score

They were written down before the score and run after it.

- **The river does show the output.** Our energy lies 3.7% on average from what the company printed (14 quarters, correlation 0.97).
- **Little is left to gain on water.** If the company's own output had been known in advance, the same formula with the average price would have missed by 7.9% (10 quarters, ours 8.1% on the same ones). The rest is the price at the hours of sale, other income and rounding.
- **The gain comes when the water changes.** In the half of the quarters with the larger change in water on a year ago, ours missed by 10.6% and year ago times price by 50.8%. In the other half, 5.4% and 7.5%.
- **The area share hardly matters:** between 0.80 and 0.95 the miss stays at 7.7 to 9.0%.
- **Up or down on a year ago:** ours was right in 16 of 17, price alone in 14.

## Doubts

1. **The company side of the 11 recent quarters was known** when the idea was chosen, the good fit of output times price included. Only 2018 and 2019 are clean.
2. **The river values are today's.** Those of 2018 and 2019 have been corrected since; nearly all from 2024 on are still marked raw or only checked. What the gauge showed five days after each quarter is not kept. Another power company runs the gauge and could deliver late.
3. **Work at Flatenfoss in 2025.** Reports of May and August 2025 speak of lower output through dam work, without a size. This was found after the rules were fixed and is not in the formula. Taking Flatenfoss out for those months gives 8.2%.
4. **January to March 2018** was worked out as half-year less second quarter. Its report and report date were not found, so its lead is not proven.
5. **The fourth quarters of 2017 and 2019** were not found. Simple forecasts that need them use the newest quarter in print.
6. **The figure for July to September 2026** came from the scout's note. The reviewer confirmed it in the company's [report of 10 November 2026](https://web.quartr.com/m/sources/s44118981934).
7. **From 2026 on** there is a third plant on the river, Kilandsfoss, owned one third by the company. No report read says it is in this line. All of its output would be about 8% of the other two plants', a third of it under 3%.

## What was seen before the rules were fixed

- Revenue of all 11 quarters from January 2024 to September 2026, in the scouts' notes and by me. No river flow, by anyone.
- One report page, opened for its wording (July to September 2025).
- Of 2017 to 2019 no hydropower revenue. Seen by accident: the output of one quarter. In words: in which quarters revenue rose with the price.

## Slips

- **Two numbers from the private-use papers got into committed files:** the output of one quarter of 2019 in `frozen_choices.json` (commit f25fca6) and the yearly revenue of 2018 in `check_inputs.py` (commit 4723674). They were taken out the same evening, from the unpushed older commits too. The same script also held some yearly figures and average prices read on Quartr; these are moved out too.
- Two Quartr calls were once sent in one message, and three times a Quartr call shared a message with a shell command.
- The five reports of 2018 and 2019 are not on the company's reports page, which starts in 2022. Their addresses came from a web search. They stand on the company's own file store, none was guessed, and none was refused. Whether the owner's ruling also covers files the page no longer links to is for the owner to confirm.
- The line "2022 and 2023" in `out_first.txt` holds 2023 only.
- Two small amendments were made after the rules and before the score (`frozen_amendment.json`): 2022 skipped, and 18 hours marked -9999 treated as missing.

## Next

October to December 2026 is not reported yet; by the last two years the report comes in mid-February 2027. As instructed, no forecast was worked out.

## Data and terms

- **River flow and list of plants:** NVE, Norway's water and energy directorate, hydapi.nve.no and api.nve.no, open licence NLOD. Reservoir levels: NVE, same licence. Credit: NVE.
- **Power price:** Bundesnetzagentur, SMARD.de, series 4997. The terms were read in earlier tests, not again. The table stays local. The quarterly averages agree with the company's printed ones within 0.04 euro (13 quarters).
- **Zone output:** Statistics Norway, table 14093, from the scouts' file; one withheld month filled with the middle of its neighbours.
- **Euro rate:** European Central Bank.
- **Company figures 2018 and 2019:** its own reports, private use by the owner's ruling of 2 January 2027; kept local. No terms of use were found on the site.
- **Company figures from 2022:** read through Quartr (18 calls), for example the reports for [January to March 2024](https://web.quartr.com/m/sources/s68353167254), [October to December 2025](https://web.quartr.com/m/sources/s46886386331) and [April to June 2026](https://web.quartr.com/m/sources/s74701882604). No single item of 5% or more is named on the hydropower pages read, so no quarter was left out.

## Times (computer's clock, 2 January 2027, UTC)

Count 11:35 (b06f840), rules and scorer 11:42 (f25fca6), downloads from 11:43, inputs 12:43 (4723674), first score 12:45 (183fbe0), checks 12:45.

*Forecasts of a reported figure, not investment advice.*

## Corrections by the reviewer (2 January 2027)

- **Distance to the bar:** the second measure is two wins short of "worth building", not one.
- **Flatenfoss:** "announced stops" said more than the company's reports do. Without this step the miss is 7.3% and 7.1%, with the same number of wins.
- **Harder simple forecasts:** the reviewer found mixes that miss by 14.6% and 12.6% instead of 17.4% and 15.7%. They use the river of the month before the quarter and the output and reservoirs of the zone. Ours still wins 12 of 17 by both measures: caution.
- **River values from 2024 on** carry almost no later correction yet. The doubt about changed values is therefore mainly about 2018 and 2019.
- **July to September 2026** is confirmed.
- **Commit numbers** now point to the rewritten history.
- **Left out before publishing** (main session, 2 January 2027): what one private paper of 2019 expected for that year, in `frozen_choices.json` and in a list in `score.py`, now read from a local file. The scorer gives the same output, line for line.
