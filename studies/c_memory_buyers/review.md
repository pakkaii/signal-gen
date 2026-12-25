# Review of the memory buyers test (26 December 2026)

**Agree: skip.** My own script (`review.py`, output in `out_review.txt`) gives the same score for Lenovo: 54 quarters, our miss 0.771 against 0.769 points for last quarter, 6 won, 3 of the last 8. HP (23 quarters, 0.827 against 0.768, 11 won) and Xiaomi (14 quarters, 1.479 against 1.432, 6 won) also match. Skip holds with any single Lenovo quarter left out.

## The slope and the ties
- The floor at zero was fixed in the rules commit (4c3cc8b), in the formula text and in `score.py`. The rules also say a tie is not a win. The slope was zero in 44 of 54 quarters.
- With the slope left free no quarter ties: 0.792 against 0.769, 28 won. Skip.
- After large memory moves (average rise or fall of 10% or more, 14 quarters): 0.831 against 0.825 with the floor, 0.899 against 0.825 without. Skip. Cut-offs of 5% and 7.5% also give skip; from 15% only 3 quarters are left.
- After those large rises the margin fell in 3 of 6 cases. A coin toss does as well.
- Even the best slope picked with hindsight on the counted quarters is zero. No fitting rule for this formula could have passed.

## Lenovo's margins against documents
- I read 20 quarters: 15 in their own first announcement (5 of those only as search extracts of page 1), 5 in the comparison column a year later. All agree within 0.005 points. Revenue for December 2017 is 12,938 in the table and 12,939 in print.
- Quarters also add up to the printed nine-month, half-year or full-year totals in 14 checks between 2010 and 2026.
- **Restated values:** the table holds first prints. December 2009, June 2012 and December 2012 were reprinted a year later at 11.15%, 13.06% and 12.71%. The table has the first figures: 11.09%, 11.97% and 11.77%.
- **A break the test missed.** From the June 2013 results on, Lenovo moved some costs from cost of sales to administration. That lifts the margin by about one point, so part of the June 2013 jump (12.30% to 13.56%) is accounting. Without that quarter: 0.762 against 0.760, 6 won. With all earlier quarters raised by 0.94 points: 0.754 against 0.752. Skip both times.
- March 2010 is the year less nine months. The nine months were later reprinted, and I did not check which version the year used. The effect is about 0.03 points.
- For September 2026 the link in `margins.csv` opens the later interim report, not the announcement of 19 November. The figures are the same. Other September links may do this too.
- For September 2008 the table's sales, cost and profit disagree by US$0.6 million. I did not find the page. The effect is about 0.01 points.

## Bank of Japan index
- **Terms:** "The information included in this site may be copied or reproduced with the exceptions below", with the Bank "explicitly credited". The first exception is copying "for commercial purposes". Contents "may not be altered or erased without the prior permission of the Bank". The notice for its data service asks for a message and a credit line only if a service is released, and bans excessive use. `results.md` does not mention that second notice.
- **Not in git:** `data/` is ignored and no commit holds the table. However, `out_first.txt` prints the average quarterly change of the index for each quarter (column x), to one decimal. That is derived, but close to a table. The main session should decide before pushing.
- **Today's values against print:** each new month may change in the next three months, again each September (back to January of the year before), and at other times if needed. The forecast uses months one to six back, so the newest were still open to change. No first prints of the memory item exist, so the size of the changes is unknown. The nearest evidence is the wider electronics group: 0.55 points a month on average, and in 2026 all four first prints checked were too low. Shifting the newest price changes by 5% or 10% either way gives skip.
- **Base year:** for June 2012 the rules use a base that was not out on the forecast day. Using the base of three months earlier gives 0.772 and 6 won.

## The hint at HP and Xiaomi
`results.md` puts it under "Later looks (cannot change the verdict)" and says it was seen after the score and not tested as a forecast. That is enough. I tried it as a real forecast, for information only: HP 0.728 against 0.768 with 14 of 23 won (skip), Xiaomi 1.927 against 1.432 (skip), Lenovo much worse.

## Order of work
Commit times cannot prove it. What else the folder shows:
- **Supports it:** the frozen `score.py`, run on the final margins, gives the same output as `out_first.txt` except the added company-number lines. The saved company figures are all dated after the rules commit. Nothing was gained: every version loses.
- **Weakens it:** Lenovo's whole table was saved 14 seconds after the rules commit, so the call was made at once or earlier. The amendment, the scorer's edit, the margins and the first score fall within four seconds, so they came from one command or two back to back. Notes in `make_margins.py` show the margins had been worked through before that. File times can also be changed.
- The order is plausible but unproven. For a skip this matters little.

## Harder rivals nobody named
| Rival for Lenovo | Miss | We won |
|---|---|---|
| Halfway between last quarter and the average of the last four | 0.727 | 21 of 54 |
| Smoothed average (half weight on the newest) | 0.747 | 23 |
| Last quarter plus the usual change at this season | 0.755 | 23 |

I chose these after the score, so they only make the skip firmer. For Xiaomi the first two also beat the named rivals (1.337 and 1.335 against 1.432). For HP none does.

## Mistakes fixed in results.md
1. The "last 8" rows showed the rival that is hardest over all quarters. HP's 1.180 with 6 won looked like a strong result. The hardest in those eight is 0.698, with 4 won. Lenovo's 0.661 is now 0.651.
2. The June 2013 accounting change is now mentioned.
3. The harder rival (0.727) is now mentioned.

## Remaining doubts
- HP's 33 single quarters were rebuilt from the saved filing data and agree. Its August to October quarters were not rebuilt separately. For Xiaomi, 19 quarters agree with saved report passages; I opened no Xiaomi document.
- I made 14 Quartr calls, one at a time, and no web fetches. Nothing was refused.
