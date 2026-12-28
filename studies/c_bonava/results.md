# Bonava: does its own calendar of homes to be finished tell the quarter's revenue?

**Final word: skip, under both readings.** Tested and independently reviewed on 28 December 2026 (`review.md`).

**Correction, 28 December 2026 (review):** past group figures for 2022 and January to March 2023 still held Norway, against the rules. With Norway taken out, reading 1 is 15.2% against 14.6% (9 of 20 won) and 18.9% against 19.9% (9 of 20). Reading 2 is 15.2% against 13.9% (9 of 20) and 18.9% against 17.2% (8 of 20). Last 8 won: 2 and 3, as before. Skip stays. The numbers below are the tester's, before this correction, unless marked.

## Verdict

- **Reading 1 (the calendar is our signal): skip.**
- **Reading 2 (the calendar belongs to the company's outlook, so rivals may use it simply): skip.**

The owner still has to rule which reading counts. It makes no difference to the word.

The calendar does say something about the quarter. But a simpler guess does as well: take the same quarter a year ago and multiply it by the growth of the order book, a figure in kronor that Bonava prints in every report. Our formula was closer in only 9 of 20 quarters.

There is a second problem. **Since the report of May 2025 the calendar is no longer in the reports.** It sits only in an Excel file that is overwritten every quarter. For five of the last six quarters I could not get the calendar that was in print beforehand.

| 20 counted quarters | Our miss | Hardest rival | Its miss | We were closer | Last 8 | Word |
|---|---|---|---|---|---|---|
| Reading 1, share of the average quarter | 15.1% | year ago x order book growth | 14.3% | 9 of 20 | 2 | skip |
| Reading 1, share of the quarter itself | 18.7% | the same | 19.2% | 9 of 20 | 2 | skip |
| Reading 2, share of the average quarter | 15.1% | homes due x revenue per home (last 4 quarters) | 14.1% | 8 of 20 | 3 | skip |
| Reading 2, share of the quarter itself | 18.7% | homes due x revenue per home (last 8 quarters) | 17.2% | 8 of 20 | 3 | skip |

**This is the second score, after a correction.** In the first score one calendar was wrong (see "The wrong calendar"). With it: 21 quarters, our miss 19.8% and 28.0%, 9 won of 21 under reading 1 and 9 or 7 under reading 2, and also skip twice. Both outputs are kept: `out_first.txt` and `out_second.txt`.

## The words

- **Handed over:** the buyer gets the home. Only then does Bonava book the revenue.
- **Calendar:** the company's chart of homes due to be finished in each coming quarter, by country, with a line for the homes already sold.
- **Order book:** the value of homes sold but not yet handed over.
- **IFRS net sales:** revenue by the normal accounting rules, booked at handover. This is the figure tested, for the whole group, as first printed. Since 2025 Bonava puts another figure first, which grows as building goes on. That one was not used.
- **Slippage:** the difference between homes finished on paper and homes handed over.

## The formula, fixed beforehand

Homes due next quarter x share already sold x revenue per home of that country, times a correction for slippage: the last four revenues divided by what the calendar had pointed to for those quarters.

**Countries that were sold:** 2016 to 2019 includes Denmark, Norway and St Petersburg, as reported then. From 2024 the figure is without Norway and St Petersburg, and the calendars of 2022 and 2023 were put on the same basis. *Corrected 28 December 2026:* past revenues were not, for 2022 and January to March 2023 (see the top).

## Which part helped

Grade B, against shorter forms of our own formula: **skip**. The best of them is homes due x revenue per home by country, with no sold share and no slippage. It misses by 12.2% and 13.7%, and is closer than ours in 12 of 20 quarters.

- **The country helps.** A home in Riga or St Petersburg brings far less than one in Germany.
- **The sold share hurts.** Homes not yet sold often are by the time they are finished.
- **The slippage step hurts too.** The last four quarters say little about the next.

Looked at after the scores, so it cannot change the verdict: that short form against year ago x order book growth misses less (12.2% against 14.3%; 13.7% against 19.2%), but is closer in only 9 of 20 quarters. Under half won is still skip. *Corrected 28 December 2026:* with Norway out it is 12.2% against 14.6% and 13.7% against 19.9%, closer in 10 of 20. That would read "caution", but the form was picked after the scores and cannot raise the word. It is an idea for future quarters.

## How solid it is

- **2016 to 2019** (14 quarters): skip on both readings. **Since 2024** (6 quarters): too few, 2 won, our miss 25.0% against 14.8%.
- **Leaving out any one quarter:** no word changes.
- **Fourth quarters** (5): our miss 9.1% against 6.6%, 2 won. The other 15 quarters: 7 won, skip.
- **Without the first four quarters,** when the slippage step had little history: 7 of 16, skip.
- **Without Germany** (18 quarters to 2024): our miss 17.1%. The best of the five simple guesses tried here misses by 27.3%, and we were closer in 12 of 18. But the order book is not printed by country, so the hardest rival is missing from this comparison.
- **All 25 quarters,** with the newest older calendar for the five gaps: 11 won under reading 1, skip.
- **Which way it misses:** 4% too low on average. The largest: January to March 2026 43% too high, April to June 2017 35% too high, April to June 2024 33% too low.
- 44 simple forecasts without the calendar and 10 with it were named before the score. The average of the ten simple calendar forms, thought of beforehand as a later check, does better than any of them on the first measure (11.3%).

## Quarters

| | Quarters |
|---|---|
| Counted | July 2016 to December 2019 (14); January 2024 to March 2025 (5); January to March 2026 (1) |
| Not counted, no calendar from the quarter before | April to December 2025 (3); April to September 2026 (2) |
| Seen by the scout before the test (calendar and sales) | the four of 2019; January 2024 to March 2025 (5) |

Of the last 8 counted quarters, 7 had been seen before. Without the seen quarters 11 remain: too few, 5 won under reading 1.

The calendar came out 78 to 112 days before the results (middle 92), counted from the report dates on Bonava's site.

## The wrong calendar

Bonava's data file of 23 October 2026 holds a calendar with rows named from July to September 2026 on. I took it for the one of July. In fact the numbers were October's, and only the row names were old. The first score showed it: a forecast three times the revenue for July to September 2026. Every number turned out to equal the October file one row further down.

I had compared the two files before the score, row name by row name, and read "different" as proof of two dates. That was careless. The correction removes a quarter after its miss was seen. This is allowed only because the input was false. It helps our formula, and the word stays skip.

## Next: October to December 2026

Results on **4 February 2027** (financial calendar in the October report). The calendar has been out since 22 October 2026, 105 days ahead. No forecast is printed here. With a skip there is no reason to run one. If the owner wants one anyway, it needs:

- the October calendar (saved), revenue per home by country (last printed for 2024) and the order book of September 2025 and 2026 (saved);
- the simplest form, homes due x revenue per home by country, beside year ago x order book growth;
- **a new rival:** the October report itself says in words roughly how many homes should be handed over in the fourth quarter;
- the Excel calendar saved on every results day, because the company overwrites it.

## Sources and terms

- **www.bonava.com:** 33 quarterly reports (January 2016 to December 2019, July 2022 to September 2026), four sets of slides and one press release. Its terms allow copying "strictly for personal use and for non-commercial purposes" if the source is named; the owner ruled this is private use. Source of all figures: Bonava AB.
- **Bonava's Excel files,** saved by the scout earlier the same day: past quarters by country, two calendars.
- **Quartr:** two calls, to look for the missing calendars. It lists only the same documents.
- Tables stay on this computer. Only reported revenue, our forecasts, scores and fingerprints are published.

**Checks:** all 25 first bars with a printed total agree with my reading of the drawing within 1.5 homes. Homes booked agree with the report text in 12 of 12 quarters tried. All 25 revenues agree with the company's later table.

## Not verified

- Past figures by country come from Excel files of 2026. I did not check one by one that each was printed in that form on the forecast day. *Review, 28 December 2026:* sales by country equal the first print in five quarters checked; the group figures of 2022 and early 2023 did not have Norway taken out.
- Order book values for April to September 2018 were first printed in 2019, so the rivals got them slightly early in a few quarters.
- The calendar page of the December 2022 report holds no text. I matched its colours to the legend by eye. The review did the same and agrees.
- The outlook for 2026 (sales up 20 to 25%) is for the other sales figure; I put it on IFRS sales. It touches one counted quarter.

## When things were fixed (28 December 2026, local time, UTC+8)

| Step | Commit | Time |
|---|---|---|
| Rules and scorer | 22d641e | 18:18:07 |
| Rules amended: calendars missing since 2025 | 43064db | 18:21:43 |
| Inputs (message "dry") | f17a559 | 18:26:38 |
| Inputs confirmed, later checks written | ad1739f | 18:33:01 |
| First score | 01a1bf8 | 18:44:01 |
| Correction, second score, later checks | d28493a | 18:44:39 |

## Slips

1. The wrong calendar, above.
2. The inputs were committed by mistake, under the message "dry", five minutes after the last change of the rules instead of ten. They were confirmed unchanged after the full wait.
3. The correction note gives 18:46 as its time. The clock at the commit said 18:44:39; I had guessed.
4. That first inputs commit holds, inside `make_inputs.py`, page positions from which two counts of sold homes could be worked out. They have since been moved to the private folder, but the old version is still in the local history. **To be cleaned before any push** (commit f17a559, line 97).
5. All reports were downloaded before the rules were fixed. Until then I read them with digits masked and looked at five charts to learn their layout. One picture also showed part of a table of homes sold and started in 2016. No revenue was seen.
6. The scorer's side view still says "older calendars for four"; since the correction it is five.
7. The scorer was tried once on random numbers before the score, to see that it runs.

8. Found by the review: Norway was left in the past group figures of 2022 and January to March 2023.

Forecasts of a reported figure, not investment advice.
