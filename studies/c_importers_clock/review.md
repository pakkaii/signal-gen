# Independent review of the importer's clock (26 December 2026)

**Verdict: agree, skip.** The rebuild gives the tester's numbers exactly, and every fairer reading tried is still a skip. One of them makes the result slightly worse.

## Rebuilt with own code (review.py, out_review.txt)

- **Main forecast:** miss 1.066 points on 74 quarters, against 1.077 for the hardest rival (plain dollar change on the year-ago margin). Closer in 36 of 74.
- All twelve rivals, the side versions, the flat stock ages and the scores per firm match to three decimals.
- **By currency:** 14 of 24 in kronor, 22 of 50 in kroner. Correct. No ties.
- Leaving out any result, year or firm: skip every time. Dollar swings (six and seven), lead days and the learned slope also match.

## The eight quarters left out

- The rule was frozen before the figures and was applied as written.
- **It was not needed for seven of the eight.** Clas Ohlson printed all four year-ago margins on the new layout on 12 June 2025 ([page 14](https://web.quartr.com/m/sources/s70092836507)), before the first forecast day concerned. Kid printed its restated 2016 quarters on 13 February 2017, in time for three.
- Counting those seven, on one accounting basis and for every forecast alike: **ours 1.052, hardest rival 1.026, closer in 38 of 81. Skip.** No firm beats its own rival, also with any one result or year left out.
- The four Clas Ohlson quarters are the friendliest to the idea: every margin rose. But by then the learned share of the dollar effect was zero, so the formula could not use it.
- The idea notes quoted two Clas Ohlson margins without a period. They are one of these left-out quarters and its restated year-ago figure. Without that quarter: 38 of 80, skip.

## Other checks

- **The change to one rival after the inputs:** it lowered that rival's miss from 1.426 to 1.295. It is not the hardest rival either way, so the verdict does not depend on it. The margins had been collected by then, which results.md now says.
- **A stronger plain rival:** halfway between the year-ago margin and the average of the last four misses by 0.964, better than our formula and every side version. Not named beforehand, so it does not decide.
- **The best side version (nothing carried over):** 0.988 on 74 quarters. It drops to 1.052 against 1.026 once the seven quarters count. It proves nothing.
- **Order:** rules committed at 12:54:51, first Kid report of a counted period fetched at 12:54:59. Good proof for Kid. For Clas Ohlson and Europris there is no log of Quartr calls, so the order cannot be proved. Inputs and score are 28 seconds apart.

## Margins and dates against the reports

- **Kid:** 46 reports on disk. All 23 counted margins, and the four left out, match the printed ones. Results dates up to 2020 are signing dates. One stock figure (June 2025) is 833.0 instead of 833.4 million, which changes nothing.
- **Clas Ohlson:** 22 margins checked in five reports, 18 of them counted (April 2016 to October 2019 without a gap, April 2024, April 2025 and October 2026). All match. The older ones were read in the firm's later quarterly overviews. All 48 results dates from March 2015 match Quartr's list.
- **Europris:** ten margins checked in five reports, nine of them counted. All match, and all 47 results dates match.
- **Correction to frozen_amendment.json, point 4 (file left as it is):** the three counted Europris margins "without a printed check" are printed in the key figures of their own reports and equal the worked-out ones.

## Changed in results.md

1. The left-out quarters could have been forecast; score with them added.
2. Origin of the two margins in the idea notes.
3. The stronger plain rival.
4. The lead of the best side version disappears.
5. Kid's remark also lowers the rival's miss to 1.05, below ours.
6. "No firm beat its rival": Europris had the smaller miss but too few wins.
7. When the rival was changed, and what the commit times can and cannot prove.

## What is in git

No quarter-by-quarter table or typed list of margins is tracked. The tester's typed list, scores by quarter and my restated margins are in the ignored data folder. For the owner to decide:

- **frozen_choices.json** holds about ten margins printed by the firms for 2013 to 2015 (Clas Ohlson and Europris through Quartr, Kid from its prospectus), plus cost of goods, currency sensitivities and dollar shares. The shares are also in score.py and review.py.
- **results.md and frozen_amendment.json** give the size of the two restatements. The next forecasts follow from printed margins; the one for Kid equals last year's printed margin.
- **fx.csv** holds monthly averages worked out from the European Central Bank's daily rates. Its reuse terms were not read in this study.
- **kid_links.json and requests_log.csv** hold addresses only.

No personal details or private paths were found.

## Access

18 Quartr calls, one at a time, none refused. No web page was fetched.

## Remaining doubts

- The three firms are nearly one currency story, so 74 quarters is less evidence than it sounds.
- Dollar shares and hedging are ten years old by the end of the test.
