# Review of the Deutsche Telekom test (26 December 2026)

**I agree with "build with caution", but only just, and for the signal rather than for this exact formula.**

- **T-Mobile's report helps.** With it the miss is about 0.5%. Without it the best simple forecast misses by about 1.0%.
- **The formula's own extra step does not help.** A simpler use of the same report, left out of the rivals, is almost as good (0.52% against 0.47%). Counted as a rival, it would turn the verdict to **skip**, by a hair.
- **It is an accounting link, not foresight.** Deutsche Telekom adds T-Mobile's sales into its own. The test says so, fairly.

I rebuilt everything with my own code (`review.py`, `out_review.txt`). All scores match.

## The strongest objection: a rival was left out

The test's hardest rival is T-Mobile's sales in euros times last quarter's share. That is an easy target, because it lets the German and European business swing with the dollar.

A careful reader would do this instead: T-Mobile's sales in euros, plus last year's rest at its latest growth. No ratio. The test named this rival for the United States part alone, but not for the group.

| Simple forecast | Miss | Ours closer | Last 8 | Verdict if it were the hardest |
|---|---|---|---|---|
| The test's hardest rival | 0.88% | 10 of 14 | 7 of 8 | caution (a pass, held back) |
| Plain addition: T-Mobile in euros + last year's rest | 0.89% | 11 of 14 | 5 of 8 | caution (a pass, held back) |
| The same, with the ratio (the test's first side version) | 0.89% | 9 of 14 | 4 of 8 | caution |
| Ratio, rest at the company's own range | 0.61% | 7 of 14 | 4 of 8 | caution |
| **T-Mobile in euros + rest at its latest growth** | **0.52%** | **8 of 14** | **4 of 8** | **skip** (9.9% better; 10% needed) |

**Why I still say caution.** The last line is not a rival to the idea. It is the idea, with one step fewer. It beats the best forecast without the report in 10 of 14 quarters and 6 of the last 8, with half the miss. If the project builds this, it should use the simpler version.

**The case for skip.** The rules fixed beforehand say that simpler uses of the same report count and must be beaten. Read strictly, that includes this one. The main session should decide with that in view.

**When it was found.** After the scores. The test had it too, in `out_checks.txt`, but its results did not mention it. I tried eight extra simple forecasts in all; this is the only one that would change the verdict.

## The other checks

1. **Figures: no errors found.** I read 8 of the 31 results papers or slides on Quartr. Every counted quarter, and every year-ago figure under it, agrees either directly or through half-year, nine-month or yearly totals (within 1 million euros of rounding). They are first prints. The one exception is the United States part for October to December 2025, worked out from a year total printed in May 2026. The group total for that year is the same in February and in May.
2. **T-Mobile and the euro rate: all 55 quarters match** the saved files, first-filed values.
3. **Missing quarters.** Only January to March 2019 is missing outside 2020 to 2023 since the papers begin. It needs the growth of the rest in late 2018, which no paper on Quartr that I found prints. The versions without growth would have missed by about 1.4%, and the test's hardest rival by 1.2%. One quarter would not settle anything. For 2014 to 2018 I looked at the revenue pages of the 2018 yearly report: years only, no quarters. So 14 is what can be reached today.
4. **Order of work: sound.** The rules, scorer and signal have not changed since the first commit, and the first score file is unchanged. The rule that holds a narrow pass at caution was in that first commit. It is applied correctly: 10 wins are needed, 9 would fail.
5. **One thing I cannot prove.** The log lists 47 Quartr calls between the rules and the inputs, which were committed 3 minutes 27 seconds apart. That is one every 4 or 5 seconds. It leaves little time for one call per message, and the log has no times. It does not touch the scores.
6. **Company guidance.** The October 2024 paper prints 2.5% to 3% a year for revenue **outside the United States**. The results left this out; I added it. In the nine quarters where it was in print, using it for the rest misses by 0.56% against our 0.47%, and ours was closer in only 4 of 9. The October 2026 event sets no new range.
7. **Known one-off changes.** UScellular and Metronet were bought by T-Mobile, so they are already in its dollars. The Romanian mobile business was sold in 2025, which lowers the rest slightly. Allowing for it would have made our worst quarter (October to December 2025, already too low) worse, so it does not help us. I did not look up its size. Working days hardly matter for monthly phone bills.
8. **Timing: sound.** T-Mobile always filed after the quarter ended, so the rate for the whole quarter was known. The lead is 8 to 26 days, middle 15. In no quarter did the forecast have to wait for Deutsche Telekom's own earlier report.

## One change at a time

| Change | Miss | Closer than the test's hardest rival |
|---|---|---|
| As tested | 0.47% | 10 of 14 |
| Ratio from two quarters ago | 0.46% | 10 |
| Ratio averaged over four quarters | 0.46% | 9 |
| Ratio of a year ago | 0.47% | 7 |
| Ratio of the last full year (my own reading of it) | 0.50% | 8 |
| No ratio | 0.52% | 9 |
| Rest: half its latest growth | 0.52% | 8 |
| Rest: flat | 0.89% | 5 |
| Rest: same as last quarter | 1.17% | 4 |

- **The average miss is steady; the count of wins is not.** Several equally sensible choices win only 7 to 9 times. That supports holding the verdict at caution.
- **Leaving out one quarter:** against the test's hardest rival it is never skip. Against the left-out rival it is skip in 8 cases and caution in 6.
- **Drawing the 14 quarters again at random,** our lead over the best forecast without the report is 0.3 to 0.9 points in nine draws of ten.

## Is it worth having?

- **Against plain addition** (T-Mobile in euros plus last year's rest), the formula cuts the miss from 0.89% to 0.47%. All of that gain comes from carrying forward Deutsche Telekom's own latest growth. None comes from T-Mobile.
- **About 0.5% is roughly 140 million euros a quarter.** What is left is the German and European business, for which there is no signal.
- **Professional forecasters almost certainly do this sum already.** The company publishes their average, but it could not be used here. So the test shows a good forecast, not an advantage over the market.

## Access and privacy

- **telekom.com:** five pages were read: the robots file, the home page and three terms pages. No figures were taken. Stopping there was right: the terms allow its publications and website text for journalism only, and anything else needs written consent.
- **Refused sites:** none was contacted (T-Mobile's own site, www.sec.gov, the barred rate server).
- **The two slips on spacing and order** are admitted in the results.
- **Private details:** none in the committed files. The company's figures stay in the local data folder. The live forecast prints one derived number for the rest of the group, which is harmless.
- **This review** made 15 Quartr calls, one per message, and no web requests.

## Corrected in results.md

Each is marked: the left-out rival; the company's range outside the United States; how many quarters that range covers; the UScellular purchase, now confirmed; and the "not yet reviewed" line. The verdict line is unchanged.
