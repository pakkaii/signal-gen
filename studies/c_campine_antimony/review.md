# Independent review of the Campine test (2 January 2027)

## The skip stands

I agree with the tester: **skip**. Belgium's antimony oxide exports follow the division's sales closely, but a free metal price put on past sales does about as well on the first measure and better on the second.

My own script (`review.py`, output in `out_review.txt`) reads the company's papers and Eurostat's files afresh. It gives the same forecasts to within rounding, and the same scores.

| | Share of the half-year itself | Share of the average half-year |
|---|---|---|
| Our average miss | 6.07% | 6.75% |
| Hardest simple forecast | 6.77% | 4.75% |
| Won | 5 of 12 (last 8: 3) | 8 of 12 (last 8: 4) |
| Word | skip | skip |

## It is a narrow skip

- **First measure:** one more win would make it "caution".
- **Second measure without the company's own sales forecasts:** 6.75% against 9.00%, 5 of 12 won. Again one win short of "caution".
- **Hindsight helps the easy guesses.** The hardest is the best of 505 on these same 12 half-years. Choosing it each time on the other 11, and using it on the one left out, it misses by 13.3% and 17.3%, and we win 9 and 10 of 12. Our rules judge by the best of the list, so this does not change the word. It does mean "skip" here says "not shown to beat a free price", not "the exports are useless".
- Leaving out each half-year in turn and choosing the hardest guess again, the lower word is skip all 12 times.

## Were the simple forecasts fair?

**The company's sales forecasts: yes.** Three group forecasts exist: 4 January 2023 (not counted), 12 December 2024 and 28 May 2025. The last two were in print 67 and 81 days before our forecast day. The guess falls back on the metal price in the other ten half-years. I also read four company notices the tester had not opened (November 2019, August, October and December 2025). They give no sales forecast, only profit. Nothing unprinted was used.

**The metal price: yes, with one thing to know.** It is a customs price of antimony metal entering the EU, from the same Eurostat release as our sixth month. So it was out whenever our signal was. Treating its sixth month as late changes little: 6.15% and 4.78%, still skip. If our own sixth month is dropped as well, the first measure becomes "caution" and the second stays skip.

**A rival, or a shorter form of the signal?** A rival. It is another product, going the other way, into the whole EU, and the rules named it before any score. The owner's rule says a published price is always a free step. It is closely related, though: its changes and those of Belgium's exports have a correlation of 0.88. Campine is itself a very large buyer of the metal, so the price partly reflects its own purchases. The verdict under each reading:

| Simple forecasts allowed | First measure | Second measure | Lower word |
|---|---|---|---|
| All (the verdict) | 5 of 12, against 6.77% | 8 of 12, against 4.75% | **skip** |
| Without company forecasts | 5 of 12, against 6.77% | 5 of 12, against 9.00% | skip |
| Without anything from customs records | 7 of 12, against 14.63% | 8 of 12, against 16.48% | caution |
| Without both | 9 of 12, against 21.96% | 8 of 12, against 31.96% | caution |

Only by barring the free metal price would the word rise, and then only to "caution".

## Extra simple forecasts

The list below was committed (8b08fd2) before any item was scored. I had read the tester's results first. None uses Belgian exports of the half-year being forecast. There are 69 in all.

1. **Steady rate:** antimony sales per unit of metal price, averaged over past half-years, x the price now.
2. **Smoothed metal price:** this half-year's and the one three months earlier.
3. **Metal price one or two months earlier.**
4. **Straight line** of antimony sales on the metal price, past half-years only.
5. **Value of antimony metal entering the EU.**
6. **Two prices together:** metal and oxide.
7. **Company forecast, other ways:** less the average other sales of the last two half-years, or x the average share.
8. **Crowd:** middle value or average of the whole list, or of those moved by the metal price.

**Two kinds were harder than the tester's best on at least one measure.**

| Extra | First measure | Second measure |
|---|---|---|
| Metal price one month earlier, on the same half of two years | 5.61%, we won 6 of 12 | 6.16%, we won 6 of 12 |
| Company forecast less the average other sales; elsewhere the tester's best guess (first) or the last two half-years moved by the price (second) | 5.66%, we won 4 of 12 | 4.38%, we won 8 of 12 |

Against these our miss is no longer smaller on the first measure either. That supports the skip. They were the best of 69, and the second row partly builds on a guess picked after the score, so they are support, not the judge.

## Company figures

- All 27 rows typed by the tester match the papers. So do the three company forecasts.
- **January to June 2016:** stands in the year-ago column of the paper of 29 September 2017, for each unit and for the group. No restatement is mentioned there. The original paper is not on the site, so its first print cannot be checked.
- **Second halves:** year less first half, same footing both times. Correct for all.
- **January to June 2018:** the old antimony unit equals the new one plus Metals Recovery, ratio 1.0000, for both January to June 2017 and the year 2017. The bridge is sound.
- **January to June 2024:** the tester read the unit split from the 2025 paper, because the 2024 table cannot be read as text. I opened the 2024 page: same figures.
- **Results dates:** all 20 match the company's list. Forecast day to results: 7 days at the shortest.

## Order of work

Rules 19:23:11, customs records fetched from 19:23:35, inputs 19:24:30, first score 19:24:37 (local time). The order is right and the rules and scorer were not touched afterwards. The gaps are very short, as the tester says. One promised view was done in part only: the paid price list, for three half-years. It was never the judge.

## Mistakes found and corrected in results.md

1. The summary said the easy guess was closer more often. True for the first measure only.
2. The remark that two papers say 2 September is wrong: both say 1 September. `dates.csv` carries the same remark; it was fixed with the rules, so it is left as it is. No number changes.
3. The note on four lines scoring without one named half-year was out of date. They are gone from the file and its history. I checked both.
4. One remark on the size of a yearly sales change was removed.

## Doubts that remain

- `frozen_choices.json` held a few company changes by period and five unsigned misses. The coordinator took them out, also from the unpublished history, on 2 January 2027; each place is marked. No rule was touched.
- The 46-day rule is Eurostat's timetable as the tester recalls it; no copy of the page was saved. The shortest lead, 7 days, is the one that could fail, and losing it would leave 11 half-years: too few to judge.
- Today's revised customs figures were used on both sides.

## A better form for later?

Not worth a new test now. "Year ago x exports" (4.6% and 5.0%) and "five months only" (5.3% and 4.8%) miss by less than the main formula, but neither beats the hardest guess on the second measure, and both were noticed after the score. Only new half-years could settle it, and the company's purchase of Flamaway in September 2026 changes the division.

Forecasts of a reported figure, not investment advice.
