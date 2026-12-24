# Independent review: Hydro One, transmission revenue

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: caution. Agreed.

| | Won | Miss, ours v hardest simple forecast | Last 8 |
|---|---|---|---|
| Main form | 14 of 23 | 4.10 v 5.71 (last year's quarter x change in rates) | 5 of 8, 3.86 v 5.00 |

## 1. Rescoring

All 39 quarters give the same forecasts, simple forecasts, actuals and leads as `out/periods.csv`, apart from rounding. The side forms agree too (17, 16 and 11 of 23), and so do the runs with 3, 10 and 31 days left out (13, 13 and 15 of 23). The hardest simple forecast was chosen as the rule says, and it is also the hardest on all 23 quarters.

## 2. Inputs against the documents

- **Peaks:** every month in `peaks.csv` equals the highest hour in the held demand files. The quarterly average equals the figure the company printed in 43 of 45 quarters; the others differ by 2.7 and 0.7 MW.
- **Revenue:** the script matched 29 of 47 quarters to a held release. I read 2015Q1, 2015Q2, 2015Q4 to 2017Q1, 2019Q4, 2022Q4 and 2023Q4 in the files, and 2015Q3 in the 2016Q3 report. All agree.
- **Unverified:** 2017Q2 to 2018Q4. They were read online in Quartr and no copy is held. They are 7 of the 23 scored quarters and hold 5 of the 14 wins. The 2019 release does support them in part: it prints 1,686 for 2018, which is the typed 1,754 less the later cut of 68.
- **Rates:** the group's amounts were compared by reading with the held orders and filings. The amounts the text shows clearly agree. A few cells are garbled in the text and were not checked against the page image.

## 3. Was everything public on the forecast date?

- **One small slip.** The 2018 rate takes out a refund of C$10.6m. The only held document that prints it is dated 26 October 2018, but the table uses it from 20 December 2017. It may also stand in the December 2017 order, which is not held. Used only from October 2018: 14 of 23, 4.19 v 5.80. Never used: 14 of 23, 4.26 v 5.89. No win changes.
- The delay of three days for the demand file is assumed from today's habit. Ten or 20 days gives the same score, and the shortest lead is 31 days, so this cannot matter.
- Using the newest rates whatever their date would give 14 of 23 as well, so rate dates did not make the result.

## 4. Order of work

- The rules were committed at 18:46:16, three seconds before the first demand file was fetched. The amendment, scorer and peaks were committed at 18:54:03, the fingerprints of all input tables at 18:54:04, and the first output is timed 18:54:22. The fingerprints still match.
- The releases were already downloaded when the rules were fixed (18:28 to 18:37). The author says they were read with digits masked. Git cannot prove that.
- Later variants were kept out of the verdict.

**Did figures seen earlier shape a rule?**
- **The catch-up rule: yes, partly.** The C$55m catch-up of 2017Q3 was known when the rule on back-dated revenue was written. The frozen rule takes out only an amount the company printed for earlier quarters. The company printed one total for three quarters, so the split is the author's own, added after all figures had been read. It wins 2018Q3. Without it: **13 of 23**, 4.47 v 5.47, still caution. Splitting in equal thirds instead gives 14 of 23.
- **The forecast worked out in the head (2018Q1): no.** It led only to an extra run (14 of 23, 3.63 v 5.26), which was kept out of the verdict.

## 5. The added rival

"Last year's quarter x the change in rates" was fixed before any revenue table was opened, and it makes the test harder. It is a fair rival: rates are public, so the question is whether the peaks add anything.

It does matter for how close the result is:

| Rivals | Won | Miss | Last 8 | Verdict |
|---|---|---|---|---|
| All five (frozen) | 14 of 23 | 4.10 v 5.71 | 5 of 8 | Caution, 3 wins short |
| Only the usual four | 16 of 23 | 4.10 v 6.33 | 6 of 8 | Caution, 1 win short |
| Only the usual four, without 2017Q3 and 2018Q3 | 15 of 21 | 3.82 v 6.44 | 6 of 8 | Would meet the marks |

The last row was tried after the score and does not count.

## 6. Fragility

| Test | Won | Miss | Last 8 |
|---|---|---|---|
| One, two, three fewer wins | 13, 12, 11 of 23 | | caution, caution, skip |
| Without 2017Q3 and 2018Q3 | 13 of 21 | 3.82 v 5.79 | 5 of 8 |
| Without 2017Q3 to 2018Q2 | 12 of 19 | 3.33 v 5.57 | 5 of 8 |
| Without fourth quarters | 12 of 18 | 3.74 v 5.91 | 4 of 6 |
| 2018Q4 at the later figure of 342 | 16 of 23 | 5.38 v 7.13 | 6 of 8 |

- A pass needs three more wins. Five wins or losses were decided by less than half a point (2018Q1, 2024Q3, 2025Q2, 2025Q3, 2026Q2).
- No choice of input I tried gives a pass against all five rivals, and none gives a skip.

## 7. Sentences in results.md to correct

- "Before scoring we knew 2025Q3 and 2026Q3." Add: also the C$55m catch-up, 2016Q3 and the year totals for 2024 and 2025. All figures had been read before the amendment was written.
- "Amounts belonging to earlier quarters are taken out of last year's figure if the company printed them." Add: the company printed one total for three quarters; the split is ours, was made after the figures were read, and is worth one win.
- "A rate is used only from the day it was public." Not shown for the 2018 refund (point 3).
- "The verdict stays 'caution' in every pre-set test" is true.

## 8. Caveats that must be printed

- The result is three wins short against the frozen rival, one short against the usual four.
- One win comes from the author's split of the catch-up.
- Seven scored quarters rest on figures read online with no copy held.
- The first form tried is the only one that counts. "Peak counts half" passes with 17 of 23, exactly the number needed.
