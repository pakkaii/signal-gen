# Independent review: Yankuang Energy, quarterly coal sales income

*2 January 2027. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and Quartr was not used.*

## Verdict: build with caution. I agree with the tester's word.

Our forecast misses by about half as much as the best easy guess, but it is closer in only 18 of 26 quarters (69%). A pass needs 70%, and still 70% if one win turns into a loss. That takes 20 wins, so the test is **two wins short of a pass, not one**: 19 would still be caution.

| 26 counted quarters | Our miss | Hardest easy guess | Closer | Last 8 | Word |
|---|---|---|---|---|---|
| Share of the quarter itself | 5.5% | 10.8% | 18 of 26 | 7 | **caution** |
| Share of the average quarter | 5.6% | 8.9% | 18 of 26 | 7 | **caution** |

The hardest guess is the same on both measures: the average of the last two and the last four quarters' income, each moved to today's coal prices.

## 1. Score rebuilt

- My own code gives the same 26 quarters, the same 495 named guesses and the same hardest one. The largest gap to the tester's figures is 0.5 million yuan, which is rounding.
- First and third quarters: 6 of 12 (caution on the first measure, skip on the second). Second and fourth: 12 of 14.
- Without the quarters the scouts had seen: 11 of 17, caution on both measures.
- Against each of the 495 guesses alone, we never win fewer than 14 of 26, and the word is never skip.

## 2. The rule for bought mines, changed after the freeze

| Wording | Counted | Share of the quarter | Share of the average quarter | Word |
|---|---|---|---|---|
| New, as scored | 26 | 18 won, 5.5% v 10.8% | 18 won, 5.6% v 8.9% | caution |
| **First wording, whole text** | 23 | **17 won (74%)**, 5.2% v 10.9% | **15 won (65%)**, 5.0% v 9.3% | caution |

- **Mistake found.** `results.md` gave 15 of 23 and 5.4% v 10.7% for the first wording. That line only dropped three quarters. The first wording also changes the starting price of the quarter after each of them. The scorer as first committed gives my figures when run on today's inputs. Corrected; the word stays.
- **Was the change needed?** Not for the word: both wordings give caution. It makes sense, though. The rule was meant for bought mines, and in all three quarters the notice was simply wrong: the company's own notice a year later prints the papers' tonnes instead.
- **Whom did it help?** Both sides a little. We won all three quarters it put back, but our average miss went up. The tester wrote only that dropping them "would have helped us".
- **Other limits** (3% or 10% for 5%; 10%, 15% or 35% for 25%): always caution.
- **Second change, not declared.** The frozen text picks, for a past quarter, the pair of papers closer to the notice. The changed scorer does so only for quarters on another footing. Putting it back changes none of the figures in the verdict table.

## 3. Papers opened

I read by eye 10 notices and 15 results papers, among them the quarters decided by less than one point.

- **Tonnes and income:** all 94 table totals and all 94 traded lines are in the papers as used (two traded lines by eye, the rest by machine). Tonnes are right in 44 of 45 notices; the other one prints own coal only, as declared.
- **Filing days:** the exchange's own file stamp matches the day used for all 85 papers where the log holds both. The shortest counted lead is 7 days. Two quarters with 4 days are rightly out.
- **Subtraction:** right in every quarter I worked through.
- **Half-year against quarterly accounting:** in eight half-year and yearly papers from 2016 to 2026 the table total equals "gross sales of coal" in the income statement. So sales inside the group are out of both. Own tonnes join up with the quarterly papers, except where mines were bought.
- **Official prices:** the pages I opened were printed 4 to 10 days after the quarter ended, before the notice. In the only quarter where Yancoal's price came out after the parent's notice, it was rightly not used.
- **Small reader fault:** one notice prints a running total that the reader dropped. By hand, it changes nothing.

## 4. Does the official price add anything to "last prices x new tonnes"?

The frozen test says yes: 5.5% against 8.0%, 15 of 26. **I would write "not proven".**

- Drop the three quarters that help most and the gain is gone: 5.1% v 5.4%. Dropping only the best ones is a one-sided test, so I also dropped the three that hurt most: 5.0% v 8.8%.
- Redrawing the quarters at random puts the gain between -0.4 and 5.6 points.
- Before 2020 it is a skip on both measures (7 of 16), and so are the first and third quarters (4 of 12).
- When our price step moved the forecast by less than 5% it added nothing (4.1% v 4.3%, 7 of 14). When it moved more: 7.1% v 12.2%, 8 of 12.

A fair sentence: the official price seems to help when coal prices move a lot, and this rests on few quarters.

## 5. Harder easy guesses that nobody named

The list was written into `review.py` before any was scored (how to treat one late sister notice was settled after the first run). Such a guess can lower the word, never raise it.

| Added guess, best form | Its miss (quarter / average quarter) | We win |
|---|---|---|
| Hardest guess with **Yancoal's own early price** | 10.7% / 8.7% | 17 of 26 |
| The same, with Yancoal's early tonnes too | 10.7% / 8.7% | 17 |
| Last two quarters x growth in **Shenhua's and China Coal's tonnes** | 10.7% / 9.6% | 17 |
| Average tonnes of the last four x last price | 11.5% / 8.7% | 17 |
| Last four quarters, newest weighted most | 11.3% / 9.2% | 17 |
| Hardest guess corrected by its own past error | 11.0% / 9.0% | 18 |

- Four are a little harder than the frozen hardest on at least one measure. All say caution.
- **With hindsight:** I then tried thousands of half-and-half mixes. The hardest use the two sister companies' tonnes and miss by 9.6% and 7.3%. We win 16 and 15 of 26, still caution.
- The best pairs of named guesses leave 17 and 13 of 26, each tried on both measures: caution. 13 of 26 is exactly half, so one loss more there would be a skip. That pair was picked from thousands after the fact, so I do not lower the word for it.
- **Price words in the notices:** none. They give tonnes only.
- **Not on disk:** average prices of sister miners by quarter, and China's monthly coal output.

## 6. Fragility

- Dropping each quarter in turn, with the hardest guess chosen again: caution every time, taking the lower of the two measures. On the second measure alone, two of the 26 cases would pass.
- Three quarters were decided by less than half a point.
- A minimum lead of 4, 7, 8, 10 or 14 days: always caution. With 8 days or more we win 13 of 22.

## 7. Order of work

- Rules 06:26:11, inputs 06:38:42, score 06:39:16 (UTC). The frozen file and the first output never changed.
- **Git cannot prove that no figure was read before the freeze.** 19 results papers were downloaded in the three minutes before it. That their digits were hidden rests on the tester's word.
- The changed rule and the inputs were committed 34 seconds before the score. The tester says so.

## 8. Figures of single quarters in tracked files

No tables of tonnes, prices, income or forecasts, and no lines leaving out one named quarter. These single figures stood in tracked files. They were taken out, also from the history, before anything was published (2 January 2027):

| Where | What | Commit |
|---|---|---|
| `frozen_choices.json`, "seen", "by_me" | size of the simple form's miss in one named quarter of 2016; size of the error in traded tonnes of one named notice of 2026 | 76fd906 |
| `results.md`, "Seen beforehand" | the same miss, year named | f1781dc |
| `results.md`, "Doubts", first point | the same notice error, in words ("latest notice") | f1781dc |

Weaker: `frozen_amendment.json` (80578b8) names the years of three notices that were over 5% off. The views without the second half of 2017 (`out_first.txt`, `results.md`, and my output) let a reader work out the wins of those two quarters together. Commit titles are clean. No personal details or local paths found.

## 9. Changed in results.md

The first-wording line, a note on whom the rule change helped, the undeclared second change, and the line saying there was no reviewer. All dated.
