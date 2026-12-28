# Voltalia: does Brazil's grid data forecast the electricity it makes in Brazil?

*Tested and independently reviewed on 28 December 2026.*

**Verdict: build with caution.** The numbers meet the full bar ("worth building"), but all of the last 8 quarters had been seen before the rules were fixed, so the verdict is capped at caution. The win count is also exactly at the bar: one more loss would have meant caution anyway.

The method fixed in advance missed Voltalia's printed figure by 2.3% on average. The hardest forecast that does not know which farms are Voltalia's missed by 8.8%. The method won 11 of 15 quarters and 6 of the last 8.

**Main doubt (added by the review, 28 December 2026).** ONS's pages say its files were created on 27 May 2024. That may only be the date the site was moved, but nothing found shows the data was public in time for the four quarters of 2019 or for January to March 2024. Without those five, 10 quarters are left: the method missed by 2.6% and won 7 of 10 against the same rival. Read strictly, that is too few quarters to judge.

**Corrections of 28 December 2026 (review):**

- A harder rival was found afterwards. It misses by 7.7%, and the method wins 12 of 15 (last 8: 6). The verdict does not change.
- The figure for October to December 2025 came out on 28 January 2026, not 29 January. The lead was 14 days.
- The farm list needed less later knowledge than the draft said (see Doubts).

## The question

Voltalia is a French company, listed in Paris, that builds wind and solar farms and sells their electricity. Brazil makes about 60% of its electricity. Each quarter it prints how much its Brazilian farms made, in gigawatt-hours (GWh; one GWh is one million units on a household bill).

Brazil's grid operator, ONS, publishes the output of every large wind and solar farm, half-hour by half-hour, about one day late (seen on one day only). Can adding up Voltalia's own farms tell us its figure before the company prints it?

## Words used here

- **Counted output**: the output of Voltalia's 24 wind farms and one group of six solar farms, added up from ONS's files.
- **Ratio**: printed output divided by counted output. It carries what the count misses: losses in the cables, and small plants that are not in the files.
- **The method**: counted output of the quarter times the ratio of the last four printed quarters.
- **Rival**: a simple forecast from other free information. There are 895: the company's own past, its announced megawatts, its yearly plan, and total wind and solar output of the state, the region or Brazil.
- **Grade A** compares the method with the hardest rival that does not use Voltalia's farms by name. This decides the verdict.
- **Grade B** compares it with shorter forms that do use the farms by name.
- **Miss**: how far a forecast was from the printed figure. *Measure a* divides the average miss by the average quarter. *Measure b* averages the miss of each quarter in percent.
- **Cut-off**: 14 days after the quarter ends. Each forecast uses only company figures already printed by then.

## Scores

Counted quarters: January 2019 to December 2019 and January 2024 to September 2026, 15 in all. The years 2020 to 2023 are not counted, by the project's rule. From March 2020 to September 2021 the farms could not be counted anyway: they shared a line in the file with other owners' farms.

| Quarters | Our miss (a / b) | Hardest rival's miss (a / b) | Won | By the bar |
|---|---|---|---|---|
| **All 15** | **2.3% / 2.3%** | **8.8% / 8.7%** | **11 of 15; last 8: 6** | **worth building, capped at caution** |
| Last 8 | 1.9% / 1.9% | 5.7% / 5.7% | 7 of 8 | too few alone |
| Since 2024 (11) | 2.5% / 2.6% | 9.1% / 9.0% | 7 of 11 | too few alone |
| 2019 (4) | 1.4% / 1.4% | 5.3% / 5.6% | 3 of 4 | too few alone |
| Windy half, July to December (7) | 2.3% / 2.2% | 8.0% / 7.7% | 5 of 7 | too few alone |
| Calm half, January to June (8) | 2.3% / 2.3% | 5.7% / 6.6% | 6 of 8 / 8 of 8 | too few alone |
| Without 2024, when farms were new or just sold (11) | 1.6% / 1.6% | 5.9% / 6.0% | 10 of 11 | too few alone |
| The 2 quarters not seen before | 1.5% / 1.4% | 2.3% / 2.7% | 1 of 2 | too few alone |

In each row the hardest rival is picked again with hindsight, for those quarters only. That makes the small rows harsh on the method.

## Rivals

- **Hardest on all 15 quarters**, on both measures: half the output a year ago, half the state's total wind output times Voltalia's usual share of it. The state is Rio Grande do Norte, where most of the farms stand.
- **From the company's own past alone**, the best rival missed by about 11% (the average of the same quarter in the two years before).
- **Extra rivals added after the score** (21): the best missed by 9.8% on measure a and 9.7% on measure b. None was harder than the frozen ones.
- **Correction (review, 28 December 2026):** a harder one exists. It is three quarters the state's wind total times the average of three past shares (four quarters, last quarter, a year ago), and one quarter the output a year ago. It missed by 7.7% on both measures. The method won 12 of 15.
- **Without hindsight**: at each date, take the rival with the best record so far. It missed by about 12%, and the method won 13 of 14.
- The company's yearly plan in GWh was found for one quarter only (October to December 2025). It was not a hard rival.

## Grade B: the formula itself adds nothing

The plain count, with no ratio at all, missed by 2.2% on both measures. Wind and solar with separate ratios missed by 2.2% and 2.1%. The method's 2.3% is no better, so grade B is "skip". What works is knowing the farms, not the arithmetic. The usual ratio is 0.99.

## How solid is it?

- **Leaving out any one quarter**: still "worth building" on both measures.
- **One win turned into a loss**: "build with caution".
- **Random error in the count**: with 2% error per quarter, 90% of 500 trials still met the full bar. With 5%, only 30% did, and 65% gave caution.
- **Last days missing**: without the last 3 days the miss stays at 2.3% (a) and 2.2% (b); without the last 10 days it is 3.1% and 3.4%.
- **Direction**: since 2024 the forecast had the right direction against the year before in 11 of 11 quarters.
- **Two ONS files agree**: farm by farm against the hourly plant file, the typical monthly difference is under 0.02%. The largest is 8%, in May 2023, when two days are missing from the farm file. May 2023 enters only through the ratio.
- **Worst misses**: April to June 2024 (5.2% too low) and July to September 2024 (6.3% too high). They are neighbours with opposite signs, which would fit output booked in the wrong quarter. That is a guess, not confirmed.

## How early is it?

| Quarter | Forecast date (cut-off) | Company's figure | Lead |
|---|---|---|---|
| Most quarters | 14 days after the quarter | 22 to 29 days after | 8 to 15 days |
| April to June 2019 | 14 July 2019 | 25 September 2019 | 73 days |
| April to June 2024 | 14 July 2024 | 5 September 2024 | 53 days |

The two long leads are probably not real. The company normally publishes in July too, but those two July releases were not found. The safe reading is 8 to 15 days.

On 28 December the farm file ran to the end of 26 December. A forecast could therefore be made about 2 days after a quarter ends, for a lead of about three weeks. That was seen on one day only.

## Does it matter for the company?

Partly. Electricity sold in Latin America, nearly all of it Brazil, was 27% of turnover in July to September 2026. The output figure is not turnover: prices, the currency and payments for lost output also move it. In April to June 2026 a one-off compensation of 17 million euros was booked. Nothing here was tested against turnover, profit or the share price.

Cuts ordered by the grid operator are the main surprise in the figure. The count sees them, because it measures what was really produced.

## What was seen before the rules

- **Printed figures, by the scout who proposed the idea**: every quarter from January 2024 to September 2026, January to March 2019, nine months of 2019, and the years 2018 and 2019. The tester read these before fixing the rules.
- **Not seen**: how April to September 2019 splits into two quarters. The method won 1 of those 2.
- **Counted output**: none was seen before the rules. The scout had noted only how differently the farms moved from the rest of the state.

## Doubts

- **Today's files, not the files of the day.** All past output is read in the version ONS shows now. The hourly files for October and November 2026 had not changed between 18 and 27 December for the plants checked. Changes in earlier years, and in the farm file, are not measured.
- **The farm list was drawn up with later knowledge.** It comes from yearly reports for 2022, 2023 and 2025. A live forecast must find a sale or a new farm in time. **Correction (review, 28 December 2026):** the yearly reports for 2018 (filed 29 March 2019) and 2023 (filed 12 April 2024) were out before the forecast dates that need them, the second by two days only. Other lists a reader could have made then still give at least "build with caution"; the worst, whole clusters shared with other owners, missed by 3.9% and won 9 of 15.
- **The figure changed its meaning once.** Until 2023 the row included the rooftop business in Brazil, which was then very small. It was used as printed.
- **Printed figures do not always add up.** April to June 2025 is printed 4 GWh above the difference of the sums. The nine months of 2025 were later printed 12 GWh below the three quarters. The quarter as first printed was used.
- **Grid cuts in 2024.** How the year's lost output splits by quarter was fully known only in January 2026 (April to June is worked out from the rest). The rivals were given it a year early, which helps them.
- **2019 used one yearly figure for 2018**, because no quarterly releases for 2018 were found.
- The result covers one company, and only 15 quarters.

**Not verified:** whether the July 2019, July 2024 and October 2024 releases printed the same figures; whether part-owned farms are printed whole (the printed megawatts match whole farms, so it seems so); whether a January 2027 release will come.

## Next live forecast: October to December 2026

No number is given here. It would need:

1. ONS's farm-by-farm wind files for October, November and December 2026, complete from about 2 January 2027.
2. ONS's hourly plant files for the same months, for the solar farms.
3. The printed output of the last four quarters. All four are out.
4. A fresh check of the farm list. Voltalia plans to sell assets for 300 to 350 million euros, so a Brazilian farm may leave.
5. A saved, dated forecast by 14 January 2027, with a dated copy of the files.
6. The plain count as the forecast, with the method beside it: the review found the plain count as good (2.2%) and simpler.

The company's last release names only its yearly results, on **4 March 2027**. It published October to December output in late January in 2020 and in each year from 2023 to 2026, so late January 2027 is likely but not confirmed.

## Sources and terms

- **Output**: Operador Nacional do Sistema Eletrico (ONS), open data, dados.ons.org.br, licence CC BY. Farm-by-farm wind files for January 2023 to September 2026 (and December 2026, only to see how late it runs), hourly plant files, and the table of plants per group. Added up by farm and quarter, not otherwise changed.
- **Printed figures, 2022 to 2026 and the year 2018**: Voltalia's releases read through Quartr, under the owner's standing permission. Examples: [July to September 2026](https://web.quartr.com/m/documents/3677634), [October to December 2025](https://web.quartr.com/m/documents/2685842), [October to December 2024](https://web.quartr.com/m/documents/1828856), [year 2018](https://web.quartr.com/m/documents/4169634).
- **Printed figures, 2019**: the company's notices in the French open archive (echanges.dila.gouv.fr, Licence Ouverte 2.0).
- The table of printed figures is kept on this computer only. Its fingerprint is in `inputs_sha256.txt`.

## Order of work (UTC, 28 December 2026)

| Time | Step | Commit |
|---|---|---|
| 12:43 | Start | |
| 12:56 | Rules, farm list, rivals and scorer | 7fa858f |
| 13:07 | Inputs and fingerprints | 8eecaf5 |
| 13:17 | First score, unchanged (`out_first.txt`) | 582f60d |
| 13:19 | Later checks (`checks.txt`), script written before the score | 9f2e5ff |

Fifteen of 16 second readings of the printed figures agreed. The one that did not is the nine months of 2025 described above.

## Independent review

The count, the forecasts and the hardest rival were rebuilt with separate code (`review.py`, `out_review.txt`) and agreed. Eleven printed figures were read again and agreed. Findings are in `review.md`.

## Slips

- Quartr was called beside another call three times (twice next to a shell command, once two reads together), against the rule of one call at a time. It never refused.
- One archive folder that does not exist (July 2018) was asked for. Some notices of other companies were opened there and deleted.
- Quartr calls were logged by hand afterwards, without exact times.
- A lock file left by the tester's own stopped download was removed.
- The scout counted 25 farms. One, called Areia Branca, is not Voltalia's and was left out before the rules.

Forecasts of a reported figure, not investment advice.

## Live forecast: October to December 2026

*Set up on 28 December 2026. Nothing is saved yet: the quarter is not over.*

- **Forecast:** electricity made in Brazil in GWh, by the exact formula that was tested. `forecast_live.py` rebuilds the test first (`--check`: 24 values, 0 differ) and runs the seven quarters since 2025 from the raw files.
- **Beside it:** the plain count, which the review prefers.
- **To beat:** the review's hardest simple forecast: three quarters the state's wind output x the mean of three past shares, one quarter the output a year ago (missed by 7.7%).
- **Files checked today:** October and November are whole for all 24 wind farms and six solar farms. No missing half-hour, no farm at zero for even half a day, no farm that changed its group. The wind file and the hourly file agree to 0.02%. December is whole to the 26th.
- **What that check cannot see:** both files come from ONS. A farm lost from both would show only as missing rows or zeros.
- **Newest days are not final.** On 18 December ONS's hourly file showed one group of farms 68% too high on two days, and the sun 4% to 7% too low on four. By 28 December this was corrected. So nothing is saved before 7 January 2027. Last day: 14 January.
- **Results:** 4 March 2027. **Correction:** a release in late January is less likely than written above. In October 2025 Voltalia named its January date (28 January 2026); in October 2026 it named only 4 March.
- **The figure:** the row Brazil without Helexia Brazil. If only the year is printed, the quarter is the year less 2,446 GWh.
- **Farm sales:** Voltalia plans to sell assets for 300 to 350 million euros between 2026 and 2028. ONS's table of plants does not show a sale: Vila Acre, sold in 2023, still stands there under Voltalia as operator. So someone has to search before saving. New farms are unlikely: in October Voltalia listed nothing of its own under construction in Brazil, only 37 MW of Helexia's.

Source: Operador Nacional do Sistema Elétrico (ONS), dados.ons.org.br, CC BY; added up by us.
