# Independent review: Weichai Power, logistics segment (25 December 2026)

**Verdict agreed: build with caution.** Every number reproduces, and no harder simple forecast I built takes the pass away. It stays at caution because one half-year going the other way fails the bar. `results.md` needs a few corrections, listed at the end. Code: `review.py`; output: `out_review.txt`.

## What matches

**Forecasts.** I rebuilt figure A (276 values) and figure B (198 values) from the input tables with my own code. No differences. Running `score.py` and `checks.py` again in a separate folder gives exactly the committed outputs.

| Main form against | All 23 | Outside 2020 to 2023 | Last 8 |
|---|---|---|---|
| **Year ago x early quarter's growth x euro rate (hardest)** | 17 of 23, 0.86% v 2.35% | **11 of 15, 1.11% v 1.87%** | **5 of 8, 0.58% v 1.44%** |
| Guidance | no number in 2020 to 2023 | 11 of 15, 1.11% v 3.01% | 3 of 5, 0.62% v 0.98% |
| Year ago x euro rate | 21 of 23, 0.86% v 6.12% | 13 of 15, 1.11% v 4.68% | 7 of 8, 0.58% v 2.55% |
| Year ago x early growth, no currency | 21 of 23, 0.86% v 6.26% | 13 of 15, 1.11% v 5.22% | 7 of 8, 0.58% v 4.75% |
| Last half | 21 of 23, 0.86% v 6.03% | 13 of 15, 1.11% v 5.53% | 8 of 8, 0.58% v 4.38% |
| Year ago x latest growth | 22 of 23, 0.86% v 8.28% | 14 of 15, 1.11% v 6.54% | 8 of 8, 0.58% v 5.06% |
| Year ago | 21 of 23, 0.86% v 7.74% | 14 of 15, 1.11% v 7.47% | 7 of 8, 0.58% v 5.05% |

**Source figures.**

- **Segment:** all 24 values equal my own reading of the saved papers.
- **Weichai's dates:** all 24 dates and times agree with the exchange's list.
- **KION revenue:** 14 quarters (2018, 2023, 2024, first half of 2025) agree with [its](https://web.quartr.com/m/sources/s84498080756) [own](https://web.quartr.com/m/sources/s61118749230) [slides](https://web.quartr.com/m/sources/s43394255459). The quarters of 2016 to 2018 add up to [the yearly totals](https://web.quartr.com/m/sources/s80250815926) within EUR 0.1m.
- **KION's dates:** 26 July 2017, 28 February 2019, 31 July 2024 and 30 July 2025 are printed on its slides, as recorded.
- **Guidance:** the ranges for 2018, 2019 and early 2024 are right.
- **Exchange rates:** for seven years our yearly average is within 0.05% of the one in KION's annual reports.

**Definition and restatements.** It is one line throughout. In all 21 pairs, the figure printed a year later equals the first print to the cent. So the subtraction for July to December never mixes two printed versions. It can still mix two accounting treatments, as in 2018 (below).

## Is there a harder rival?

Not one that changes the result. I built 11 more after seeing the score, so they are for information only. They use KION's nine months, its guidance, the newest ratio and Weichai's own way of adding up. None uses KION's figure for the half.

| Added after the fact | Outside 2020 to 2023 | Last 8 |
|---|---|---|
| Early quarter over its usual share of the half (two years) | 11 of 15, 1.11% v **1.79%** | 8 of 8 |
| Average of early growth and guidance | 12 of 15, v 1.83% | 6 of 8 |
| Early growth with the newest ratio | 12 of 15, v 1.95% | 6 of 8 |
| Nine-month figure | 11 of 15, v 2.04% | 6 of 8 |
| Early growth held inside KION's guided range | 13 of 15, v 2.04% | 6 of 8 |

- The lowest miss is 1.79%, against 1.87% for the named rival. The main form wins 11 to 13 of 15 against the ten that cover all 15 halves.
- KION's guidance less its nine months, plus its third quarter, is the same sum as the guidance rival, so it adds nothing new.
- **Guidance is the closest rival since 2024:** 3 of 5, 0.62% v 0.98%. `results.md` does not say so.

## Problems, by importance

1. **The pass is a little more fragile than stated.** A forecast only 0.5% too low already wins 10 of 15 and 4 of the last 8. `results.md` says 1%. Without the two part-seen halves the record is 69%, and without the three Dematic halves 67%. Both are under 70%, and the text does not say so. In all these cases the miss is still at least 10% smaller than the rival's, so the result would be caution, not skip.
2. **The 2018 explanation does not cover the whole gap.** On the full year the forecast was RMB 2,030m (3.4%) too high. The rule change cut the whole group by RMB 1,935m, and Weichai's list of causes also has transport services and payments to customers. Even if all of it fell in this segment, about RMB 95m is left. The six-month figure was never restated: the August 2019 paper repeats it to the cent.
3. **The second-table doubt is overstated.** Weichai's own text in the August 2016 and August 2017 papers gives RMB 18,672m and RMB 28,574m for this business. That is the segment table. The full-year papers show the same figure in both tables. The study used the right one.
4. **The KION links in `timing.csv` lead to reports, not to the slides that carry the dates.** For July to December 2018, for example, the slides are [here](https://web.quartr.com/m/sources/s55534287728).
5. **January to June 2025 is proven too.** The slides are dated [30 July 2025](https://web.quartr.com/m/sources/s53520517778).
6. **The ratio does not earn its place on average.** KION's sum with no ratio misses by 1.01%, against 1.11%. Without July to December 2018 it is 0.60% against 0.71%. The ratio was closer in 10 of 15 halves, but lost more in the others. The sum without it wins only 4 of the last 8, so it would not pass either.
7. **One table note is out of date.** `guidance.csv` says the July 2024 range was not looked up. It was [EUR 11,300m to 11,700m](https://web.quartr.com/m/sources/s54783494440). No forecast uses it.

## Lead

Right as stated: 13 to 35 days, middle 28.

## Order of work

- **Commits (UTC):** rules and scorer 12:36:24, inputs 12:40:39, first score 12:40:55, results 12:42:55. `score.py`, `frozen_choices.json` and `kion.csv` did not change after the freeze. `guidance.csv` only gained Weichai's own budgets.
- **What git cannot show:** readable text of all 27 results papers was on the disk from 12:28 to 12:31, before the freeze. That it was not opened is the tester's word. `results.md` says the copies were there.
- The rules name figures seen beforehand, and the score without them is given.

## Verdict under the protocol

The numbers meet "worth building": 15 counted halves, 73% won, 5 of the last 8, a smaller miss, a real lead. The protocol also says to hold at caution when one flipped period fails a bar. Here one flip gives 10 of 15 (67%) or 4 of 8. So: **build with caution.** It is mostly bookkeeping, as the study says plainly.

## Exact changes needed in `results.md`

1. Verdict: replace "Not independently reviewed." with "Independently reviewed: see `review.md`."
2. After the first table add: "The last two rows are 67% and 69%, just under the 70% bar. Without those halves the result would still be caution."
3. After "adds about 0.8 points to what its first or third quarter already told us." add: "Since 2024 the closest rival is KION's guidance: 0.98% against our 0.62%, and we won 3 of 5."
4. 2018 paragraph: replace "The six-month figure in August had not shown the drop, so all of it landed in the second half." with "The list also names transport services and payments to customers. The six-month figure was never restated, so the whole gap for the year (RMB 2,030m, 3.4%) landed in the second half. That is slightly more than the rule change took from the whole group."
5. Main doubts: replace "A forecast 1% too low or too high wins 10 of 15 and fails." with "A forecast 0.5% too low, or 1% too high, wins 10 of 15 and falls back to caution on the numbers alone."
6. Second table: replace "The segment table fits KION's revenue (ratio 1.00); the other does not (0.97)." with "The segment table is the right one: Weichai's text in both papers gives the same figure (RMB 18,672m and 28,574m), and it fits KION's revenue."
7. Lead: replace "for 14 of the 15 counted halves the date is printed on KION's own slides, beside the revenue. For January to June 2025 we have only the date of the results call." with "for all 15 counted halves the date is printed on KION's own slides." In `timing.csv`, link the slides and mark that half "printed on the slides".

## Notes

- **Not checked:** KION's quarters for 2014, 2015, 2019 to 2022 and from July 2025; the Chinese profit alerts; the expected date of 4 March 2027.
- **My own slip:** two Quartr reads were sent together, against the one-at-a-time rule. Nothing was refused. I made no web requests.
- The study's files hold no personal details apart from the project's public commit identity in `commit.sh`.
