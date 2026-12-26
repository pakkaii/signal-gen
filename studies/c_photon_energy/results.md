# Photon Energy: Czech solar output from Czech sunshine (26 December 2026)

*Independently reviewed the same night: verdict agreed ([review.md](review.md)). Corrections of facts are marked "Corrected".*

**Verdict: skip, for the formula fixed beforehand.** It was closer than the best forecast without sunshine in 46 of 82 months, with an average miss of 11.6% against 12.1%. A pass needs 58 wins, and caution needs a miss at least 10% smaller.

**But the sunshine itself is very good, and the fault lies in our formula.** A simpler form, also named before scoring, missed by **4.2%** and was closer in **64 of 82** months. We may not swap it in after seeing the scores, so it does not change the verdict. Only new months could prove it, and the review doubts that the effort pays (see "What it would be worth").

**The question.** Photon Energy (Warsaw, ticker PEN) prints each month how much power its Czech solar plants made. Czech sunshine hours are public in the first days of the next month, usually a week or more earlier. Do they give the output?

## Scores

Miss = average gap between forecast and reported output, in percent. Counted months: 2016 to 2019 and January 2024 to November 2026.

| Months | Fixed formula | Best without sunshine | Closer in | Simpler sunshine form (later look) | Closer in |
|---|---|---|---|---|---|
| **Counted** | **11.6%** | **12.1%** | **46 of 82** | 4.2% | 64 of 82 |
| Last 8 | 5.5% | 6.9% | 5 of 8 | 2.3% | 6 of 8 |
| 2016 to 2019 | 15.8% | 14.0% | 24 of 48 | 5.0% | 39 of 48 |
| 2024 on | 5.8% | 9.5% | 22 of 34 | 3.0% | 25 of 34 |
| Without months partly seen | 11.5% | 11.6% | 34 of 64 | 4.0% | 50 of 64 |
| Also without April 2025 on (signs seen) | 13.3% | 12.1% | 22 of 48 | 4.4% | 37 of 48 |

- **Best without sunshine (grade A):** the plain average of the same calendar month in all earlier years.
- **Grade B, against shorter forms that use sunshine:** skip. The best of them is the simpler form above; the fixed formula was closer in only 16 of 82 months.
- **Weighted by volume,** so that dark winter months count less: 10.3% against 10.6%.
- **Any one month removed:** our miss stays between 0.93 and 0.99 of the rival's. One win flipped: still skip.
- **Direction:** the fixed formula was on the right side of last year's month in 68 of 82.

## Why the fixed formula failed

It was: last year's own projection for the month x last 12 months' output over projection x a sunshine effect.

**The company's projection had the wrong shape over the year until 2020.** It was too low for February, March and the autumn. In 2020 and 2021 the company changed it, by up to 68% for single months. One yearly correction cannot repair errors that differ by month. Since 2024, with the corrected projection, the fixed formula misses by 5.8% against 9.5%. That is a real gain, but at 22 of 34 it still wins too few months.

## The simpler form

**Usual output for the calendar month (average of all earlier years) x (1 + slope x (sunshine / normal - 1)),** with the slope learned from earlier months, separately for summer and winter.

Reasons to take it seriously, although it was picked afterwards:
- It was one of ten shorter forms written down before scoring. The next best, last year's month x the change in sunshine with a textbook slope and nothing learned, missed by 5.7% and won 59 of 82.
- Choosing with 2016 to 2019 only also picks it. On 2024 onward, unseen by that choice, it missed by 3.0% against 9.4% for the hardest rival there, and won 26 of 34.
- In 2020 to 2023, which do not count, it missed by 3.9% against 12.2%.

Its worst misses were in 2016 and 2017, up to 21%.

## What it would be worth

**Little for the shares.** Czech plants were about 21% of group revenue in July to September 2026 (checker's note), mostly at fixed support prices, so output turns almost directly into revenue. Cutting the miss from about 9.5% to 3% is worth roughly 1.4% of group revenue. **Corrected 26 December 2026:** that share is from a summer quarter, so it is less over a whole year. And all three months of a quarter are in print before the quarterly results, not only the first two: the company's 2026 calendar puts the September report on 15 October and the third-quarter results on 19 November. So the forecast only beats the monthly report, by days. Plant sales, Romanian licences, Hungarian prices and the bond talks matter more.

This is not bookkeeping: sunshine is measured by the weather office, not by the company.

## Timing

- Reports came 4 to 12 days after the 5th of the month, usually 7; in the last 12 counted months, 7 to 12. **Corrected 26 December 2026:** we wrote 4 to 14. The July 2025 report was dated 19 August, which is the date of the quarterly report in its calendar; the file is from 14 August. December 2025 came on 16 January, not 15.
- The weather office's file for November 2026 is dated 2 December; the report came on 15 December.
- Older sunshine files were rewritten one to two months later after checks. We used those checked values, so past scores may flatter the method slightly. **Added:** everything up to December 2025 comes from files made in May 2026. Only November 2026 is a first print.

## Data

- **Output:** the row "Total Czech PP" in 161 monthly reports, May 2013 to November 2026, from [ir.photonenergy.com](https://ir.photonenergy.com/reports). **Permission reported by the owner, 26 December 2026** (private use, by a slow script); we have not seen it. Reports and tables stay on this computer. Every row agrees with its own printed percentage. **Corrected 26 December 2026:** the year-to-date columns agree within 1%, not exactly. In 25 months the running total differs from the month's print, by up to 0.86% of the month, so small later corrections happen. All 48 counted files of 2016 to 2019 were put on the site again years later, so we cannot prove that they are the first versions.
- **Two months worked out** from the year-to-date columns: February 2015 (the file is cut off) and September 2022 (not listed). Neither is counted.
- **Sunshine:** Source: CHMI, the Czech weather office, [monthly files](https://opendata.chmi.cz/meteorology/climate/), changed by us into an index (`signal.csv`). Its [licence page](https://www.chmi.cz/vylou%C4%8Den%C3%AD-odpov%C4%9Bdnosti) gives Creative Commons CC-BY 4.0 for products on its web pages. The data server itself carries no licence note.
- **Stations:** the nearest numbered station to each plant with an unbroken record since 2003, weighted by plant size. The places of Svatoslav, Slavkov and Radvanice are our best reading of names that exist more than once: unverified.
- **Plant size:** 15.0 MW throughout, and 14.6 MW from September 2026, when two small plants were sold. **The 10 MW in the plan was wrong, and so was our earlier remark that 4.6 MW had left.** September 2026 is left out because the size moved.

## Next step

A new test with the simpler form fixed in advance:
1. **New months.** The next is December 2026: sunshine is out in the first days of January and the report is due in mid-January. Twelve months are needed.
2. **Or the Slovak plants,** whose subtotal sits in the same reports and which this test did not touch. That gives an answer sooner, but needs a permitted source of Slovak sunshine, not yet looked for. **Corrected 26 December 2026:** the eight Slovak plants were sold in September 2026, so this could only check the method and would be of no use to an investor.

## Order of work (UTC, 26 December 2026)

| Step | Time | Commit |
|---|---|---|
| Rules and scorer | 15:28 | 4f4408d |
| Inputs (sunshine index, fingerprint of the local table) | 15:34 | e021a3f |
| First score, unchanged (`out_first.txt`) | 15:35 | a25c767 |

Forms scored: the fixed one, 2 side versions (11.6% and 11.7%), 10 shorter ones and 32 without sunshine. `later_checks.py` was written after the score.

**Seen before the rules:** exact Czech output for January to March 2024; rounded chart readings for January to March of 2015 to 2024; the rounded total for July to September 2026; that November 2026 fell for lack of sun; and, in a masked layout check, whether output was above or below projection from April 2025 to November 2026. The last two rows of the table leave these months out: first the 18 counted ones with figures seen, then also every month where a sign was visible.

**Slips:** before permission came, the home page, site maps and list of reports were read before the site's terms. The first score followed the inputs by under a minute.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
