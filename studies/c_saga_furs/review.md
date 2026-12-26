# Independent review: Saga Furs auctions

*26 December 2026. Numbers from `review.py`, printed in `out_review.txt`.*

## Verdict

**Disagree, narrowly: skip.** The score is worked out correctly and gives "build with caution" against the 13 rivals named beforehand. But a harder forecast that ignores the auctions was left out. Against it the formula wins 8 of 17, and the bar asks for half.

- **What was missing.** Two named rivals each take one free step. A5 averages the last two years; A6 uses a quarter the company has already reported. Nobody combined them. For the two 2014 half-years, A5 also had only one year to average, although older quarters were in print by October 2013.
- **With both steps:** the rival's miss falls from 15.3% to **11.8%**, so it is the hardest by the study's own rule. Ours stays 5.7%. **8 of 17, last 8: 5. Skip.**
- **What flips:** May to October 2014. Reported 23.49; the rival says 23.25, ours 23.01. The quarter it needs was printed at 12:20 on 22 September 2014, five hours before the closing notice.

**Doubts about my own finding.** I built this rival after seeing the scores. Its second year uses September to November 2012 in place of August to October, because the company never printed the latter. Without that second year the rival misses by 12.4% and we win 9 of 17. Skip is as thin as caution was: dropping any one of our nine losses brings caution back.

The auctions do carry information. On the 17 half-years our miss is less than half the rival's, even against the harder one. What fails is winning half the time.

## May to October 2024, to the last digit

Both forecasts are above the reported 26.8, so the lower one wins.

| Inputs | Ours | Two-year average | |
|---|---|---|---|
| As in the study | 28.1490 | 28.1500 | win by 0.001 |
| Turnover in thousands (26,762 and 29,510) | 28.1091 | 28.1360 | win by 0.027 |
| Also year-ago auctions as printed in January 2024 (201.917 million euros; 8.081 million pelts) | 28.2333 | 28.1360 | **loss by 0.097** |
| Also year-ago stock sales (202.9; 8.1) | 28.1289 | 28.1360 | win by 0.007 |
| Hindsight: this half's own table too | 28.1762 | 28.1360 | **loss by 0.040** |

Moving every input at random inside its rounding gives a win in 63% of draws. It is a tie. Under the frozen rule (figures from the notices) it stays a win. The study's year-ago pelts, 8.190 million, are its own sum; the company printed 8.081 million.

**The bar:** 9 of 17 is 52.9%, at least half. 8 of 17 is 47.1%, not half. A tie counts as a loss.

## Rebuild and sources

- All 13 grade A rivals, every win count, the misses and the lead (86 to 139 days, mean 111) match `out_first.txt`. I did not rebuild grade B in full.
- All 27 turnover figures match the saved reports. The fee shares match for every year except 2020/21, which I did not open; no counted half-year uses it.
- All 55 notice dates match the page stamp and the date in the text.
- The study's value totals are 1.9% off the later reports on average, its pelt counts 3.7%. With the printed year-ago figures: still 9 of 17 (2024 is lost, November 2023 to April 2024 is won). With hindsight figures for both halves: 10.
- An online sale of December 2024 (4.1 million euros) is missing from `sales.csv`. No notice of it is in the newsroom list, so the frozen rule leaves it out. That half stays a win.

## The 17 half-years

The rule goes by the day the half ends, and was frozen. It is applied correctly and nothing is wrongly left out. October 2019, reported in January 2020, counts; October 2023, reported in January 2024, does not. By report date it would be 10 of 17, by "whole half outside 2020 to 2023" 9 of 16: both caution.

## Half the miss, but only half the wins

- In our 9 wins we miss by 5.7% and the average by 26.7%. In our 8 losses it is 5.8% and 2.4%.
- Turnover is steady in most half-years, so an average is hard to beat. When prices jump it fails badly: 62%, 58% and 34% are its three worst.
- Choosing the hardest by average miss follows the frozen rule. It is the smallest miss of the 13 and also the one we beat least often.
- Without its two worst half-years: 7 of 15, 6.4% against 9.4%, skip. This is after the fact.

## Other rivals

- **Company words:** "clearly better" or "clearly worse" was mostly about profit. Read as 10, 20 or 30% it misses by 15.3 to 18.2%.
- **Supply plan:** January bulletins say how many pelts will be offered (10.5 million for 2023/24, about 9.95 million for 2024/25). Using them gives 16.8%.
- Three-, four- and five-year averages: 16.3 to 18.1%.
- **Not scored:** pelt prices from the Copenhagen auctions, held weeks before Saga's. A published price is a free step under our rules, so this could be harder still. We have no inputs.

## Timing

- Rules, inputs and first score are separate commits in the right order, but close together: two minutes, then 25 seconds. The reports were already saved before the freeze. That they were unread rests on the tester's word.
- **Dates before October 2022 are not proven by the site.** Page numbers of the 42 older notices run backwards in time in one block, so they were loaded together, probably in autumn 2022. For the date we have the exchange-release date and clock time in each text, always one hour from the page stamp. Later reports print the same values. This is good evidence, not proof. No outside copy was checked.

## Access and files

- **news.cision.com:** robots file open. Its policy and "about" pages do not limit readers, and Cision's legal index lists no terms for them. Its privacy and copyright pages were not opened.
- **mb.cision.com:** one request, for the robots file, refused. Nothing from it was used.
- **www.sagafurs.com:** three requests. No figure in the tables comes from it; every source link is Cision or Quartr.
- **Tables in git:** `sales.csv`, `revenue.csv`, `quarters.csv` and `shares.csv` can stay. They hold single facts from the company's own releases, each with its link, and no terms we found forbid it. Five pairs of fee shares were read in Quartr, which is licensed for internal research. If the owner wants to be strict, those five rows are the ones to keep local.
- No personal details or private paths found.

## Live forecast

**47.5 million euros reproduced** (47.48) for May to October 2026, due 26 January 2027. The simplest version, half the growth in sales value with no fee shares, says **43.7**. Value with the buyers' share only says 46.1. Scaled by the last overshoot: 40.3. With a verdict of skip, this is something to watch, not a forecast to rely on.

## Corrected in results.md

"The company never gave a number for turnover in advance" was wrong. On 5 January 2024 it said turnover for 2022/23 was a little over 46 million euros, three weeks before the report. That came after our forecast date and in a half-year that does not count, so no score changes.

Used: 5 Quartr calls, 2 requests to www.cision.com, 2 web searches (nothing taken from them).
