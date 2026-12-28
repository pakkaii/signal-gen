# Independent review: Meridian Energy, half-year operating profit (28 December 2026)

**Verdict agreed: worth building** (first grade, early data against simple forecasts). Second grade: skip, as the study says. It adds little to the margin result.

Code: `review.py`; output: `out_review.txt`.

| Question | Finding |
|---|---|
| Rebuild from the saved reports | Seven halves (six counted) from the month columns, which the tester did not use. Largest difference NZ$1.6m, from rounding. Average miss on the six: 2.25% and 2.22%, against 2.39% and 2.37% |
| All 14 | 12 rebuilt from the half-year and full-year columns, no difference. January to June 2015 and July to December 2015 taken over from the margin study, whose reviewer checked them. `score.py` and `checks.py` print the same again |
| Reported figures | 17 looked up in the company's papers; none wrong. The results date was read again in 15. One press release of February 2017 carries the wrong year on its own cover |
| Was the profit already printed? | No. None of the monthly reports on disk, read as text or by text reader, holds the word. The slides shown between a period's end and its results (July 2018), and those of May to August 2024 and October 2025 to February 2026, hold no figure for the running half |
| Cost line | In print with the monthly report, 34 to 46 days before results. It equals the reported cost for the years to June 2024, 2025 and 2026; NZ$2m under it for 2019 |
| What was still open | 10% to 15% of the profit from 2024 on. It moved by NZ$1m to 15m from one year to the next |
| Rivals nobody named | 57, with cost guidance, generation volume, mixes of averages 2, 3, 4 and 6, and the prospectus raised by the 2014 beat. The hardest, last half x generation growth, misses by 9.8%; we won 12, 7 of the last 8. It borrows a line of the monthly report, so it is harsh on us |
| Analysts | One mention, June 2014, that forecasts agreed with the company's raised outlook. That half is not scored |
| Added power prices | One line of `score.py` changed: it reads a second price file. Only price rivals use it. The formula and `frozen_choices.json` are untouched |
| Scope | Bases and targets are on the same side of the 2022 sale in all 14. The restatement of the year to June 2017 came after the forecasts that use it |
| Private table | No monthly figure in any committed file |

## Doubts that stay

- **14 halves, all used before.** 12 wins support "wins at least 6 times in 10", no more, and only if halves are independent.
- **Not tested:** lake levels, power futures (no file here), and notices on the stock exchange's site (closed to us). A straight line fitted with hindsight on prices, volumes and past profit still missed by 5.6%.
- **The regulator** says it collects margins again since July 2026 and will publish totals for all generators. If company figures appear, they must become a rival.

## Changed in `results.md`

- **The live rule.** It said the plain sum counts. The line that counts is now the tested main rule; the plain sum stands beside it. This follows the scoreboard's rule. The owner's note of 26 December prefers the simplest form in live use, so the owner may want to know.
- **The forecasts to beat:** NZ$492m and NZ$532m, the study's own two hardest rivals.
- **Added:** share printed early, accuracy of the cost line, cost guidance, how little 14 halves can show, the harder rival.
- Two doubts that repeated earlier text were cut.

No request was sent to Meridian's site. Quartr: seven calls.
