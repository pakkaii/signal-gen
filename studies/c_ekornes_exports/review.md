# Independent review of the Ekornes test (2 January 2027)

## List of extra simple forecasts, written before any of them was scored

Written after reading `score.py`, `out_first.txt` and the company's reports, and before `review.py` was run. They can only make the test harder or show how hard it is. None can improve the verdict. None uses exports of the quarter being forecast.

1. **Working days.** All the tester's plain bases and mixes, moved by the number of working days in Norway (Monday to Friday less public holidays). The calendar is free to all. Easter moves between quarters.
2. **Order book, plain reading.** All plain bases and mixes, moved by the growth of the order book on the same date a year ago, whole and half. (The tester moves each base by the order book against the quarters that base was drawn from. That is a different sum.)
3. **Order book against three months earlier**, whole and half: on the last quarter and on the average of the last two.
4. **Order book made comparable.** From the end of 2016 the company says the order book is not comparable with a year before, and prints one part of the gap (goods already sold but booked later). That part is added to the year-ago order book where printed. On year ago, and on the tester's two hardest mixes.
5. **Year ago plus the latest yearly change in kroner** instead of per cent.
6. **Middle value of the last four quarters**, alone and half with year ago.
7. **No picking at all:** the average and the middle value of all the tester's single guesses. This one is fairer to the signal, because nothing is picked after the fact.

Pools shown, each with its own hardest guess: all; without the half order book; without anything from the order book or order intake; past revenue only. The average of the two hardest is allowed in each pool.

## Forms with exports, for hints only

All twelve forms fixed by the tester are scored against each pool. Found afterwards, so hints only: window two months earlier; the hardest guess averaged half and half with our formula; the hardest guess moved by half the growth in exports; a straight line fitted to earlier quarters only.

---

*The list above was committed (a0aaf50) before anything was scored. Everything below was written afterwards.*

## Verdict: I agree. Skip, on both measures

| Hardest simple forecast taken from | We won | Last 8 | Our miss | Its miss, share of the quarter itself | Its miss, share of the average quarter |
|---|---|---|---|---|---|
| All 541 guesses, as the tester ran them | 4 of 17 | 2 | 10.2% | 5.6% | 5.2% |
| The same, one seasonal step put right (mistake 1) | 5 of 17 | 2 | 10.2% | 5.8% | 5.4% |
| Without the half order book | 7 of 17 | 3 | 10.2% | 6.6% | 6.6% |
| Without orders of any kind | 7 of 17 | 3 | 10.2% | 6.6% | 6.6% |
| Past revenue only | 6 of 17 | 3 | 10.2% | 8.8% | 8.6% |
| One plain guess: the quarter a year ago | 7 of 17 | 2 | 10.2% | 9.5% | 9.4% |

Every line says skip. The last one matters most. Nothing was picked there, the order book plays no part, and the signal still loses.

## What I rebuilt

- **Own code** (`review.py`), from the saved files of Statistics Norway, the European Central Bank and the typed company figures. All 494 forecasts that use exports (ours and the twelve other forms, 38 quarters) agree with the tester's. So does the hardest guess in all 38 quarters.
- **Company figures:** 219 of 225 were found in the reports. The other six are worked out from two printed figures (a half-year split in two, a year less nine months, two rounded percentages). Every figure of a quarter with its own report was found in that report.
- **Days on the reports:** the signature lines for 2015 to July 2018 were compared and agree. One report was signed a day before the day used, which changes nothing. For the counted quarters from 2019 on, the day on which each report file was made (stored inside the file) is the day used or the day before. For October to December 2025 it is the file date on the company's server, one day after the day used.

## The order book was in print

- In all 17 quarters, both the newest order book and its year-ago figure were printed at least 48 days before the forecast day. An outsider could do the sum. The rival stays in.
- In 15 quarters it is the order book at the start of the quarter. In two it is an older one, because nothing newer was out.
- None of the order-book figures was rolled back from orders and revenue. One comes from a printed percentage.
- From the end of 2016 the company itself warns that the order book is not fully comparable with a year before. Corrected for the part it prints, the best order-book mix misses by 5.8% and 5.4%. Nothing changes.

## Counting and timing

- **17 quarters is right.** With the rule as first frozen it is 15, with 2 won: skip. The change was committed before the export file was downloaded, and by the request log that order is right. It was made knowing the company's figures, but not the exports.
- **No forecast is later than the results.** The shortest lead is 8 days. So even if Statistics Norway had published up to a week later before 2024, no forecast would have come after the results.
- **Leaving out each quarter in turn,** with the hardest guess picked anew each time: skip 17 times of 17, with and without the order book.
- In one quarter the small Contract line was added to Stressless before the company had announced it. Without that step: still skip.

## Was the signal treated unfairly?

- **Goods in transit:** one month earlier misses by 10.7%, half a month earlier by 9.8%, two months earlier (hindsight) by 15.4%. No help.
- **None of the twelve forms fixed beforehand reaches even caution** against the hardest guess, with or without the order book. One does against past revenue only (half our formula, half an order-book rule: 10 of 17, 7.6% against 8.8%). But that form contains the order book itself, so it says little about exports.
- **No picking:** the plain average of all 540 guesses misses by 7.8%. We beat it in 7 of 17. So the skip is not made by choosing the best of 541 afterwards.
- **Codes:** in 2026 most seats moved from the code for wooden frames to the one for metal frames. The signal adds both, so it is not hurt. The form with wooden frames only is.
- **In 2020 to 2023,** not counted, we beat the hardest past-revenue guess 13 of 16 times (9.4% against 16.4%). The signal sees very large moves. It does not see ordinary ones.

## Extra simple forecasts

None was harder than the tester's hardest. The best was the order book made comparable (5.8%). Working days: 9.2%. The order book against three months before, half: 8.9%. All skip. Full list in `out_review.txt`.

## Does adding exports to the order-book rule improve it? (second grade)

The miss falls from 8.6% to 7.6%, but only 8 of 17 are won: skip. Mixed into the hardest guess, exports make it worse (6.4% against 5.6%, hindsight).

## Mistakes found

1. **A seasonal step is not what its name says.** "Last quarter x season of two years" compares each year-ago quarter with a quarter three later, not with the one before it. It is part of the hardest guess. With the usual step the rival gets slightly weaker (second line of the table). Same word. The frozen code and first score were left alone; `results.md` has a dated correction.
2. **The hardest guess was described too simply** in `results.md`. Corrected.
3. **Slip 4 was wrong:** the order book one month into the quarter was given in words only, in all four reports for 2015. Corrected.

## Privacy and history

- I searched every line this folder adds in the commits not yet pushed for each typed company figure and each forecast, and read the rules, notes and score outputs. None is there. No signed miss by quarter, no score that leaves out one named quarter, no change by quarter in words or per cent, also not in `frozen_choices.json`. **Nothing has to be removed from history.**
- No personal name, e-mail address of the owner or Windows account name. The commit script holds only the project's public GitHub name and its no-reply address.
- The commit numbers in `results.md` are the present ones; the first three match the renumbering list, and their contents for this folder are the same as before.

## Doubts left

- Exports are today's revised values. First prints for the seat codes cannot be had from the saved files.
- 17 quarters in two groups, eight before 2020 and nine from 2024, is a small number. But no cut of them comes near the bar.

No web request was made for this review, and no forecast for October to December 2026 was worked out.
