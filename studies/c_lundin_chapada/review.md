# Independent review: Lundin Mining, Chapada mine revenue

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: skip. Agreed.

| Rival | Won | Miss, ours v rival | Last 8 |
|---|---|---|---|
| Usual tonnes x this quarter's price (hardest) | 6 of 12 | 22.4 v 13.0 | 2 of 8, 28.9 v 11.9 |
| Company's yearly target x price | 6 of 12 | 22.4 v 15.4 | 3 of 8, 28.9 v 14.0 |
| Same as last quarter | 6 of 12 | 22.4 v 20.4 | 2 of 8, 28.9 v 17.9 |

## 1. Rescoring

All 364 printed values agree with `out_first.txt`. No differences.

**Exactly 12 quarters?** Yes: October to December 2019 and 11 from January 2024. If the 2019 quarter were dropped, 11 would be "too few quarters", which is still not something to build.

## 2. Was it fair to name the hardest rival after scoring?

Yes. The frozen file lists eight rivals and says the hardest is the one with the smallest miss, which can only be known after scoring. The choice also cannot have changed the verdict: our forecast does not beat any of the eight by the 10% that "caution" needs.

## 3. Inputs against the documents

- **Revenue:** all 29 values match the cited pages of Lundin's reports. Later reports repeat the first prints wherever checked.
- **Copper sold and produced:** all found in the reports.
- **Yearly target:** each forecast uses the target in print at the time. For example, July to September 2020 uses 51,000 to 56,000 tonnes, not the cut to 45,000 to 50,000 that came with the results.
- **Dates:** 25 of 29 were found printed inside the report. For the 28 quarters Quartr lists, the call is the next day, or the same day once (October 2021).

## 4. Was everything public on the forecast date?

Yes as far as can be checked. The last report was always out. Two limits are already stated in `results.md`: day 15 is a cautious guess for the trade data, and only today's version of that data exists.

## 5. Order of work

Rules and scorer (01:59:03), inputs (02:10:20), first score (02:10:21), write-up (02:11:38). The reports were downloaded after the rules, except one from 2019, a minute before. No amendment. Nothing frozen was changed.

**Problem:** the raw export files are not in the repository, so `score.py` cannot be run from it alone. The town's monthly rows are now in `review_exports.csv`, and `review.py` can use them.

## 6. Corrections made in results.md

- The usual lead is 19 days, not 20. The check script took the upper of the two middle values.
- "Quarters add up to the full year" is a real test only for 2023 to 2025. Before that the last quarter is itself a difference.
- Added where the monthly export rows are.

## 7. What a reader could get wrong

- Over all 28 quarters our miss (18.6%) is smaller than the hardest rival's (21.1%). That comes only from 2020 to 2023, which do not count.
- The late-shipment explanation is likely but not shown. `results.md` says so.
