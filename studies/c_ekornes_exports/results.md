# Ekornes (Norway, Stressless chairs): quarterly Stressless revenue from Norway's exports of upholstered seats

Tested on 2 January 2027. Independently reviewed the same evening (`review.md`): the skip stands. Three descriptions were corrected, marked below; no score in the tables changed.

## Verdict: skip

Norway's monthly export figures for upholstered seats do not help to forecast Stressless revenue. They missed by about 10%. Simply repeating the quarter of a year ago missed by 9.5%. The hardest simple forecast, built on the company's own order book, missed by about half as much as we did.

| | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Quarters counted | 17 | 17 |
| Our average miss | 10.2% | 10.2% |
| Hardest simple forecast | 5.6% | 5.2% |
| Quarters won | 4 of 17 | 4 of 17 |
| Last 8 won | 2 | 2 |
| Word | **skip** | **skip** |

**Without anything from the order book or order intake** the result is the same as in the next line: skip, 7 of 17 won, 10.2% against 6.6% on both measures. With past revenue only, it is 6 of 17 and 10.2% against 8.8% and 8.6%, also skip. *(Added on 2 January 2027, review.)*

**Without the "half order book" guess** the word is still skip on both measures: the hardest guess then misses by 6.6%, and we won 7 of 17 (3 of the last 8). This view is shown because the scout picked the half after seeing figures of 2024 to 2026. The verdict counts it.

## The words

- **Stressless:** the recliner brand of Ekornes, about three quarters of its sales.
- **Order book:** orders taken but not yet delivered. The company prints its size with each report.
- **Seat exports:** the kroner value of upholstered seats leaving Norway, from customs forms, published about the 15th of the next month.
- **Hardest simple forecast:** the best of 541 easy guesses fixed beforehand. None uses seat exports of the quarter being forecast.

## The formula

Stressless revenue a year ago x growth in three months' seat exports. Nothing is fitted.

**The hardest guess** is the average of two mixes. Each mix takes half the average of the last two quarters and half a year-ago figure moved by the latest trend. The result is then moved by half the growth in the order book.

*Corrected on 2 January 2027 (review):* two parts of this were described wrongly.

- The order book at the start of the quarter is compared with the order books of the same quarters the guess is built from, not simply with a year ago.
- One of the two mixes uses a seasonal step that the code does not work out in the usual way: it compares each year-ago quarter with a quarter three later instead of the one just before. With the usual step the hardest guess misses by 5.8% and 5.4% (instead of 5.6% and 5.2%), and we win 5 of 17. Still skip on both measures.

## Why it fails

- **Seat exports are only loosely tied to the revenue.** Stressless revenue was between 1.5 and 3.5 times the seat exports, depending on the quarter. From one year to the next that ratio moved by 13% on average (all quarters since 2015). The revenue we try to forecast moved by only 9% (counted quarters).
- **Likely reasons, not measured:** goods are on the road at quarter ends; they go to the company's own sales offices at inside prices; other Norwegian makers use the same codes; some Stressless goods are made abroad; sales inside Norway are missed.
- **It works only when everything moves a lot.** In 2020 to 2023, growth in exports and in revenue went closely together (correlation 0.93, where 1 is perfect). There we won 10 of 16 quarters, with a miss of 9.4% against 12.4%. Those years do not count under our rules. In the counted quarters the correlation was 0.43.

## How solid it is

- **Leaving out any one quarter** changes nothing: 3 or 4 wins of 16, and our miss stays at least 1.6 times the hardest guess's.
- **Before 2020** we won 2 of 8; **from 2024**, 2 of 9.
- **Against plain guesses** (share of the quarter itself):

| Guess | Its miss | Ours won |
|---|---|---|
| Last quarter | 12.7% | 12 of 17 |
| Year ago | 9.5% | 7 of 17 |
| Half last quarter, half year ago | 9.1% | 8 of 17 |
| Year ago x order book | 15.2% | 9 of 17 |
| Year ago x half the order book | 8.6% | 6 of 17 |
| Year ago x turnover of Norway's furniture industry | 14.5% | 9 of 17 |

- **Picking the best of 541 guesses on 17 quarters is a severe test.** But judged by each single guess in turn, 428 of 540 also give skip, 98 caution and 14 worth building. Against a guess picked each time by its past record, we won 6 of 13 and missed by more (12.1% against 10.9%).
- **With five more quarters** that were set apart (three with April and May exports only, two without a report of their own) it gets worse: 4 of 22 won.

## Against shorter or other forms of our own formula

None reaches more than skip against the hardest guess. The best were half our formula and half the half-order-book rule (7.6%), and a version on the ratio of the last four quarters (8.3%). Moving the export window one month earlier, to allow for goods on the road, did not help (10.7%). Number of seats instead of money was worse (13.4%).

**Does adding exports to the order-book rule help?** Not enough. Half our formula and half the plain rule (year ago x half the order book) misses by 7.6% against 8.6% for the plain rule alone, but wins only 8 of 17: skip. *(Added on 2 January 2027, review.)*

## Timing

- **Forecast day:** the 16th of the month after the quarter. Release days seen for 2024 to 2026 were the 11th to the 17th. For earlier years this is the usual timetable, not proof.
- **Lead:** 8 to 103 days, 18 in the middle, counted to the day on the report.
- **Revisions:** we used today's customs figures. For all furniture exports the final figure differed from the first by 0.3% on average and by 7% at most (108 months). The seat codes alone could not be checked.

## Which quarters count

- **17 counted:** six in 2016 and 2017, one in 2018, one in 2019, four each in 2024 and 2025, one in 2026 (`count.md`).
- April to June of 2016 to 2018 are out because results came before the June trade figures.
- Stressless has been printed as a line since the report for January to March 2015.

## What had been seen beforehand

- **Company side:** the scout had seen most quarters from late 2015 to 2017 and from 2023 on. I had seen Stressless revenue for 2023 to September 2026, the order book from 2024, and how far seven simple guesses had missed.
- **Export side:** no value, by the scout or by me, before the rules were committed. So no cap was put on the verdict.

## Changes and slips

1. **Rule changed before any export value was read** (`frozen_amendment.json`). The company restated its 2015 figures in 2016. The first rule would have dropped two quarters for that. Now the restated figure is used once it was in print. Scored as first frozen: 15 quarters, 2 won, also skip.
2. I opened a small script in the scout's folder that printed revenue and order figures for 2023 to 2026. That was not asked for. It is declared in the rules.
3. Inputs were committed five and a half minutes after the rules, and three minutes after the change to them. The first score was run one minute after the inputs.
4. In its early reports the company also said how its order book stood one month into the next quarter. That was not named as a guess. It touches one counted quarter. *Corrected on 2 January 2027 (review):* this was said in words only, without a size, and in all four reports for 2015. So no guess could be built from it.
5. Sixteen reports for 2011 to 2014 were downloaded and only used to see where the Stressless line begins.
6. The order book at the end of 2025 comes from rounded percentages in the yearly report.

## Next quarter

No forecast for October to December 2026 was worked out, and no export figure after September 2026 was fetched by this test.

## Sources and terms

- **ekornes.com:** reports from the company's own list. The robots file was read first and its barred folders were not touched. No rule on copying was found; the owner ruled on 2 January 2027 that private downloads are allowed. Reports and figures stay on this computer.
- **Statistics Norway:** tables 11008, 08806, 08864, 07096, 07095 and 12308, open licence (CC BY 4.0). Its data host has no robots file; the address returns an ordinary web page.
- **European Central Bank:** exchange rates, file already on disk.
- No site refused a request. Quartr was not used.

## When things were fixed (UTC, 2 January 2027)

| Step | Commit | Time |
|---|---|---|
| Count of quarters | ade2301 | 12:41 |
| Rules, easy guesses, scorer | 431936f | 12:43 |
| Change to the rules | a8f481b | 12:46 |
| Inputs | d91f77f | 12:49 |
| First score | c0ac313 | 12:50 |

The first three commits got new numbers between 12:46 and 12:49, when someone else's work rewrote the local history. Their contents for this folder are the same (compared). The numbers above are the present ones.

One main formula was tried, with twelve other forms shown beside it. A second calculation straight from the saved files gave the same 17 forecasts (`out_after.txt`).

Forecasts of a reported figure, not investment advice.
