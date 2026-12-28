# CPFL Energia: does Brazil's grid data forecast the wind power it makes?

*Tested and independently reviewed on 28 December 2026. Final word: **build with caution** (`review.md`).*

**Verdict: build with caution.** The method missed the printed figure by 1.7% on average. The hardest forecast that does not know which farms are CPFL's missed by 4.5%. The method won 8 of 13 quarters (62%, the full bar is 70%) and 5 of the last 8.

Four things to know first:

- **The cap.** All 13 printed figures had been seen before the rules were fixed. So no result here could have earned more than "caution".
- **Our formula is not the best use of the count.** A side version, using last year's ratio for the same quarter, missed by only 1.0% and beat the main formula in 11 of 13 quarters. It was named before the score, but it was not the main formula.
- **It may rest on 10 quarters, not 13.** Nothing shows that the grid data was public in time for July to December 2019 and January to March 2024 (see Doubts). Read strictly, 10 quarters are too few to judge. The word is kept, as in the Voltalia and Eneva tests, with this doubt beside it.
- **Little money hangs on it.** The whole generation segment brought about 11% of group net revenue in 2025, and wind is only a part of that. The company does not print wind's own revenue in the pages we read.

## The question

CPFL Energia is a Brazilian power group, listed in Sao Paulo. It mostly distributes electricity. It also owns 49 wind farms. Each quarter it prints how much they made, in gigawatt-hours (GWh; one GWh is a million units on a household bill).

Brazil's grid operator, ONS, publishes the output of large wind farms hour by hour, about a day late. Can adding up CPFL's own farms tell us its figure before the company prints it?

## Words used here

- **Counted output**: the output of 44 of CPFL's 49 farms, added up from ONS's files.
- **Ratio**: printed output divided by counted output. It carries the five small farms that are not in the files, and losses in the cables. Its middle value is 1.01.
- **The method**: counted output times the ratio of the last four printed quarters.
- **Rival**: a simple forecast from other free information. There are 1,609: the company's own past, its printed losses to grid cuts, wind totals of states, regions and Brazil, and mixes of these.
- **Grade A** compares the method with the hardest rival that does not use CPFL's farms by name. It decides the verdict.
- **Grade B** compares it with shorter forms that do use them.
- **Miss**: *measure a* divides the average miss by the average quarter; *measure b* averages the miss of each quarter in percent.
- **Cut-off**: 14 days after the quarter ends. Only company figures already printed by then are used.

## First check: is it the same thing being measured?

- **Same row, same unit.** The table "Generated Energy" printed wind in GWh in all 11 quarters from January 2024 to September 2026. For 2019 the figure stands only in the results slides (the slide for October to December 2019 is labelled "MWh" by mistake; the size shows GWh. *Added by the review.*). The slides changed to average megawatts in 2025; the report did not.
- **All output, not a share.** The releases of 2019 describe the renewable arm at "100% participation", although CPFL then held 51.56% of it.
- **After grid cuts.** The release for July to September 2026 says the operator's cuts lowered the generated volume (47.7% of possible output in that quarter).
- **The farms did not change.** 45 farms with 1,309 megawatts in May 2019; 49 farms with 1,390 megawatts in the accounts for 2023, 2024 and 2025. The four new ones (Gameleira) came in 2021.
- **The farms can be found.** ONS keeps one identifier per group of farms, and it did not change when the names did in 2026. The list is in `farms.csv`.
- **One shared group.** Morro dos Ventos also holds Aventura I, which is not in CPFL's count. From 2023 it is taken out with ONS's farm-by-farm file. For 2018 and 2019 there is no such file, so it is taken out by its share of the megawatts (16%). Leaving it in gives a miss of 1.9%.

## Scores

| Quarters | Our miss (a / b) | Hardest rival's miss (a / b) | Won (a / b) | By the bar |
|---|---|---|---|---|
| **All 13** | **1.7% / 1.7%** | **4.5% / 4.6%** | **8 of 13; last 8: 5** | **build with caution** |
| Last 8 | 2.2% / 2.2% | 4.8% / 4.7% | 3 / 5 of 8 | too few alone |
| Since 2024 (11) | 1.8% / 1.9% | 5.0% / 5.2% | 10 / 7 of 11 | too few alone |
| Without the quarters before 27 May 2024 (10) | 2.0% / 2.0% | 4.7% / 4.6% | 9 / 8 of 10 | too few alone |
| Windy half, July to December (7) | 1.7% / 1.9% | 1.8% / 2.1% | 2 / 2 of 7 | too few alone |
| Calm half, January to June (6) | 1.6% / 1.6% | 2.9% / 2.9% | 2 / 2 of 6 | too few alone |
| 2019 (2) | 1.1% / 1.1% | 0.4% / 0.4% | 1 of 2 | too few alone |

In each row the hardest rival is picked again with hindsight, out of 1,609. In the small rows that makes a lucky rival almost certain, so they are harsh on the method.

**Quarters counted:** July to December 2019 and January 2024 to September 2026. The years 2020 to 2023 do not count, by the project's rule. January to June 2019 could not be forecast, because we found no wind figure in print before then.

## Rivals

*Correction, 28 December 2026 (review):* harder rivals exist than the draft found. The review made 532 more after the score. The hardest miss by 3.7% to 4.0%, and the method won 7 to 9 of 13 against them. Still "caution", but with no win to spare against some.

- **Hardest, on both measures:** wind output per installed megawatt in Rio Grande do Norte, Ceara and Rio Grande do Sul, times CPFL's megawatts in each state, times the average of its last and year-ago share. Miss: 4.5% (a) and 4.6% (b).
- **From the company's own past alone:** 9.9% at best. The method won 11 of 13.
- **Extra rivals added after the score (23):** one was slightly harder, at 4.3%. The method won 10 of 13 against it, last 8: 5. This does not raise the verdict.
- **Without hindsight:** taking at each date the rival with the best record so far gives a miss of about 6%. The method won 10 of 12.
- **Close calls:** the method won fewer than 70% of the quarters against 37 of the 1,609 rivals.

## Grade B: the formula against its own shorter forms

Grade B is **skip**: the main formula loses to a simpler choice of ratio.

| Form | Miss (a / b) |
|---|---|
| Count x ratio of the same quarter a year ago (side version S1) | 1.0% / 1.1% |
| **Count x ratio of the last four quarters (the method)** | **1.7% / 1.7%** |
| Count x last quarter's ratio | 2.0% / 2.1% |
| Plain count, no ratio | 3.0% / 2.9% |
| Only the farms in Rio Grande do Norte | 11.0% / 11.0% |

**Why the year-ago ratio works better:** the ratio is higher in the windy second half of the year, and has risen since 2024 (July to September 2026: 6.5% above its middle value). One possible reason is that the five small farms are not cut by the operator, so they weigh more when the big ones are. That is a guess. *Added by the review, 28 December 2026:* raising the Ceara count by the missing megawatts cuts the main formula's miss to 1.1%, which fits the guess but does not prove it.

## How solid is it?

- **Without any one quarter:** never below "caution".
- **One win turned into a loss:** still "caution". Two would make it "skip" (*added by the review*).
- **Random error in the count:** with 2% error per quarter, 95% of 500 trials keep caution or better. With 5%, about 80% fall to "skip".
- **Last days missing:** without the last 3 days the miss is 1.9% (a) and 2.1% (b); without the last 10 days 2.2% and 2.4%.
- **Direction:** since 2024 the forecast had the right direction against the year before in 11 of 11 quarters.
- **Worst misses:** April to June 2026 (3.9% too high) and July to September 2026 (3.6% too low), the two newest.

## How early is it?

The forecast date is 14 days after the quarter's end. The company's release came 25 to 56 days after that date. Some accounts carry a filing date up to a week before the release; on the strictest reading the shortest lead is 23 days. We found no earlier production notice in Quartr's list of events since 2024. The company's own site was not opened.

## Doubts

- **Was the data public in time?** ONS's pages say its files were created on 27 May 2024. That may only be a site move, but nothing found proves the files were public for the two quarters of 2019 or for January to March 2024. Without them 10 quarters are left. Read strictly, that is too few to judge.
- **Today's files, not those of the day.** Later corrections by ONS are not visible to us.
- **Not independent of the Voltalia test.** Same source, same method, same day.
- **Farm names.** The company's documents we read do not list its farms. The 44 names come from ONS's plant list, where CPFL is the operator's agent. They fit the company's count and megawatts. The five small farms in Ceara are named from memory only: *unverified*.
- **Two ratios for 2019 rest on little.** The forecast for July to September 2019 uses only two printed quarters.
- **Help given to the rivals.** They could use figures of 2018 and early 2019 before we can prove they were in print, and shares lost to grid cuts in 2024 and early 2025 that were found only in later slides.
- **First-printed figures were used.** The figure for July to September 2022 was later raised by 4%. It only enters some rivals.

## What was seen before the rules

- **Printed figures:** all 13. The scouts had listed 12; the tester saw October to December 2019 while checking the slides.
- **Rivals:** the scouts had measured six simple ones since 2024.
- **Counted output:** none.

## Does it matter for the company?

Not much on its own. In 2025 the generation segment had net revenue of R$ 5.1 billion against R$ 44.4 billion for the group (before removing sales inside the group), and 28% of its operating profit before depreciation (EBITDA). Wind was 26% of the electricity generated. Wind's own revenue: not found. The project's rule asks for a segment of at least 15% of revenue, but a printed operating figure counts whatever its share of revenue (*corrected 28 December 2026: the draft still asked the owner to rule on this*). Nothing was tested against revenue, profit or the share price.

## Next live forecast: October to December 2026

No number is given here. It would need:

1. ONS's hourly plant files for October, November and December 2026, complete from about 2 January 2027.
2. ONS's farm-by-farm wind file for the same months, to take out Aventura I.
3. The last four printed quarters. All are out.
4. A check of the farm list and of ONS's identifiers.
5. A saved, dated forecast by 14 January 2027, with a dated copy of the files. Save the method, the year-ago ratio (S1) and the plain count side by side. S1 was best here, but that was seen only after the score. *Review:* put S1 first, as the simplest version that works, with the other two beside it.

Quartr lists the results call for **18 March 2027**. The release can come a day earlier. Last year's came on 5 March.

## Sources and terms

- **Output:** Operador Nacional do Sistema Eletrico (ONS), open data, dados.ons.org.br, licence CC BY. Hourly plant files, farm-by-farm wind files, plants per group, installed capacity. Added up by farm and quarter, not otherwise changed. Nothing was downloaded for this test: files already on disk from the Eneva and Voltalia tests were used.
- **Printed figures:** CPFL's releases and slides read through Quartr, under the owner's standing permission. Examples: [July to September 2026](https://web.quartr.com/m/documents/4020521), [October to December 2025](https://web.quartr.com/m/documents/3001659), [January to March 2024](https://web.quartr.com/m/documents/3343215), [October to December 2019](https://web.quartr.com/m/documents/329324), [accounts for 2023](https://web.quartr.com/m/documents/3827786).
- Sixteen printed figures were read a second time in a later document; all were equal. The table is kept on this computer only. Its fingerprint is in `inputs_sha256.txt`.

## Order of work (UTC, 28 December 2026)

| Time | Step | Commit |
|---|---|---|
| 14:10 | Start | |
| 14:16 | Rules, farm list, rivals and scorer | a81ab4e |
| 14:27 | Inputs, fingerprints, script of later checks | bcac6a6 |
| 14:37 | First score, unchanged (`out_first.txt`) | 81c87e8 |
| 14:37 | Later checks (`checks.txt`) | fae804f |

The inputs were worked out at 14:18 and left unread until the score.

## Slips

- Two Quartr searches were sent in one message, against the rule of one at a time. There was no refusal.
- Quartr calls were logged by hand afterwards, without exact times.
- The scorer was tried once on random numbers before the rules were committed, only to see that it runs. No result was printed.

Forecasts of a reported figure, not investment advice.

## Live forecast: October to December 2026

*Set up on 28 December 2026. Nothing is saved yet: the quarter is not over.*

- **Forecast:** wind output in GWh, by the exact formula that was tested. `forecast_live.py` rebuilds the test first (`--check`: 24 values, 0 differ) and runs the seven quarters since 2025 from the raw files. The choices are in `frozen_live_rule.json`.
- **Beside it:** the count with the ratio of the same quarter a year ago, which the review likes best (1.0% in the test), and the plain count.
- **To beat:** the hardest forecast without farm names. It missed by 3.7% and lost 9 of 13 to our formula. The hardest of the first score (4.5%) is saved beside it.
- **Not new proof:** this repeats the Voltalia forecast. Same method, same source, same quarter, partly the same weather. A win in both is not two independent wins.
- **Files checked today:** October and November are whole for all 44 farms and for Aventura I, which is taken out. No missing half-hour and no farm at zero for a whole day. The two ONS files agree to 0.02% for every group. December is whole to the 27th.
- **What that check cannot see:** both files come from ONS. The five small farms are in neither file; the ratio carries them.
- **Last year's quarter was not normal.** The four Gameleira farms (82 megawatts) stood still from 2 to 22 October 2025; ONS shows them as not available. Our count has the same gap, so our ratio is hardly touched. The benchmark does not know it, so its share from a year ago is probably a little low.
- **When:** saved between 7 and 14 January 2027, because ONS corrects its newest days. **Results:** 18 March 2027, a date Quartr marks as estimated.
- **The figure:** the row Wind of the table 'Generated Energy'. If only the year is printed, the quarter is the year less 1,947 GWh.
- **Farms bought or sold:** none found in CPFL's release and accounts of 16 November 2026. Nobody has searched for later news yet; that is done before saving.

Source: Operador Nacional do Sistema Elétrico (ONS), dados.ons.org.br, CC BY; added up by us.
