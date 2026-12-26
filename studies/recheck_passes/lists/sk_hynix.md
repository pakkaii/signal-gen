# SK hynix, quarterly revenue: list written before scoring (26 December 2026)

**Main formula.** Korea's chip exports this quarter, in won, times last quarter's ratio of SK hynix's revenue to those exports.

**What is counted.** The source check of 25 December: quarters from 2017 on, without 2020 to 2023 (23 quarters), using only export months that were already out. Up to April to June 2024 that means the first two months: revenue a year ago, times the growth of those two months on the year before, times the change in the ratio since a year ago up to last quarter. From July to September 2024 it means all three months. Recorded: closer in 22 of 23 quarters, average miss KRW 1,223bn against 3,180bn, all of the last 8. The script must reproduce this first, and also the first test's score (30 of 38 quarters, 9.4 against 28.3 points of growth). Misses are averaged in won, as in the source check; misses in percent are printed beside them.

## Shorter forms (grade B)

| | Step taken out | What is left |
|---|---|---|
| B1 | updating the ratio | revenue a year ago times export growth in won |
| B2 | turning dollars into won | the same formula on exports in dollars |
| B3 | both | revenue a year ago times export growth in dollars |
| B4 | the third month | the first two months in every quarter |
| B5 | the second and third months | the first month in every quarter |
| B6 | comparing the two months with a year ago | the two months scaled up to three, times last quarter's ratio |
| B7 | ever updating the ratio | exports times the ratio of October to December 2016, never changed (two months scaled up to three where only two were out) |

"Last quarter's revenue times the change in exports since last quarter" is the main formula written another way, so it is not listed. The main formula with all three months in every quarter uses months that were not out. It is printed for information and is not graded.

## Forecasts without the signal (grade A)

Named in the study: same as a year ago; same as last quarter; last quarter's yearly growth again; last quarter's change again.

| Free step they lack | Given to |
|---|---|
| won-dollar rate (sales are in dollars; the quarter's average rate is known the day after the quarter ends) | all four |
| published chip prices (Bank of Korea export price index in dollars, times the rate; taken as public on the 15th, as the study did). Once with the study's average of DRAM and flash, once with DRAM alone | all four |
| number of days in the quarter | same as a year ago, same as last quarter |
| halfway between a year ago and last quarter (this rival decided Airports of Thailand) | plain, with the rate, and with prices |
| average of the last four quarters | plain, with the rate, and with prices |

The hardest is the one with the smallest average miss over the counted quarters, as in the source check. The grade is worked out against that one. If the main formula fails the bar against any other, that is said.

**Micron, shown apart.** Micron reports about a month earlier. Its growth is free to know, but it is another company's result and not a published price, rate or calendar step, so the rules' list does not cover it. "A year ago times Micron's growth" and "last quarter times Micron's change", both in won, are scored and shown as a separate line. If either would lower grade A, that is put at the top of the findings and left to the owner.

**Not covered.** The company's own guidance on shipments and prices, and contract prices from paid services: nothing on file.

## Numbers already seen before writing this

- The recorded scores above; ridge, peers and other fitted versions in the first test.
- With two of three months, SK hynix won 7 of 8 on the last eight quarters (test log), and the review said the pass "holds with two months of data".
- Exports shifted one month earlier were worse than the main formula for the two chip makers together.
- The code of the source check's variants (two months; Bank of Korea index only), but not its output.
- I had not seen a score for B1, B2, B3, B5 or B7, or for any forecast with the rate or prices added.
