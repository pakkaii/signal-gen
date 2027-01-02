# Review of the Tryg weather claims test

*Started on 2 January 2027. This first version holds only the lists below. They are committed before any of them is scored.*

## Extra simple forecasts (no weather), listed before scoring

All use only figures printed before the forecast date. "Same quarter" means the same calendar quarter of earlier years.

1. Middle value (median) of the same quarter in all earlier years.
2. Median of the last 4, and of the last 8 quarters.
3. Smoothed level: new level = old level + 0.2 (or 0.3) x (figure less old level), starting at the first figure.
4. Season times level: same quarter of all years x last 4 / all quarters; the same with the last 8.
5. Season plus level: same quarter of all years + last 4 less all quarters (and with the last 3).
6. Season plus recent surprise: same quarter of all years + half the average of (figure less its own same-quarter average) over the last 4 quarters.
7. Half the same quarter without the dearest quarter ever, half the last 3, 4, 6, 8 quarters.
8. Same quarter without its dearest and its cheapest year (from 4 earlier years on; before that, all of them).
9. Two halves of the year: average of all earlier January to March and October to December quarters, or of all earlier April to September quarters; the same over the last 4 such quarters.
10. Same quarter over the last 4 and the last 5 years.
11. One third each: same quarter of all years, last 3 quarters, all quarters.
12. Company's expected level, split by season without the dearest quarter ever; half of it with half the last 3 quarters.
13. Year ago, but never more than the same-quarter average of all years.
14. The middle value of all the simple forecasts of the frozen list.
15. For information only, hindsight: the company's split of 40, 10, 20 and 30%, given to all years.

The hardest is the one with the smallest average miss on the counted quarters, for each measure, as in the frozen rules. The average of the two hardest is added, as there.

## Forms of our side, for information only (hindsight: they cannot lift the verdict)

a. Same quarter of all years + weather measured from its own same-quarter average (the tester's afterthought, rebuilt).
b. Same quarter without the dearest quarter ever + the same weather terms.
c. Half of our main forecast, half the hardest single simple forecast.
d. Slopes learned without 2020 to 2023; slopes learned without July to September 2023.
e. Mix factor of 1, of 0.6 and of 0.9.
f. Last 4 instead of last 8 quarters.
g. Slopes learned on figures less their same-quarter average.

*The lists above were committed first (3d7b3b5). Everything below came after.*

## Verdict: agreed, skip

Numbers: `out_review.txt`.

| | Ours | Hardest simple forecast | Won | Last 8 | Word |
|---|---|---|---|---|---|
| Points, 27 quarters, frozen list | 0.78 | 0.66 | 9 | 3 | skip |
| Share of own figure, 20 quarters of at least 1.0% | 32% | 34% | 9 | 3 | skip |
| Points, with my 24 added | 0.78 | 0.64 | 8 | 3 | skip |
| Share of own figure, with my 24 added | 32% | 33% | 11 | 4 | skip |

**1. Rebuild.** Index from the daily files: no difference. All 43 forecasts agree with `out_first.txt` within rounding. The five shorter forms agree too.

**2. Printed claims.** 26 of the 27 counted figures were seen in Tryg's reports on Quartr, from January to March 2016 to July to September 2026, and all match. October to December 2019 (1.7%) was not seen directly; it fits the printed year. Report dates match.

- *Definition:* the same line, net of reinsurance, in every year. In 2023 new accounting rules changed the premium base; July to September 2022 stayed at 0.9%.
- *Purchase of 2022:* both premium figures behind the factor are printed (14,326 million for 2021, 3,950 million for October to December 2022). The factor hardly matters: 0.6, 0.74, 0.9 or 1 all miss by 0.78 or 0.79.
- *2024:* one figure holds 59 million kroner from earlier quarters. Harmless, see results.md.

**3. Order of commits.** Count, rules, inputs, score. Rules, scorer and first score have one commit each and were never changed; running the scorer again gives the same file. Inputs and score are one second apart. Commits cannot prove that no figure was seen earlier, but the log saved with the rules lists none beyond those declared.

**4. Rules applied differently.** The freeze gives the rival the company's printed split by quarter. It was entered up to two years late. Corrected: no change. No rival used a figure that was not yet in print.

**5. Was our side treated unfairly?** Hindsight, cannot lift the verdict:

- Slopes without 2020 to 2023: 0.74 points. Without July to September 2023 (mostly storm Hans, in Norway and Sweden): 0.76.
- Same-quarter average as the base instead of the last 8 quarters: 0.66. Without the dearest quarter: 0.63, but only 13 of 27 won against a plain season rule.
- Against the last 8 quarters alone ours would be caution. So the weather helps, but the season helps more.

**6. Fragility.** Leaving out any one quarter: always skip, on both measures. The years 2024 to 2026 alone are only 11 quarters, 3 won.

**7. A better form?** Weak hint only. Season as the base plus the weather's distance from its own season average is the sensible form, and it needs Norwegian and Swedish weather, snow and frost included. With Danish weather alone it gains at most 5% on the hardest rival. I would not queue it before those two sources are open to us.

**8. Files and wording.** No personal details. `claims.csv` and `out_first.txt` show Tryg's figures by quarter, each with its link, as in the Alm. Brand study. They were read through Quartr; Tryg's own terms were not read. Whoever pushes should decide on that first.

**Not checked:** press releases outside Quartr (early storm notices), report dates of rival insurers, and most learning figures of 2020 to 2022.

Requests: 12 Quartr calls, one of them rejected for its length. No website was contacted.
