# Independent review: Millat Tractors, gross profit from the tractor count

28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded; Quartr was not used.

## Verdict

**Build with caution.** I agree with the word, and it is firmer than the draft made it look: against harder simple forecasts the score still reaches "worth building", but one flipped win now undoes it on both measures, not only on the second.

| | Main measure | Second measure |
|---|---|---|
| Tester's list (145 forecasts) | 36 of 47, last 8: 6, 14.6% v 28.3% | 37 of 47, last 8: 5, 11.9% v 39.5% |
| **With my 505 added** | **35 of 47, last 8: 5, 14.6% v 26.3%** | **36 of 47, last 8: 5, 11.9% v 36.9%** |
| Hardest now | last quarter's profit per tractor x half last quarter's, half last year's tractors, allowing for shut days | profit per tractor of four quarters x average tractors x season, allowing for shut days |
| One win of the last 8 lost | caution | caution |

None of the 650 gives skip. 35 would give caution if they were the judge.

## 1. Rebuild

- My own code, written from the frozen file, gives the same 47 quarters, wins, misses and hardest forecasts on both measures. `score.py` run again prints `out_first.txt` exactly.
- **The last 8:** the same quarter by quarter. On the second measure the lost ones are July to September 2025, October to December 2025 and April to June 2026. One of the five wins is thin: January to March 2026, 30.6% against 31.3%.

## 2. Was the count out first?

- **13 of the 47 quarters rest on the assumed day.** They are the January to March and July to September quarters of 2011 to 2016 and October to December 2012, with results on the 22nd to 31st of the next month. No dated page was found. The shortest is January to March 2015 (results on 22 April).
- **4 more** (first quarters of 2018, 2019 and 2025, third of 2019) have a dated page, but on cars only. The association prints both in one paper, so this is a small doubt.
- The other 30 are safe: 8 short ones have a dated page on tractors, 22 have results more than 12 days after the 19th.

| Quarters kept, both lists | Main | Second |
|---|---|---|
| Without the 13 | 24 of 34, worth building | 25 of 34, worth building |
| Without the 13 and the 4 | 20 of 30, **caution** | 21 of 30, worth building |
| 2017 on | 17 of 23, worth building | 18 of 23, worth building |

Each "worth building" here falls to caution with one win less, except the second measure in the first and last rows. If all 13 counted as lost against the tester's hardest forecast, we would still win 25 and 26 of 47. Caution does not depend on the day.

## 3. Forecasts nobody had named

I committed the list (cef70ad) before scoring it, but after reading the draft.

- **The gap:** past tractor counts are public, so a guess of volume may use them. Last quarter's profit per tractor, or the latest price x recent margin, times 19 guesses of volume. These are the hardest on both measures.
- Also three-year seasons, middle values, thirds and the averages of 3, 4, 6 and 8. A few beat the tester's hardest on the second measure, none is the hardest of all.
- **Tax:** a July 2019 tax rise is named in a news page on disk but not on the frozen list. Adding it changes no word.
- **Price list:** still no dated history. As a bound I told every simple forecast the quarter's true sales per tractor, which nobody could know. We still win 35 and 32 of 47, 4 of the last 8: caution, not skip.
- **Restated July to September 2024:** in print before October 2025. Using it changes nothing.

## 4. Order of work

- File times agree with the commits. The rules file and scorer were saved at 12:51:18 and committed at 12:51:45. The first table of readings was made at 12:51:59. The inputs were final at 12:52:41, committed at 12:52:48. The score file was opened at 12:53:48 and closed at 12:54:11: 23 seconds, and one run takes 22. The fingerprints still match, and neither rules nor scorer changed since.
- This supports the stated order. It cannot show what was read on screen.
- **Not blind to the idea.** The tester had read that the same count forecast Millat's sales in 50 of 53 quarters, with a miss near 6%. Success on gross profit was therefore likely. The main form was not picked for its score: a side form does better (13.1% and 11.1%).

## 5. Figures and count

- 204 of 210 readings are printed in their own report with a cost that fits. The other 6 are scans; I read their three pages by eye and they agree. I also read about 20 quarters line by line, with all of the last 8.
- First prints are used. Later papers restate some years (year to June 2010 up 3.9%, July to September 2024 up 6.6%).
- **Count:** eight figures for Millat in dated news pages equal the workbook, three of them not listed in the draft: December 2017, July to November 2024 and July to November 2025. The year to June 2017 differs by 15 tractors in 34,506. No first print from before 2017 is on disk, so older changes stay unchecked.

## 6. Git

- **Commit e11900e:** `requests_log.csv` lines 4 to 36 hold headlines in the links (31 and 33 also in the last column); `get_extra.py` lines 3 and 4. The same two files sit unchanged in every commit up to the one before 283b2e8, which removed them (its own difference shows them as deleted lines). Not pushed.
- No reports, pages, tables or personal details in this folder's commits.

## Corrected in results.md

Status line, the harder forecasts, the 13 and 4 quarters, the checked counts and the 2019 tax rise.

## Doubts left

- The last 8 miss by about 20%, twice as much as before, because the margin jumped.
- Much of this is arithmetic on a count that had already passed its test on sales. It is not a second proof.
