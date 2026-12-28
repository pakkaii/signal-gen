# Independent review: IDACORP hydropower (28 December 2026)

**Agreed: build with caution.** It is narrow.

1. **Rebuilt with own code.** 13 of 19 won, 6 of the last 8. Misses 7.4% against 11.1%, and 6.6% against 10.9%. All 35 quarters match the first output. 52 of the 64 rivals were rebuilt; the hardest is the same.
2. **Turbine limit.** 30,000 is printed for Hells Canyon Dam on the archive's page, opened before the rules were committed. From 17,500 to 37,500 the word is "caution" or better; at 15,000 and 40,000 it is "skip". About 21,600 to 25,000 gives "worth building", but that is hindsight and does not count.
3. **Luck.** One win fewer: still caution. Four fewer: skip. A coin wins 13 or more about 8% of the time.
4. **Rivals.** 30 added. The hardest averages the official forecast, the middle of the company's range and last growth: 10.3% / 10.0%. We win 10 of 19, so the word holds by one win.
5. **Official forecast.** Free of our signal: each table is issued on the 2nd day of the quarter (first grade). The table issued after the quarter does hold the river's flow (second grade). It does worse than our rule.
6. **The slip.** The formula was committed in the idea list at 21:32, before the trial; the limit page was saved at 21:56. Lower limits score better, so nothing suggests peeking. The test counts as fixed in advance, but most company figures were known.
7. **Dates.** All 19 leads are right: 27 to 31 days, 48 to 50 for fourth quarters. That the archive was always one day behind is assumed.
8. **Figures.** Seven report pages opened: 14 quarters match, four of them fourth quarters by subtraction. Flow of five quarters matches the raw files.
9. **Order.** Rules, inputs, score: right. All 48 fingerprints match. The scorer's one change, before any score, only mends the reading of columns.

**Mistakes, noted in results.md:** the official forecast for July to September covers August and September only; early 2017 figures come from later reports.

**Before publishing,** remove lines that give the archive's flow change by quarter:
- `out_first.txt` lines 43 to 79, from commit 4450b03 on (first output, not touched);
- `results.md` lines 56 to 64 in commit 4b231f0 (newest version cleaned).

Nothing else was found.

**Live forecast:** cheap, but one autumn quarter says little. It needs flows to 31 December, saved on 2 January 2027, with the lower limits fixed beside the rule first.
