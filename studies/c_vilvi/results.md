# Vilvi Group: gross margin from cheese, butter and milk prices

Draft, not yet independently reviewed. Tested 27 December 2026.

## Verdict

**Build with caution** by the rules fixed beforehand. **I would treat it as skip until it is reviewed,** because two sensible rivals that I forgot to name each bring it down to skip.

| Vilvi, 56 quarters (2008 to 2019, 2024 to 2025) | Hardest simple forecast | Our average miss | Its average miss | Won | Last 8 | Result |
|---|---|---|---|---|---|---|
| **1. Verdict score:** rivals may use the prices too | last quarter's margin + the usual season | 3.14 points | 3.91 points | 35 (62%) | 7 | **build with caution** |
| **2. Side score:** rivals without any price | the same one | 3.14 | 3.91 | 35 (62%) | 7 | build with caution |
| *Named only after the score, with prices:* half the plain cheese-to-milk change, milk a month late | | 3.14 | 3.28 | 33 (59%) | 5 | skip |
| *Named only after the score, no price:* half "last quarter + season", half average of last 4 | | 3.14 | 3.52 | 24 (43%) | 5 | skip |

A point is one percentage point of sales. The average margin was 10.6%, so a miss of 3 points is still large: about 2 million euros on a quarter's sales of 72 million.

**Pieno zvaigzdes, same rule, beside it:** skip on both scores. 55 quarters, 29 won, our miss 2.19 points against 2.17 with prices; 25 won, 2.19 against 2.22 without.

## What the two scores mean for you

- **Score 1** asks: is our recipe better than what anyone could do with the same free prices? By the rules fixed beforehand, yes, by a fifth. But once the simple cheese-to-milk rule is also given the one-month delay, almost nothing is left (3.14 against 3.28). So **the recipe is no secret edge.** The useful part is one idea: milk reaches Vilvi's costs about a month late.
- **Score 2** asks: do the prices help at all? Yes, somewhat. If you want an early view of Vilvi's margin, looking at prices beats looking only at past margins by 11% to 20% in average miss. But the best mix of past margins was closer in 32 of 56 quarters. Prices help mainly by avoiding the big misses.
- **Direction:** when the margin moved 4 points or more (30 quarters), we had the direction right 27 times. Most of that is season: on the 26 where the season was known, it alone was right 24 times, and we were right 25 times.

## The words

- **Gross margin:** what is left of each euro of sales after the cost of making the goods.
- **Usual season:** the average step from the same quarter to the next in up to five earlier years.
- **Hardest simple forecast:** the best of 26 easy guesses named beforehand, 9 without prices and 17 with.

## The formula

Start from last quarter's margin and add half of a computed move:

- 70% of cost follows the farm milk price (80% Lithuania, 20% Latvia), taken **one month late**, because about a month of goods sits in stock.
- Selling prices follow EU prices: 50% cheese (Edam and Gouda), 25% butter, 5% whey powder. The other 20%, fresh goods, stay at last quarter's price.
- Only half the move is used. The whole move would swing 6 to 7 points a quarter, more than a dairy's margin can plausibly move. This was decided from prices alone.

How many kilos of milk go into a kilo of cheese cancels out here. Ten kilos is used in one rival.

## How solid it is

- **By period (ours against the season rival):** 2008 to 2009: 6 of 8 won. 2010 to 2015: 12 of 24, and **our miss was larger** (2.67 against 2.56). 2016 to 2019: 10 of 16. 2024 to 2025: 7 of 8.
- **2010 to 2019 alone would be skip** (22 of 40, 9% smaller miss). Without 2008 and 2009: 29 of 48, still caution.
- **Leaving out any one quarter, or losing one more:** still caution. Without our three best quarters: skip.
- **Luck:** the gain is 0.77 points with a standard error of 0.43. That is suggestive, not proof.
- **With 2020 to 2023:** 43 of 72 won, 3.04 against 3.65.
- **Without the first quarter of 2024,** whose sales and operating profit I had seen: 34 of 55, same result.
- **2026, shown apart** (seen by earlier agents, and a canned-milk maker joined the group): 2 of 3 won, 3.79 against 5.19.
- **Shorter versions of our formula (grade B: skip):** not holding fresh goods flat is just as good (3.17; 28 of 56 each). Lithuanian milk only: 3.19. All cost as milk: 3.26. Milk without the delay is worse: 3.73. Without any milk price: 4.68. So milk and its delay do the work; the finer weights do not earn their place.
- **Side versions:** starting from the average of the last four quarters 3.23; share of the move learned from the past 3.23; the whole move 4.11.
- **Worst misses:** April to June 2008 (13.6 points too high, a loss-making quarter), October to December 2008 (12.4 too low; the audit later cut that year's profit heavily), October to December 2017 (9.4 too high, after a butter price spike).

## Lead

The cut-off is one month after the quarter ends. Reports came a median 30 days later (24 to 88, by file date, known for 54 of 56). The formula needs only the first two months' milk price and the quarter's weekly prices, so it should be ready about a week after the quarter ends, some 50 days ahead. That rests on today's timetable. I could not prove when each old price came out.

## Not verified

- **Prices as first printed.** The file is of 23 December 2026. EU averages from 2016 on were worked out again without the UK, and milk prices may have been revised. The quarters of 2024 and 2025, free of the UK change, went well, but there are only eight.
- **First release dates.** The exchange shows file dates; some files were put up again later.
- The sales weights use mixes printed in 2008, 2018 and 2024, so early years use later knowledge of the mix, not of margins.
- The one-month delay rests on stock days of September 2026, not of each year.

## Next live forecast: October to December 2026

Results are due around the end of February 2027. The last price weeks come in early January. With prices to 20 December the formula points to a margin of **about 14%, down from 17.9%**: farm milk rose 17% with the delay, cheese 4%. This is a first look, not a saved forecast, and the group has changed since the test years.

## Data and terms

- **Prices:** European Commission, Milk Market Observatory, licence CC BY 4.0. Quarterly averages are in `prices_q.csv` (our own calculation).
- **Reports:** 79 of Vilvi and 69 of Pieno zvaigzdes from [Nasdaq Baltic](https://www.nasdaqbaltic.com/). 133 files were downloaded for this test, 10 seconds apart, with no refusals; the rest were copies from earlier today. Its terms allow a copy "for personal and non-commercial use only"; the owner ruled this is private use. Reports and the table of figures stay on this computer; `inputs_check.json` holds the fingerprint.
- **Checks:** sales less cost equals gross profit in all 148 quarters. In the 47 second-to-fourth quarters that Vilvi printed on their own, the figure equals the difference between the year-to-date figures (once 3 thousand euros apart). Two misprints in reports (first quarter 2009, third quarter 2016) were corrected from the report's own numbers. First-printed figures are used. 12 quarters were read by hand.
- **Guidance:** the earlier agents found none for gross margin. I did not search again.

## When things were fixed (UTC, 27 December 2026)

| Step | Commit | Time |
|---|---|---|
| Rules, rivals and scorer | 575f563 | 14:08 |
| Inputs, checked | 45362e2 | 14:34 |
| First score, unchanged since | f747989 | 14:36 |

The main formula was worked out again with separate code; no difference (`after_checks.txt`).

## Slips

1. Two rivals that join steps I had named separately were left out of the fixed list. They are in the table above.
2. While looking for the sales split I read Vilvi's sales and operating profit before depreciation for the first quarter of 2024.
3. One quarter of Pieno zvaigzdes (January to March 2009) was dropped by the rule because its report came before the cut-off. Its reports for 2020 to mid 2022 were not fetched.

Forecasts of a reported figure, not investment advice.
