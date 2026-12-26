# Independent review: Photon Energy, Czech solar output

26 December 2026. Own script `review.py`, output `out_review.txt`. Nothing imported from the tester's code.

## Verdict: agree. Skip.

- Rebuilt from the raw sunshine files and the reported table: **46 of 82, 11.6% against 12.1%, 5 of the last 8.** Same as the tester.
- Caution needs a miss of 10.9% or less. Removing any one month leaves the word at skip in all 82 cases.
- The shorter form is real: **4.15% against 12.14%, 64 of 82.** It was picked after the score, so it cannot raise the verdict.
- It is not worth a live follow-up for the shares. The recipe is below in case the owner wants one as a check of the method.

## 1. The skip

Point 19 judges the fixed formula against the hardest forecast without sunshine. That rival is the average of all same months, and it was named beforehand. I looked for a fair way out and found none:
- Months since 2024 alone would reach caution (5.8% against 9.5%, 22 of 34). But the counted months were fixed beforehand and include 2016 to 2019.
- Both side versions also fail (11.6% and 11.7%).
- By volume the gap is just as small (10.3% against 10.6%).
- Seven more rivals without sunshine, made by me, are all a little weaker (12.3% or more).

## 2. The shorter form

**No leak found.**
- The learned effect uses only months before each forecast. I replaced output from the forecast month on, and sunshine after it, with random numbers: none of the 82 forecasts moved.
- The usual month uses earlier years only. Normal sunshine uses the ten years before.
- Plant size comes from the report before. Only September 2026 is affected by a sale, and it is left out.
- Rewritten sunshine files cannot be ruled out as a help. Everything to December 2025 was read from files made in May 2026. Random changes of 5% per station and month leave the miss at 3.9 to 4.5%, and changes of 10% at 4.3 to 5.0%.

**It holds in both periods.**

| Months | Shorter form | Usual month | Closer in |
|---|---|---|---|
| Counted | 4.15% | 12.14% | 64 of 82 |
| 2016 to 2019 | 5.0% | 14.0% | 39 of 48 |
| 2024 to November 2026 | 3.0% | 9.5% | 25 of 34 |
| Last 8 | 2.3% | 6.9% | 6 of 8 |
| 2020 to 2023, not counted | 3.9% | 12.2% | 40 of 48 |

**With the last days missing.** I fetched real daily sunshine for four stations (76% of the plant size), up to December 2025. Missing days were set to normal. The usual month misses these 72 months by 12.5%.

| Days missing | Miss | 2016 to 2019 | 2024 to 2025 | Closer in |
|---|---|---|---|---|
| 0 | 4.4% | 5.1% | 3.0% | 58 of 72 |
| 1 | 4.7% | 5.4% | 3.4% | 59 |
| 2 | 5.1% | 5.6% | 4.1% | 58 |
| 3 | 5.6% | 6.0% | 4.9% | 56 |
| 10 | 7.3% | 7.4% | 7.1% | 51 |

So it would work at the month's end, without waiting for the 5th.

**Hardest rival I could build:** the usual month moved by half of the last 12 months' surprise, 12.3%. The shorter form beats it in 64 of 82. The closest contest was with an average that gives newer years more weight: 65 of 82, and 5 of the last 8.

**Forms tried.** 13 with sunshine (the fixed one, 2 side versions, 10 shorter) and 32 without, all named before the score. Luck in picking is not the explanation: choosing on 2016 to 2019 alone gives the same form, and it then missed by 3.0% on 2024 onward.

**Neighbours.** Leaving out any station, using one effect all year, the average of 14 stations or other normals: 4.0 to 4.8%. Shorter averages of past output are worse (5.0% and 6.1%). Matching normal sunshine to the same years as the usual output gives 3.0%. I made that after the score, so it proves nothing yet.

## 3. Is a live follow-up worth it? No, not for investing

- Cutting the miss saves about 1.4% of a summer quarter's group revenue, and less over a year.
- The company prints all three months of a quarter weeks before the quarterly results. The forecast is early only against a monthly report that few investors trade on.
- Romania, Hungarian prices, plant sales and the bond talks matter more.

**If the owner wants it anyway, fix this and change nothing:**
1. **Months:** December 2026 to November 2027. Twelve months are needed. Leave out a month whose own report shows a Czech size more than 2% away from the report before, and add a month at the end.
2. **Usual output:** the plain average of the same calendar month in all earlier years since May 2013, in kWh per kWp per day, each month with its own printed size.
3. **Sunshine:** hours for the month (`SSV`, `SUM`) at the seven stations and weights in `make_signal.py`, divided by the average of the same month in the ten years before. Use the CHMI files as they stand on the 5th, and save them with the date. A missing station drops out. Below 60% of the weight there is no forecast.
4. **Forecast:** usual output x (1 + effect x (sunshine / normal - 1)) x days x the size in the newest report already out.
5. **Effect:** least squares through zero of (output / usual - 1) on (sunshine / normal - 1), on all earlier months of the same half-year (April to September, or October to March). Learn it again before each forecast. Today: 0.61 for October to March and 0.51 for April to September.
6. **Rival:** the hardest over the twelve months of the 32 forecasts without sunshine in `score.py` and the 7 in `review.py`.
7. **Score:** size of (forecast / first print - 1), plain average. Worth building needs 9 of 12, 5 of the last 8 and the smaller miss. Caution needs a miss 10% smaller and 6 of 12.
8. **Record each forecast before the report is out.** One side version only: normal sunshine from the same years as the usual output.

## 4. Reported output

- The Czech row, read again from plain text, matches the table in 48 of 161 reports. The rest print the row in broken lines. I opened ten reports by eye (December 2016, May and November 2017, May 2018, May 2019, July 2024, May and December 2025, February and June 2026): all match.
- All 161 rows agree with their printed percentage. The running totals agree within 1%. In 25 months they differ a little (at most 0.86% of the month), so small later corrections happen.
- **First prints:** all 48 files of 2016 to 2019 were put on the site again years later. Of the 34 since 2024, 2 were put up again more than a week later and 4 within a week. A quiet change inside a file cannot be ruled out.
- **Size:** 14,998 kWp, 14,988 from July 2013, 14,996 from March 2014, 14,649 from September 2026. The frozen file says August 2013 for the second step; the July report already shows it. No counted month is touched.
- After the sale, the company's November 2026 projection still includes the two sold plants, while output and size do not. This hurts only formulas that use the projection.
- **Months with signs seen:** correctly named and scored without them. The shorter form keeps 37 of 48 there. The output table on disk was made at 15:32 UTC, after the rules (15:28).

## 5. Timing

- The weather office's folder dates for 2026 show the monthly files loaded between the 2nd and 5th of the next month. The 5th is right, with nothing to spare in June and October. Daily files come sooner.
- Reports came 4 to **12** days after the 5th, not 4 to 14. The July 2025 report was dated by the quarterly report in its calendar.

## 6. Permission and git

- Worded as asked: reported by the owner, 26 December 2026, not seen. `frozen_choices.json` adds private use by script; `results.md` said neither, now added. Downloads ran about 11 seconds apart, after the permission.
- All five committed versions were searched for 615 monthly and year-to-date figures: **none found.** `signal.csv` holds only sunshine, and `out_first.txt` only totals.
- **To drop when the history is rewritten:** (done on 27 December 2026)
  1. `later_checks_out.txt`, line "worst five misses": signed misses of five single months. `later_checks.py` prints that line, so it must go there too.
  2. To be careful: the typed plant sizes in `make_signal.py` and `frozen_choices.json`, and the quarterly Czech output in the first version of `results.md` (commit `efe7f1b`). These are company facts, not monthly output.

## Corrected in results.md

1. Lead 4 to 12 days, not 4 to 14.
2. All three months of a quarter are in print before the results, not two. The 1.4% is from a summer quarter.
3. Running totals agree within 1%, not exactly; file dates added.
4. All sunshine to December 2025 is from files made in May 2026.
5. The Slovak plants were sold in September 2026, so a test on them could only check the method.
6. Permission: private use and slow script added.

## Slips

- Tester: the inputs and the first score were under a minute apart (admitted). The five signed misses were printed in a committed file.
- Mine: one folder list and four daily files fetched from the Czech weather office (225 MB, 10 seconds apart, the limit of five). Only the sunshine rows were kept, in `data/`.

Forecasts of a reported figure, not investment advice.
