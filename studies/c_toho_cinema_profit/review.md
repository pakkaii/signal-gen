# Independent review: Toho, cinema profit from its monthly takings notices

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and Quartr was not used.*

## Verdict

**Build with caution. I agree with the word.**

| Reading | Hardest simple forecast | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| First score, main measure | half cinema revenue outlook turned into profit our way, half year ago | 12.6 | 28.5 | 23 of 38 | 6 | caution |
| First score, second measure | the same, with the average of two years ago | 16.7 | 29.6 | 24 of 36 | 5 | caution |
| **With my further forecasts, main** | half growth in Toho's film distribution notice, half average of three years | **12.6** | **25.6** | **25 of 38** | **5** | **caution** |
| **With my further forecasts, second** | half revenue outlook with a learnt share, half average of three years | **16.7** | **26.4** | **24 of 36** | **6** | **caution** |

## Can the order be trusted?

**Shown by git and file times (local time, 28 December):**

- Rules and scorer were committed at 12:49:49. The study's own text copies of the papers were first written at 12:50:14.
- The scorer and the frozen file have not changed since. The profit table has the same fingerprint in both input commits.
- The late fix (group outlook of July 2013) cannot have steered the score. I dropped that outlook, halved it and doubled it: both scores stayed the same.

**Not shown:**

- **That the tester had seen no profits.** An idea scout of this project wrote every cinema profit into a private file at 12:38:37, 11 minutes before the rules. The scout's card (12:43:50) gave the formula's shape: profit a year ago plus a fixed share of the extra revenue, "learnt or fixed beforehand". The card names no share and no drift. The frozen file mentions the scout's misses, not the private file or where the shape came from.
- **That the score was first run after the inputs were committed.** Five seconds cannot prove it.
- The slide viewer hid digits but not the length of numbers. The April 2026 slides print cinema margins, so one-digit and two-digit margins could be told apart.

The sister study does not show cinema profit in any script, output or note. Its papers do, on the same line as revenue.

**What it means for the word: little.**

- 0.40 and 2% do not look like a peeker's choice. With hindsight the best pair is 0.32 and no drift, which misses by 10.0 instead of 12.6. A share of 0.25 or 0.30 would even have passed.
- Every share from 0.20 to 0.48 gives at least caution.
- So the word may stand. "Chosen blind" is likely, not proven.

## Rebuilt

- **Profit:** all 70 running totals read again with my own patterns: no difference. Fourteen read by eye: years to February 2014 (second and third quarter), 2015 (third), 2017 (first), 2018 (third and fourth), 2020 (second), 2025 (first and second), 2026 (first to third), 2027 (first and second).
- **Forecasts:** our formula, two hardest forecasts, the group outlook mix, year ago, two-year average and averages of 3, 4, 6 and 8 quarters. All 38 quarters agree on both measures. The other named forecasts were scored with the study's own code, which gives the same output again.
- **First prints:** 54 papers print a growth rate that can be checked against last year's first print. The largest gap is 0.16 points. So the cinema line was never restated by more than rounding, even when the segments changed in March 2025.
- **Dates:** all 70 results dates agree with page 1 of the papers. The third notice came 30 to 40 days before the results. Only two early changes of the group outlook appear in Toho's news list outside results days (October 2014, September 2016), and both are used.

## Is the hardest forecast fair?

**Yes.** It turns Toho's own cinema revenue outlook into profit with our 0.40 and 2%. That step holds nothing from the notices, and the owner's rule gives every free step to the other side. Without any forecast that uses our step, the hardest is half group outlook x the cinemas' usual share, half year ago: 29.7, won 25 and 5; second measure 30.5, won 23 and 5. Still caution.

## Forecasts nobody had named

My list (`review_candidates.md`, ebdccaa) was committed before scoring, but after I had read the results.

- **Best single one:** group outlook corrected for Toho's usual caution x the cinemas' usual share: 26.5, won 26 and 7. Caution.
- **Half-year outlooks, rest-of-year forms, seasonal averages of 3, 6 and 8:** none among the leaders.
- **Film plan of April 2026:** it covers the whole film segment. I found no cinema profit plan in the three decks since April 2026.
- **All 839 forecasts and mixes on the main measure:** 634 give worth building, 205 caution, none skip. Second measure: 596 and 243.
- **One win flipped:** caution. One quarter left out: caution, except June 2025 (main) and December 2013 (second), where it would be worth building.

## How wide is the range of 0.40 and 2%?

The rival is chosen again each time and uses the same share and drift.

| Share | Drift 0% | 1% | 2% | 3% | 4% |
|---|---|---|---|---|---|
| 0.20 | caution | caution | worth building | caution | caution |
| 0.25 | caution | caution | worth building | worth building | worth building |
| 0.30 | caution | caution | worth building | caution | worth building |
| 0.33 | worth building | caution | caution | caution | caution |
| 0.35 | caution | caution | caution | caution | caution |
| **0.40** | caution | caution | **caution** | caution | caution |
| 0.45 | caution | caution | caution | caution | caution |
| 0.50 and more | skip | skip | skip | skip | skip |

At 2% the word turns to skip from 0.49. Against the first score's fixed rivals, only two of these combinations pass (0.25 with 3% and with 4%). Scattered passes at low shares are no ground for a better word.

**Floor of the second measure:** quarters under a fifth of the average are left out. A floor of three tenths would give worth building, every other one tried (none, a tenth, four tenths) caution.

## Live rule for September to November 2026 (not worked out, not saved)

Results on 14 January 2027, so the cut-off is 9 January. All inputs are on disk. Paths start in `studies/`.

**Main line:** profit a year ago + 0.40 x (forecast revenue - revenue a year ago) - 2% x (0.40 x revenue a year ago - profit a year ago).

| Input | Where |
|---|---|
| Profit, September-November 2025 | `c_toho_cinema_profit/data/profit.csv`: year 2026, quarter 3 less quarter 2 (papers `2026-3.pdf`, `2026-2.pdf` in `c_toho_cinema_revenue/data/tanshin`) |
| Revenue, same quarter | `c_toho_cinema_revenue/data/figures.csv`, same subtraction |
| Takings and printed growth for September and November | `c_toho_cinema_revenue/data/takings.csv` (notices of 9 October and 9 December) |
| **October, corrected** | `c_toho_cinema_revenue/data/cinemas/2026-10_2026-11-17.pdf`, read by `october()` in `forecast_live.py`. **The value in `takings.csv` is the wrong one** |
| Consumption tax | 10% in both years, so it drops out |

Forecast revenue is the same number as MAIN in the sister study's `live_forecasts.csv`.

**Benchmark line (hardest of the first score):** half of the year-ago profit, half of the main line's formula with this revenue instead: newest yearly cinema outlook x average share of September-November in yearly revenue, years to February 2024, 2025 and 2026. The outlook was printed on 14 April, 15 July and 15 October 2026 and did not change (`data/outlook.csv`; October: `data/slides/2027-2.pdf`, page 44). `outlook.csv` lacks the October line for cinemas; the value is the same.

**Second benchmark (hardest of this review):** half of the average profit of September-November 2023, 2024 and 2025; half of the main line's formula with revenue a year ago x (1 + half the growth, without tax, in `data/dist.csv` for the three months).

**Watch:** Toho's outlook is cautious, so the first benchmark will sit low and beating it proves little. Ticket prices rose on 1 July 2026. OS Cine Brothers joined in October 2026, and we do not know from when it is booked. An error of 10% to 20% of an average quarter is normal.

## Mistakes found, put right in `results.md`

1. The scout's private profit file and the origin of the formula's shape were not named.
2. Harder simple forecasts exist; the word stays.
3. "No version passes both" holds only against fixed rivals.
4. Two forecasts from the distribution notice were dropped without a word.

## Privacy

No committed file of this study holds a table of Toho's figures or a personal detail. Outputs show shares of an average quarter only. The two data tables are in `data/`, which git ignores.

## Could not be confirmed

- What the tester saw before the freeze.
- That every PDF on Toho's site is the file first published. Three papers were corrected later (August 2013, May 2015, August 2025). The growth-rate check speaks against a changed cinema line.
