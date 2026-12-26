# Independent review: MBM Resources (26 December 2026)

**Agree. Final verdict: build with caution.** Second grade (our weights against our own shorter forms): skip.

The reviewer did not write the test. Everything was scored again with separate code (`review.py`, output in `out_review.txt`). "Miss" is the average miss in percent, over the 35 quarters outside 2020 to 2023 unless stated.

| Hardest rival | Won | Our miss | Its miss | Last 8 | 2024 on |
|---|---|---|---|---|---|
| Without registrations: average of the last four | 24 of 35 | 4.5% | 6.6% | 6 of 8, 2.8% v 6.7% | 7 of 11, 3.0% v 6.0% |
| All cars of every make, same formula | 21 of 35 | 4.5% | 6.4% | 3 of 8, 2.8% v 2.8% | 3 of 11, 3.0% v 2.5% |

No score changed.

## 1. Which rivals decide?

- **The rules point to the first row.** Point 19 judges against forecasts that do not use the signal, and the frozen file says the same. Tan Chong Motor had no whole-market rival.
- **Bermaz Auto's review took the harder reading:** the makers' association prints the market total, so it counts as a free step. I do the same here.
- **Both give caution,** so nothing hangs on the choice.
- **"Adds nothing since 2024" says too much.** The gap is half a point over 11 quarters. Redrawing those quarters at random gives anything from 1.7 points against us to 1.0 for us. Before 2020 the make helped by 2.9 points (range 1.0 to 4.8). Fair wording: "since 2024, knowing the make has shown no gain; too few quarters to say more".
- **It does not change the verdict,** but it belongs at the top. For a live forecast the whole-market count should run beside ours.

## 2. Harder rivals

**Without registrations.** Twenty-two plain forms and five that learn the season or Eid from earlier quarters:

| Rival | Miss | We won | Word |
|---|---|---|---|
| Average of four, half of its latest growth | 6.4% | 23 | caution |
| Learned season and Eid, held back | 6.6% | 23 | caution |
| Last four quarters without tax rush, slump or closure | 7.1% | 23 | caution |
| 2018 holiday up 10%, 2015 slump down 20% (sizes known only later) | 5.9% | 23 | caution |
| Best of 2,324 mixes, picked with hindsight | 6.3% | 23 | caution |

- To bring us down to skip, a rival needs a miss below 5.0% or more than half the wins. None does.
- **The 2022 holiday and its order backlog** (cars registered by 31 March 2023) fall in the years that are not counted. They touch only the averages used for early 2024.

**With all cars.** Letting the forecast learn how strongly revenue follows the market gives 5.6%, and we won 19. That is the hardest honest rival, and still caution. At equal strength (50% to 100%) ours always has the smaller miss over the 35 and never falls to skip.

**With hindsight:** 17 of 4,525 mixes that may use all cars would win half or more (best: average of five with last quarter x all cars, 5.1%, we won 17). As in Tegma's review, a search this wide flatters the rival and does not decide.

## 3. Seen before the rules (committed 15:19:56 UTC)

| Who, when | What | Of the last 8 |
|---|---|---|
| Scout, 23 December | group revenue for July to September 2026, and its growth **beside Perodua's sales growth** | **1** (2 with the quarter before) |
| The same | nine-month 2026 revenue | January to March 2026 only as part of a sum |
| Checker of 24 December | the same nine-month total and the results date | none new |
| Scout N, 26 December | segment and group revenue for April to June 2015, its fall, and own against national Perodua sales | none |
| The same | "some 2016 press figures", quarters not named | none |
| Scout L | nothing on this company | none |
| Tester | direction words for many quarters from 2022; yearly car totals | words only |

The draft named only scout N and the tester. Without all quarters with figures (2015 Q1 and Q2, 2026 Q1 to Q3): 21 of 30, 4.3% against 6.2%, and 4 of the 5 unseen in the last 8. Without 2016 too: 17 of 26. The cap at caution has no effect here.

## 4. Weights

- **Fixed in the rules commit,** before figures were tabled. They have not changed.
- **They matter for the count of wins, not for the word.** In 72 pairs (Volvo 0 to 40, Volkswagen 0 to 8): 17 to 25 wins, miss 4.5% to 5.8%. Volvo 20 and Volkswagen 4 give the smallest miss of all, which is luck or a good guess.
- **Every car at 1 gives 25 of 35, 4.8%.** That and 11 other pairs reach 70%, but none has a win to spare, so the frozen rule would hold them at caution too.
- Two of the 72 fall to skip.

## 5. Rebuild, figures and dates

- **Register:** counted again from the raw files, no difference in 63 quarters.
- **Figures:** all 60 reports on disk were read by a second route. Every first print stands in its own report. For all 41 second, third and fourth quarters from 2013 on, the year's first prints add up exactly to the year-to-date figure in the same report. This includes the five read by eye.
- **Dates:** the date at the foot of the report equals the one used, except January to March 2020 (one day earlier in the report). No counted quarter is affected.
- **Fourth quarters reprinted later:** using the newest print in hand gives 24 of 35, 4.5% against 6.7%.
- **Was the count in print?** The open file was first added on 25 May 2024; 25 of the 35 quarters ended before that. Since then the last month came 2 to 12 days after quarter end. Twice (September 2024, June 2025) it came later than the assumed day 10, still 44 and 48 days before results. On these 10 quarters: 7 won, 3.0% against 6.3%; against all cars 3 of 10.
- For older quarters, free monthly counts by make by day 10 are not proven.

## 6. Fragility

- One to six wins flipped: caution. Seven: skip. Against all cars, one to three: caution. Four: skip.
- Any one quarter removed: 24 times caution, 11 times 70% or more. Against all cars always caution.
- **One more win would not have passed.** The frozen rule asks for a pass that survives one flipped win, so 26 were needed. The draft said 25.
- The 80% version (26 of 35, 4.4%) was found after the score and does not count.

## 7. Private figures in tracked files (nothing removed by me)

| File | What it gives away |
|---|---|
| `make_revenue.py` | exact segment revenue for **11 quarters** (2022 Q3 and Q4, 2023 Q3 to 2025 Q3), in the lists `EYE` and `YAGO` |
| `out_first.txt`, `out_motor_restated.txt` | miss of the four-quarter average by quarter. With one published figure (April to June 2015, in the frozen file and scout N's note) the segment can be rebuilt: within 0.2% from 2018 on, 1% for 2015 to 2017, 5% for 2014 |
| `out_group_first.txt`, `out_group_restated.txt` | the same for group revenue, within 0.15% from 2018 on |
| `frozen_choices.json` | two rounded figures for April to June 2015 |

- Clean: `results.md`, `checks.py`, `out_checks.txt`, `registrations.csv` (open data), `requests_log.csv`, `review.py`, `out_review.txt`. There is no misses file.
- **History:** besides `revenue.csv` (from c555ef6, gone in 120eb63), `make_revenue.py` has held the typed figures since c555ef6. The rewrite must cover it. The columns by quarter in the four score files entered with 2c65788 or 4958ad8.
- Suggested: move the two typed lists and the lines by quarter into data/.

## 8. Corrected in results.md

1. "Adds nothing lately": reworded, with the numbers.
2. "One more win would have met every mark": wrong under the frozen rule.
3. The first posting date of the file, and the posting days.
4. The fall of 20.2% was on the quarter before, not on the year. So the partly seen quarter is January to March 2015, not April to June 2014.
5. What earlier scouts had seen.
6. "The company prints no units": its total cars sold are printed for April to June 2022 and for 2022.
7. Perodua was 34% of all cars in 2014 to 2019, not 40%, and other makes also track revenue since 2024.
8. Typed figures and percentages still in tracked files.
9. Two commits in one minute, and the score 75 seconds after the inputs.

## Remaining doubts

- Whether the make will matter again, or the whole market is enough.
- The company's share of Perodua sales moves, and nothing public shows it early.
- Whether later corrections changed the old counts.

**Access in this review:** one request, the public change log of data.gov.my on GitHub, without looking at GitHub's robots file or terms first. No Quartr calls.

Forecasts of a reported figure, not investment advice.
