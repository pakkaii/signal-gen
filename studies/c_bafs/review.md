# Review of the Bangkok Aviation Fuel Services test (26 December 2026)

**Agree: skip.** My own rebuild gives the same scores: 3.14% against 1.82%, closer in 9 of 26 quarters and 2 of the last 8. No number in the score changes. I found no mistake that hides a good idea.

Script: `review.py`. Output: `out_review.txt`. Nothing was downloaded and Quartr was not used.

## What was checked

| Question | Answer |
|---|---|
| Is the main formula the frozen one? | Yes. The scorer changed after the freeze only in where it looks for its input files. |
| Flight counts | Read again from the airport company's own workbooks: 172 cells, 43 quarters, largest gap 0.46%. Airports, home and abroad, and months are right. With workbook counts our formula misses by 3.13%. |
| Base period | Right: the same quarter a year ago, for litres and flights alike. |
| Litres | 35 reports reopened. 31 print the quarter itself. Four fourth quarters are the year less nine months, as the rules say. |
| Results dates | 46 compared with the list of exchange notices, none different. |
| Yearly targets | Each was in print on the forecast date. Litres "done so far" are first prints, and the quarter before was always out. No leak found. |
| Quarters left out | Right. With January to March 2019 added: 3.09% against 1.75%, 9 of 27, skip. |
| Second figure | 2.78% against 2.04%, closer in 11 of 24: skip. |

## The weights

- They are the tester's estimates, but they are sensible: read as litres per departure they give the printed level to within 15% in every quarter.
- 150 neighbouring sets miss by 2.60% to 3.76%. All are skip.
- The formula fails because fuel per flight fell when flights came back in 2024. No fixed weights can follow that.

## Could another form have passed?

- **Plain Suvarnabhumi flights** (1.81%, closer in 14 of 26) were named beforehand. They tie with the hardest forecast: skip.
- **With last quarter's drift added:** 1.78%, 16 of 26, 2 of the last 8: skip.
- **Averaged with the hardest forecast:** 1.41%, 19 of 26, but 3 of the last 8: caution at best. I found this after the scores, so it cannot raise the verdict.
- **The four newest quarters,** with dates that cannot be proved for three of them: Suvarnabhumi flights missed by 1.5%, that average by 1.2%, the hardest forecast by 1.8%. Too few to settle anything.

**Live follow-up:** worth it only as a cheap side note. The Airports of Thailand forecast reads the same dashboard anyway. Fix one form, the average of plain Suvarnabhumi flights and the hardest forecast, and write it down each quarter. It needs about eight quarters. It is not a signal to build.

## Harder forecasts nobody named

Half yearly target by last year's pattern and half last quarter by season misses by 1.79%, a little less than 1.82%. The 2015 decks also print 8% and later 8.7% growth beside the yearly target; using those gives 1.84%. Neither matters.

## Firmness

Leaving out any one quarter, or any two, still gives skip.

## Mistakes corrected in results.md

1. "Flights do track fuel: right side of a year ago in 25 of 26" proved nothing: litres rose in all 26 quarters.
2. "Last 8" was not explained. It is one quarter of 2019 and seven from January 2024 to September 2025. The four newest are missing.
3. "No weighting helped" was too strong: none of the 70 sets left out Don Mueang's domestic flights. The verdict is the same.
4. The dates of older targets rest on file names, because those decks were put on the server again in August 2022.
5. "The company's figures stay in data/" was not fully true. See below.

## Before any push

The company allows personal use only, and the airport tables are to stay local. These tracked files hold more than scores. I did not change them, because a review may not alter first scores. They are also in unpushed history.

- **`out_checks.txt`:** the last line prints one past quarter's litres. The lines above it give signed misses for four quarters, and `checks.py` holds the flight totals behind them. Together they give the litres back.
- **`out_first.txt`:** three lines headed "quarter, M's miss". With `flights.csv` and the formula they give each quarter's growth, except for the sign of the miss.
- **`flights.csv`:** 43 quarters of flights and passengers by airport. Move it to `data/`; the scorer already looks there.

Settled on 27 December 2026: they were taken out of this folder and of its earlier commits before publishing. The full files stay on our computer.
- **`checks.py`:** 16 airport totals typed in.

## Remaining doubts

- Rules and inputs are only four minutes apart, and the first score came six seconds after the inputs. I cannot prove how much was seen before. A skip is not flattered by that.
- The yearly report for 2025 on disk is the revised one of 26 March 2026, not the first print. It touches no counted quarter.
- The deck of 29 November 2024 is a video, so one early figure may be missing from the rivals.

## Verdict

**Skip.** Closer in 9 of 26, 3.14% against 1.82%.
