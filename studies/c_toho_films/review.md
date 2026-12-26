# Review: Toho's monthly film takings

*27 December 2026. The reviewer had no part in the test. Numbers are in `out_review.txt`, made by `review.py`, which does not use `score.py`.*

## Verdict: agree, build with caution

The rebuilt score is the same: 47 of 81 months, average miss 19.2% against 28.2%, 4 of the last 8. All 31 rivals made without the rankings give the same misses. Against the best shorter form it is a skip (28 of 81, 19.2% against 15.8%).

**The margin on wins is thin.** Caution needs 41 wins, and the hardest fair blend leaves 44.

## 1. Harder rivals

| Rival, made without the weekend yen | Its miss | Our wins | Word |
|---|---|---|---|
| Hardest named | 28.2 | 47 | caution |
| Hardest half-and-half mix of two named rivals (465 tried) | 26.7 | 44 | caution |
| Best new one: release calendar added to the hardest named | 27.2 | 45 | caution |
| Hardest mix of any two, named or new (1,485 tried) | 25.8 | 44 | caution |

- No mix of two named rivals turns the verdict to skip. The fewest wins against any of them is 42.
- Four of the 1,485 mixes with new rivals would (38 wins at worst). They were built after the results and are not the hardest by average miss, so they do not count. They show how close it is.
- The tester's release calendar uses titles that reached the top ten. That knows more than a printed calendar, because flops are missing. No printed release calendar was collected. Mine use the same titles, so they are a stand-in too.
- The averages of the last three, four and six months were not named, though the brief asks for them. They miss by 63% to 65%.

## 2. The repaired page reader

**This is the main finding. The repair decides the verdict, and results.md did not say so.**

| Reader | Miss | Our wins | Word |
|---|---|---|---|
| As first frozen | 39.1 | 37 | skip |
| Only the 14 errors plain from their size put right | 19.3 | 45 | caution |
| As used | 19.2 | 47 | caution |

- The repair changed 32 of the 4,650 rows. I read the page text behind them. Of the 14 plain errors, eleven were whole-run totals taken as one weekend, two were head counts taken as yen, and one is a misprint on the page itself.
- Putting back any single old amount gives caution in 30 cases and skip in two.
- A few removals go too far. Three films of other distributors lost a real weekend amount because the page is misprinted or lacks the usual word. This is a small loss.
- **Could it have used the results?** Git cannot rule it out. Of Toho's notices, 34 were on this computer before the rules were committed (18 of them for counted months; opened with amounts masked, by the tester's account), and all by 15:14 UTC. The repaired reader was committed at 16:26, together with the inputs and two minutes before the score. The changes themselves can all be justified from the page text, and the plain errors alone give the same word. I found no sign of tuning.
- `frozen_amendment.json` leaves out some changes. They are listed in results.md.

## 3. Timing

- The newest page used was posted 7 to 11 days before the notice. At most three days of a month came after that page's Sunday.
- The date printed on all 465 pages agrees with the address and the table. Later edits to a page cannot be excluded.
- Running totals are not used as a signal, only to throw out misprints on the same page. No year-end list is used.

## 4. Matching films to Toho

The title list does use later comments and notices. Seven titles are Toho's only through a notice. Allowing only distributors named in comments already posted, and no notice at all, gives 45 of 81 and 19.4%: still caution. The leak is small, and who distributes a film is public before it opens.

## 5. Toho's figure

- I read all 165 notices again with other code, and every amount agrees. Two months come from a later notice, one of them counted (February 2018). No counted month is missing.
- From the February 2026 notice the figure covers Japanese films only. Before that it covered every film the department handled. No ranked Toho title since then is foreign.

## 6. Months seen beforehand

Ten, none among the last eight. Without them: 40 of 71, 19.8% against 27.3%, caution. The tester had also seen the sum for January to August 2025, which touches five more months.

## 7. 2020 to 2023

None of these months is counted. The takings and pages of 2023 feed the ratio for 2024, which the rules allow. Some rivals average over the pandemic years. Versions without them were named and are in the mixes above.

## 8. The Friday-to-Thursday version

It is real, not a leak. It reads the same pages with the same cut-off, and films open on Friday. It gives 57 of 81 and 14.3%, and still 57 with the strict title list. It has no spare win: against the hardest mix of named rivals the tester counts 52, which is caution.

It is fair to fix it now for new months, in a dated commit before 13 January 2027. **December 2026** is the first month whose figure nobody has seen, but some of its pages were already read. **January 2027** is the first month with both pages and figure unseen.

## 9. Private figures

I searched every commit of the folder. No committed line shows a figure by period, a signed miss, or an average that rebuilds one. The month-by-month file is in `data/`, which git ignores. The three December 2026 forecasts (`out_checks.txt` and results.md) are the study's own and do not give away a takings figure.

## Doubts left

- For about six in ten weekly entries of a Toho film the value is guessed from the rank.
- Distribution is about 12% of Toho's revenue.
