# Independent review: Kinross, Paracatu mine sales

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: skip. Agreed.

| Rival | Won | Miss, ours v rival | Last 8 |
|---|---|---|---|
| Last quarter's output x new price (hardest) | 8 of 19 | 5.8 v 10.3 | 3 of 8, 4.7 v 6.4 |
| Last quarter's ounces sold x new price | 12 of 19 | 5.8 v 10.9 | 5 of 8 |
| Yearly target x price (2024 on only) | 5 of 11 | 5.4 v 3.5 | |

**The reason is the 8 wins of 19.** "Caution" needs 10. The rule about losing to the yearly target is not what makes it a skip; it would only matter if ounces sold were the rival.

## 1. Rescoring

All 35 quarters and all average misses agree with `out_first.txt`. No differences.

**Is 19 right?** Yes: eight quarters in 2018 and 2019, and 11 from January 2024 to September 2026.

## 2. Inputs against the documents

- **Sales:** 10 quarters read in Kinross's reports, including large misses (October to December 2018, January to March 2026) and the quarter after the drought stop (January to March 2018). All match. No later restatement was seen in the year-ago columns read.
- **Yearly target for Brazil:** 580,000 ounces (2023), 510,000 (2024), 585,000 (2025) and 600,000 (2026) are all as printed. The releases read from early 2017 and 2018 gave targets by region only, so no such rival exists for 2018 and 2019.
- **Dates:** every release date is in Kinross's own list of releases. Quartr puts the calls on the next morning.
- **Exports:** all 143 months match the raw files.

## 3. Was everything public on the forecast date?

Yes, with two limits, both small or already stated.

- Only today's version of the export data exists, so later corrections may be inside it. This is stated in `results.md`.
- Ounces for July to September 2023 come from the year-ago column of the 2024 release, but are entered with the 2023 date. The hardest rival could only be touched in October to December 2023, which does not count.

## 4. Order of work

Rules and scorer (02:01:22), inputs (02:03:47), first score (same second, a separate commit), write-up (02:05:05). None of the frozen files, inputs or first score was changed afterwards. There was no amendment.

Only two minutes separate the rules from a table typed from 35 documents. Git cannot prove that no figure was seen earlier. The frozen file says what had been seen. As the result is a skip, this does not matter for the verdict.

**The target rule** is in the frozen file: the target must also be beaten, or the verdict drops one step. It was not added later.

## 5. Could it deserve better than skip?

No. Two side versions would reach "caution" against the hardest rival: last quarter's ratio (11 of 19, 8.2 v 10.3) and exports half a month later (10 of 19, 6.3 v 10.3). Side versions may not decide. Both also lose to the yearly target from 2024 on (7.9 and 6.0 v 3.5), so the frozen rule would take them down to skip as well.

## 6. Corrections made in results.md

- The short answer now says that 8 wins also fail "caution", not only a pass.
- The text on other versions now says that two of them would reach "caution" and why that changes nothing.
- The next results date was given as 18 February 2027. That is the call; the results are likely the evening before.

## 7. What a reader could get wrong

- 5.8% against 10.3% looks like a win. Much of the gap comes from one quarter, January to March 2018.
- In normal quarters the simple forecast is better.
