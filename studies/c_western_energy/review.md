# Independent review: Western Energy, Ensign, Total (26 December 2026)

**I disagree on Western: build with caution, not worth building.** Ensign stays skip. Total stays information only.

The tester's sums reproduce from the raw lists with my own code (`review.py`, `out_review.txt`). Every contractor forecast matches exactly; the industry forecasts match within 0.2%.

## 1. Why the word changes

**One named forecast was not scored properly.** I8 is last quarter's days x the change in Alberta's rig-days since last quarter. The frozen file names it. For Q1 2018 the scorer replaced it with another forecast, "year ago x latest growth", which missed by 42%. The frozen file allows that only when an input is missing. Nothing was missing: the lists for October 2017 to March 2018 are all there. The scorer lost them because its special start-of-file rule for 2018 was also applied to I8. That gap was printed in `out_first.txt` but not in `results.md`.

| Forecast without the contractor's own line | Miss | We won | Last 8 | Word |
|---|---|---|---|---|
| I1, taken as hardest by the tester | 11.5% | 15 of 19 | 7 | worth building |
| **I8, named beforehand, Q1 2018 worked out (-7%)** | **10.5%** | **13 of 19** | **6** | **caution** |
| I8 as the tester scored it | 12.3% | 14 | 6 | not the hardest |
| Half I1, half I8 | 9.8% | 14 | 6 | passes, but not with one win flipped |
| Share of Alberta over the last 2 quarters | 8.6% | 12 | 5 | caution |
| The same over 3 quarters | 9.1% | 13 | 6 | caution |
| The same over 4 quarters | 9.8% | 15 | 7 | worth building |

The last four rows were made after the score. The change of word does not need them: I8 alone does it. Our miss is 6.2% in every row, at least 28% smaller, so it is not a skip.

**Is Alberta's total "our signal"?** Point 19 judges us against the hardest forecast that does not use the signal. The signal is the contractor's own line, so I count the total as a free market figure. The frozen file says the same, in advance: the verdict uses the hardest of all grade A forecasts, "industry included". I found no earlier study that settles it. **The other reading does not rescue the word.** With no industry figure at all, the hardest I could build is the average of the last four quarters x (rigs running now / the average of the last four such lines). It misses by 15.4%, we win 14 of 19, and one flipped win gives caution.

**Averages of the last three, four and six quarters** were not named, against point 12. Alone they miss by 35%, 29% and 34%; with the season by 20% to 28%; times Alberta's growth by 26% to 35%. All harmless.

**Company remarks.** The rigs-running line is weak alone (24%). The contract remarks cover few rigs (four of 56 in early 2017, six of 56 in mid 2018) and cannot pin a quarter.

**True industry change:** 13 of 19, as the tester says, 11.2%. "Not known in time" is right for the exact figure, which Western prints on results day. It is too kind as a defence. The association publishes free weekly and monthly counts and Baker Hughes a weekly one, so something close was public. We could not read either. This points the same way as I8.

## 2. The signal

- **Cap.** The 30 days were written in the checker's note before that person set anything beside a figure, and frozen before the reports. Nothing suggests it was picked to fit. Our miss is 6.0% at 20 days, 6.1% at 25, 6.2% at 30, 7.0% at 40.
- **Win counts move with it.** Against I8 we win 15, 14, 14, 13, 12 and 12 at 15, 20, 25, 30, 40 and 45 days. Shorter caps would pass, but they were not the frozen rule and cannot raise the verdict.
- **The scorer fix is right.** The frozen text says both first quarters are counted from notices of 1 January or later of their own year. The first code let December 2017 in. Without the fix our Q1 2018 miss would be 16% and not 9%. I1's count stays 15.
- **Q2 2025 (+30%).** The same 14 rigs were listed as a year before, but notices rose from 48 to 80, mostly "Resumption". Listed days rose 52%, reported days 16%. Many short notices from one rig can overstate its days.
- **This matters now.** From 2 November 2026 the regulator uses new, finer activity types. The next live forecast compares across that change. The draft did not mention it.
- **Rigs leaving Alberta** cannot be seen in this file. Reported days per listed day fell from about 1.3 to 0.9 between 2018-19 and 2024-26. It remains an open weakness.

## 3. Timing

The draft said only the printed run dates speak for 2018 and 2019. That is wrong: the monthly files inside the yearly ones keep their save dates.

- **13 of 19 quarters:** the last bundle was saved 7 to 56 days before results.
- **6 of 19:** it was saved after results (Q1 and Q2 2018, Q2 and Q3 2019, Q2 2024, Q2 2025). A bundle may have been saved more than once, so these are latest possible dates.
- **Daily lists:** all 1,095 files of 2017 to 2019 were saved on their run date or the day after. Today's page offers a week of daily files, "updated nightly". Together this makes daily access likely, not proven.
- **Using only bundles in hand:** the miss is 6.6%, and we win 14 of 19 against either I1 or I8. This was built later and does not change the word.

## 4. Reported days

I compared all 28 Western figures (2016 to 2026) with the saved reports: all correct. Yearly reports from 2016 to 2025 use the same words, "calculated on a spud to rig release basis". Year-ago figures were not restated. I found no bought fleet. Release dates match the company's own news list. I did not need Quartr.

## 5. How firm

| Check | Against I1 | Against I8 |
|---|---|---|
| As scored | 15 of 19, passes | 13 of 19, caution |
| One win flipped / two | passes / caution | caution / caution |
| One quarter removed | passes all 19 times | caution 13 times, passes 6 |
| Without Q4 2025 (seen) | 14 of 18, passes | 12 of 18, caution |

- **2018-19:** 5.0% against 10.1%, 6 of 8. **2024-26:** 7.0% against 12.6%, 9 of 11 (both against I1).
- **Second quarters:** 14.2% against 8.5%, 2 of 5. Other quarters: 3.3% against 12.6%, 13 of 14. Do not lean on this in spring.
- **Closest win:** Q3 2025, by 0.4 points.

## 6. Worth, Ensign, Total

- "Days, not dollars" and "about 65% of revenue" were stated. That a paying subscriber can know the days was in the checker's note but not in the draft. Added.
- **Ensign: skip is right.** I8 is a shade harder (5.4%) and we win 6 of 14, with 10.0%.
- **Total: information only is right.** The label was fixed before the score. Canadian drilling brought C$146m in 2025, a small part of the group. Nothing I built changes that.

## 7. Slips

- I8's gap for Q1 2018, printed by the scorer but not explained.
- Point 12's averages not named.
- Rules and scorer fix were committed 39 seconds apart, inputs and score 94 seconds apart.
- The request log has no line for the robots file or web pages of totalenergy.ca, only its reports. I cannot confirm the order of access there.
- Quartr calls were logged afterwards with one shared time.
- **Mine:** my first reading of the lists misread some oil sands lines and put the industry figure up to 2% off. I fixed my code, not the tester's numbers.
