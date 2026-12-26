# Independent review: Tegma (26 December 2026)

**Agree. Final verdict: build with caution.** Second grade (our formula against its own shorter forms): skip.

My own script (review.py, output in out_review.txt) works from the workbook and the central bank files. It gives the same score: closer in 27 of 38, miss 5.65% against 8.51%, 7 of the last 8. The 38 quarters are the frozen ones (27 + 11).

## 1. The hardest simple forecast

- **The diesel weight is fair.** The best weight in hindsight (0.4) gives 8.50%, against 8.51% with the assumed 0.35.
- **I built 26 more without car counts:** last quarter's gap, averages of three, four and six quarters (plain, with season, with prices, with growth), inflation, trends. None alone was harder. The nearest is a tie: the hardest rival averaged with a season-adjusted last quarter (8.51%).
- **Averages of two or three of them (4,060 tried after the score)** reach 7.76%. Ours is then closer in 23 of 38 and in only 2 of the last 8, with a miss 27% smaller. That is still caution. A search this wide flatters the rival.
- **To reach skip,** a rival would need a miss near 6.3%. Nothing came close.
- **Not built:** the official minimum freight tables. They start in 2018 and mostly follow diesel.
- The tester did not name the averages of three and six quarters (point 12 of the brief). They miss by 12% to 18%, so nothing changes.

## 2. The choice of formula

- **Disclosed, but not fully.** The checker's main formula was "last quarter x change in cars". Ours was its second form, "shown only". results.md did not say so. The checker's choice gives 23 of 38, 6.0% against 8.5%: also caution.
- **2017 was wrongly called unseen.** The checker had listed distance for 2017. The clean years are 2013 to 2016: closer in 12 of 15, 5.5% against 9.8%. They hold up.
- **2018 and 2019 are weak, and this was not shown:** closer in 3 of 8, and a larger miss than the simple forecast (4.6% against 4.2%).

## 3. Data

- counts.csv and revenue.csv match their sources with no difference.
- **Division revenue checked in 14 releases:** Q1 2013, Q2 2013, Q4 2014, Q3, Q4 2015, Q1, Q2 2016, Q4 2018, Q3, Q4 2019, Q2, Q3 2024, Q4 2025 and Q3 2026. All match the workbook to the rounding printed.
- **Dates checked against the text of 9 releases:** Q2 2013, Q4 2014, Q3 2015, Q4 2018, Q4 2019, Q2 2024, Q3 2024, Q1 2025 and Q3 2026. All match.
- **Mistake found:** the company's file for Q3 2019 is a reissue of 31 March 2020. The original on Quartr, 7 November 2019, prints the same 299.8 million.
- **2012:** the Q1 2013 release prints the restated Q1 2012 base (238.3 against 270.3 first printed). Using the restated year is right. With the old prints: 26 of 38, caution. Leaving out every quarter that uses a 2012 figure: 24 of 34, 5.7% against 8.2%.

## 4. Timing

- **December counts were out in time.** The makers' January letters were made on 6 January 2014, 4 January 2017, 7 January 2019 and 7 January 2020. The forecast date is 20 January.
- March, June and September before 2024 were not opened. The letters are monthly, so the same rhythm is likely, but it is not proven.
- **Later changes are small.** December exports moved by +7% (2013), -6% (2016) and 0% (2018, 2019), at most 0.5% of the quarter's count. A count 1% too low or too high every time leaves 27 of 38.
- **With only the first two months:** 24 of 38, 6.1% against 8.5%, 5 of the last 8. Caution, about a month earlier.

## 5. How fragile

| Change | Closer | Word |
|---|---|---|
| As scored | 27 of 38 | worth building, held at caution |
| One win flipped | 26 of 38 | caution |
| Two wins flipped | 25 of 38 | caution |
| Nine wins flipped | 18 of 38 | skip |
| Any one quarter removed | at least 70.3% | uncapped word unchanged |
| Any two removed | | caution in 351 of 703 pairs, never skip |
| The 19 on Quartr | 12 of 19 | caution |
| The same, three wins flipped | 9 of 19 | skip |

## 6. Wording

- The second grade's skip stood in its own section, not beside the verdict. I moved it up.
- No personal details, private paths or company tables in git.

## Corrections made in results.md

Second grade beside the verdict; the origin of the formula and the clean years; the 2018 and 2019 row; proof of the December dates; changes in December exports; the Q3 2019 reissue. No score changed.

## Remaining doubts

- The live quarter: revenue bought with Transcopa and ABC Cargas is not in the car count.
- The formula misses most when exports or Tegma's market share move (Q1 2025, 20% too high).

## Slips in this review

- I used the makers' www address without asking it for a robots file, as the tester had. Only the address without www had answered (404).
- Five web files and three Quartr calls. The Quartr calls were logged afterwards.

Forecasts of a reported figure, not investment advice.
