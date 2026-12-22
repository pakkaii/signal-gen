# Embraer: quarterly business-jet revenue from its own deliveries (22 December 2026)

**Question.** Embraer, the Brazilian planemaker, announces how many business jets it delivered each quarter, light and larger, before it reports revenue. Do those counts forecast the revenue of its business-jet division (Executive Aviation)?

**Short answer: build with caution.**
- The method fixed in advance beat the benchmark in **31 of 43 quarters outside 2020 to 2023 (72%; a pass needs 70%)** and **7 of the last 8**. Its average miss was **11.9% against 27.0%**.
- That meets every bar, but with nothing to spare: **one win fewer (30 of 43) fails.** Three wins are by less than one point, and three reasonable ways of reading the data give 30. Our rules hold such a result at caution.
- It has improved: since 2024 it won 9 of 11, missing by 5.2% on average.

The division was 19% to 36% of Embraer's revenue in the quarters looked at by the idea scouts. Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json`. Nothing is fitted.

- **Forecast** = last year's revenue for the same quarter x (weighted jets this quarter / weighted jets a year ago).
- **Weights:** a light jet (Phenom) counts 1. A larger jet counts 4 up to 2014 and 2.5 from 2015, set from list prices because cheaper mid-size models arrived then.
- **Benchmark:** the average of the same quarter in the last two years (the hardest simple forecast). For October to December 2012 to 2018 it is Embraer's own yearly guidance for the division less the nine months reported.

A **win** means our miss was smaller than the benchmark's.

| Quarters | Won | Our miss | Benchmark's miss |
|---|---|---|---|
| **Outside 2020 to 2023 (2012 to 2026)** | **31 of 43** | **11.9%** | **27.0%** |
| Before the last 8 | 24 of 35 (69%) | 13.4% | 27.1% |
| Last 8 (2024Q4 to 2026Q3) | 7 of 8 | 5.1% | 26.5% |
| Outside 2020 to 2023, not seen before | 25 of 35 | 12.8% | 28.9% |
| Without 2018 | 28 of 39 | 11.6% | 24.7% |
| 2020 to 2023 | 14 of 16 | 6.1% | 26.8% |

| Each simple forecast alone, outside 2020 to 2023 | Won |
|---|---|
| Same as last quarter | 42 of 43 |
| A year ago x latest growth | 35 of 43 |
| Same as a year ago | 32 of 43 |
| Average of the last two years | 30 of 43 |
| Embraer's guidance (October to December) | 5 of 7 |

**Side versions, shown but never chosen:** a larger jet at 2.5 throughout, 32 of 43 (miss 9.8%); at 2.0, 30 (8.9%); at 3.0, 32 (11.4%); a plain count of jets, 32 (12.1%). So the weighting adds little to the number of wins.

## A change made before scoring

The first plan assumed the delivery release comes within 22 days of quarter end. The collector found it came later in 16 of 30 quarters looked up, all from late 2018 to 2023 (25 to 52 days). `frozen_amendment.json` switched to the true dates before anything was scored. It changed no win. (One sentence in that file is wrong: the January 2019 guidance was already public under the first plan too.)

**Lead:** the reviewer found dates for 29 of the 30 other quarters. Every release came before results. On those dates the shortest lead is 2 days (early 2021) and outside 2020 to 2023 it is 8. The scoring output shows a shortest lead of 1 day because it uses the 22-day assumption for 2012Q3, whose true lead was 12.

## Why it stays at caution (independent reviewer, `review1.md`)

The reviewer rebuilt every forecast with no mismatch, and re-read the 16 close quarters and their year-ago figures with no correction. But:

- **Three hair-thin wins:** 2012Q2, 2017Q2 and 2018Q4. One larger jet more or fewer could lose each.
- **Three readings give 30 of 43:**
  - using Embraer's restated 2010 figure for the 2012Q2 benchmark (applied to every quarter alike, though, it returns to 31);
  - treating 2018Q4 as already told, since Embraer gave the year's revenue as "about $1.1bn" on 16 January 2019;
  - using the older 2018 guidance range instead of that notice.
- **Noise:** adding or removing one larger jet in half the quarters keeps 31 wins in only 38% of 1,000 trials.
- **Recent forecasts run low:** 6 of the last 8, and by 9% in each of the last two. Revenue per jet is rising faster than the method assumes.
- **Mix:** "larger" covers jets priced from about $17m to $30m. The worst misses were in 2014 and 2015 (54% too high in 2015Q3), as new models arrived.
- **2018:** aircraft services left the division, so that year's base is broken.

It uses the same mechanism as Embraer's commercial jets (`c_embraer`), so it is not independent proof that the method works.

## Sources

Revenue, deliveries and guidance come from Embraer's quarterly releases, read through the owner's Quartr connection. Embraer's own delivery releases were not fetched because its site forbids copying. The counts were compared with press copies of those releases in 30 quarters and agreed every time (two of them on the total only).

## Next step

**A live forecast alongside the commercial one.** The delivery release for October to December 2026 is due in January. The forecast is 750 x (light + 2.5 x larger) / 90.5, in $m. Four more quarters would show whether the recent record holds.

## Files

`frozen_choices.json`, `frozen_amendment.json`; `extraction/` (figures with links, delivery dates, notes); `score.py` and `../trio_score.py`; `score_first_run.txt`; `periods.csv`, `scores.csv`; `review1.py`, `review1.md`.

## Forward test (set up 22 December 2026, before the quarter ended)

[forecast_live.py](forecast_live.py) uses the frozen method unchanged and reproduces all 59 scored quarters (`--check`). The two delivery counts are typed in by hand from Embraer's release, because its site forbids scripted copying. A run on 23 January 2027 looks for press coverage and prepares the command; the owner checks the counts and confirms before anything is saved. The benchmark is the average of the last two fourth quarters, US$688m; last year's figure is 750. Results are expected in late February or early March 2027.
