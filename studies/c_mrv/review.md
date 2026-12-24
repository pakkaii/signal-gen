# Independent review: MRV, revenue of the Brazilian homes business

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: build with caution. Agreed, but only just.

| Rival | Won | Miss, ours v rival | Last 8 |
|---|---|---|---|
| Year ago x last quarter's yearly growth (hardest) | 18 of 31 | 6.1 v 7.6 | 5 of 8, 5.8 v 6.6 |
| Same as last quarter (hardest before the last 8) | 19 of 31 | 6.1 v 7.8 | 6 of 8, 5.8 v 8.1 |
| Company's yearly range (2024 and 2025 only) | 5 of 8 | 4.2 v 6.6 | |

"Caution" needs a miss at least 10% smaller and 16 wins. It has 19% and 18 wins. "Worth building" needs 22 wins. A coin would win 18 or more of 31 about 24% of the time.

## 1. Rescoring

All 47 quarters, 388 forecasts and 8 average misses agree with the first score. No differences.

## 2. One input breaks the frozen rule

The frozen rule takes out a block sale to a fund if the notice prints its amount. The amendment says the October to December 2019 notice does not print it. **It does:** page 2 gives 83 million reais for four rental blocks. Page 7 adds that the result goes to "other operating income". A later MRV table confirms the 83 is inside the 1,382 used.

| October to December 2019 | Sales used | Forecast (actual 1,420) | All 31 quarters |
|---|---|---|---|
| First score | 1,382 | 1,486 | 6.12 v 7.57, 18 won |
| As the frozen rule says | 1,299 | 1,446 | 6.03 v 7.57, 18 won |

The mistake hurt the formula, so it does not weaken the verdict. The input file and first score are left as they were. A proper fix belongs in `frozen_amendment.json`, with both scores shown.

## 3. Order of work and the deciding formula

- Rules and scorer 02:49:28, inputs and amendment 02:56:29, first score 02:56:58, write-up 02:57:38. Rules, scorer, inputs and first score were not changed afterwards.
- The page pictures still on disk from before the rules show sales notices only. Pictures of revenue tables start after them. This fits what the frozen file says had been seen.
- **The formula matches two of Direcional's side versions, not one.** With no services line and revenue already after taxes, "last quarter's share" and "last quarter's revenue x growth in balance plus sales" are the same sum. At Direcional the first would have been "caution", the second "skip". `results.md` named only the first.

**Did the two decisions on sales help the result?**

| For information only | Won | Miss, ours v hardest rival |
|---|---|---|
| As scored | 18 of 31 | 6.1 v 7.6 |
| Without January 2015 to June 2016 (net sales worked out) | 15 of 25 | 5.2 v 6.9 |
| São Paulo city sales taken out (118 and 294) | 17 of 31 | 6.4 v 7.6 |
| City and fund sales taken out | 17 of 31 | 6.4 v 7.6 |

- The rule for net sales before April 2016 was fixed with the other rules. It does not help the result.
- Keeping the city sales was written down 29 seconds before the score, following Direcional. It helps a little. Without them the verdict is the same, but the lead in the last 8 quarters nearly goes (6.5 v 6.6).

## 4. Inputs against the documents

- **33 figures** read in the document that first printed them: revenue and unbooked balance for 12 quarters, net or gross sales for 9. They include April to September 2015, October to December 2019, January to March 2018 and July to September 2026. All match as typed. The only fault is the 83 million above.
- **12 dates** match, five of them for early notices. The 2019 notice does misprint its year.
- **Scope:** the 2024 to 2026 tables read are the homes business alone, without the US arm. The 2019 figure is from before the US purchase.
- **Where read:** Quartr's list for MRV starts in 2022. Earlier quarters were read in the saved copies from MRV's own document service.

## 5. Rivals and company targets

- The hardest rival was chosen as the frozen file says, and the verdict was checked against both.
- The ranges for 2024 (8 to 8.5 billion) and 2025 (9 to 9.5, then 9.5 to 10.5) are as printed and were out in time. An older 2025 range (8 to 8.5, February 2023) is missing from the frozen file. It had been replaced before it could matter.
- **2026:** no range found in the investor day slides or in searches of its call and the results call. The slides show 10 billion a year as a standing goal, with no date.
- On the 8 quarters with a range, the hardest rival missed by 4.4 against our 4.2. There is almost no lead there.

## 6. How much hangs on one or two quarters?

- **Any one quarter out:** still "caution". The weakest case is without October to December 2019 (17 of 30, 6.2 v 7.0).
- **Two out:** without that quarter and July to September 2015 it is 6.3 v 6.5, a skip. Those two give 39 of the 45 points gained on the hardest rival. In both, the rival was wildly wrong (24% and 21%).
- Against "same as last quarter", the same two quarters out still leaves 6.3 v 7.6.
- **2018 and 2019 are weak:** 3 of 8 against both rivals, and a larger miss than "same as last quarter" (6.5 v 5.9).
- **Quarters seen beforehand** (six) do not carry it: 13 of 25, 6.7 v 8.0 without them.

No rule here turns this into a skip. It is a reason not to go beyond "caution".

## 7. What it means for the Direcional hint

**It is not independent proof.** Both tests count exactly the same 31 quarters. Both builders sell mainly under the same federal housing programme, and both sold to São Paulo city in the same two quarters.

| Won against "same as last quarter" | Direcional, last quarter's share | MRV |
|---|---|---|
| 2015 to 2017 | 4 of 12 | 8 of 12 |
| 2018 and 2019 | 7 of 8 | 3 of 8 |
| 2024 on | 6 of 11 | 8 of 11 |

- The two gains hardly move together (link 0.07 on a scale to 1), so one shared event does not explain both.
- But the formula won in different years at each builder. Both won in only 9 of the 31 quarters.
- Fresh evidence means quarters not yet reported, or a builder in another market.

## 8. Corrections made in results.md

- The 2019 fund sale: the notice does print the amount. Corrected score added, first score kept.
- The Direcional section: two side versions match this formula, and the quarters are the same. "Yes, but modestly" is now "Only partly".
- The line asking for a review now points here.

## 9. What a reader could get wrong

- "19% smaller miss" sounds solid. Most of it comes from two quarters in which the rival failed.
- "Backs the hint" is not a second proof. It is the same years again.
- The formula runs low in 20 of 31 quarters, and missed the newest and largest quarter by 16%.
