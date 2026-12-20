# Indus Motor: quarterly net sales from PAMA's monthly count of its Toyota sales (20 December 2026)

**Question.** Indus Motor Company (Pakistan Stock Exchange: INDU) assembles and sells Toyotas in Pakistan. Every month the Pakistan Automotive Manufacturers Association (PAMA) publishes each maker's factory sales, about 10 to 14 days after the month ends. Indus reports net sales 2.5 to 9 weeks after each quarter. Does PAMA's count of Indus's own Toyotas forecast those sales?

**Short answer: build with caution.**
- The method fixed in advance beat the hardest simple forecast in **19 of 26 quarters outside 2020 to 2023 (73%)**. Its average miss was **7.4% against 14.4%**.
- It won 14 of 18 quarters before the last 8, but only 5 of the last 8.
- On the numbers it just meets the bar, so the frozen rules would call it "close to worth building". I record plain caution because the pass rests on one quarter (below).

These are forecasts of a reported figure, not investment advice.

**The method** (frozen before any company figure was collected):
- forecast = last year's net sales for the quarter
- × (weighted Toyota units this quarter ÷ the same quarter a year earlier)
- × last quarter's year-on-year change in sales per weighted unit (the "drift").

Weighted units = cars (Corolla, Yaris, Corolla Cross) + 2.2 × Fortuner and pickups (Hilux). The idea scout set the 2.2 because those vehicles cost about twice a Corolla.

| Against 'same as last quarter' (the hardest simple forecast) | Quarters won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| All scored quarters, 2014 to 2026 | 31 of 39 | 7.2% | 18.0% |
| **Outside 2020 to 2023** | **19 of 26** | **7.4%** | **14.4%** |
| Outside 2020 to 2023, before the last 8 | 14 of 18 | 5.3% | 15.0% |
| Last 8 quarters (2024Q4 to 2026Q3) | 5 of 8 | 11.9% | 13.2% |
| Last 8, only the 3 not seen before freezing | 2 of 3 | 13.8% | 15.1% |

**Choosing the simple forecast.** "Same as last quarter" was the hardest of four simple forecasts on the 25 quarters before the last 8 (20.2% miss). Indus's sales swing a lot: tax and duty changes, import bans, rupee falls and model launches. Against two of the other simple forecasts the method did a little better: "same quarter a year ago" 20 of 26, the average of the same quarter 1 and 2 years ago 19 of 23. Against "same quarter a year ago times last quarter's growth" it won only 18 of 26.

## Why only caution

1. **One quarter carries the pass.**
   - In Jan–Mar 2025 both forecasts missed by about 28%, and the method won by 0.46 points.
   - If that quarter flips, the result is 18 of 26 (69%) and 4 of the last 8. That fails both the 70% bar and the 5-of-8 bar.
2. **It is sensitive to settings fixed by judgement.** A weight of 1.6 or 2.0 would have passed more easily (22 and 20 of 26). But 2.4, 1.0 and 3.0 all fail (18, 17 and 14 of 26). With 2% random noise on the monthly units, the 70% bar holds in only half the trials.
3. **The last 8 are weaker and mostly seen.**
   - The drift swung a lot in 2025, from 0.77 to 1.03.
   - The miss in the last 8 is only 10% smaller than the simple forecast's.
   - 5 of the 8 were seen by the idea scout, and 3 of the 5 last-8 wins are seen quarters.
4. **The lead is assumed.** The test assumes PAMA posts each month's PDF on the 10th of the next month. The only measured posting was November 2026, on 12 December. Every count holds up to the 20th. On the 21st, Jan–Mar 2016 loses its lead (Indus reported on 22 April) and the result drops to 18 of 26.
5. **PAMA does not see everything.**
   - Indus's "trading" sales of imported cars and parts are 3.5% to 12% of net sales, varying by quarter. PAMA's table does not count them.
   - Indus's own unit counts, which include imports, run a steady 0.7% to 2.1% above PAMA's. So PAMA counts the locally built cars accurately, but the imported, pricier part of revenue is invisible to it.

## Checks (`checks.py` → `checks_output.txt`, `check_2018.py` → `check_2018_output.txt`, two independent reviewers)

- **Figures.**
  - Two independent extractions of all 48 report PDFs agree on every net sales figure, comparative and date.
  - A reviewer re-read more than 25 reports by hand, including the scanned 2023 annual report and the 2016 annual report, whose text layout puts cost of sales on the net sales line.
  - Every derived quarter equals the three-month column the company printed.
- **PAMA units.** A reviewer's own parse matches all 228 workbook months. Each year's 12 months add up to PAMA's printed total. The November 2026 PDF matches the workbook for July to November 2025.
- **Missing reports.**
  - Six reports are no longer on Indus's site: the first-quarter, nine-month and annual reports for fiscal 2019 and 2020. The Wayback Machine's 2020 copy of the results page links them, but none of the files was archived.
  - The fiscal 2020 figures come from comparatives in the fiscal 2021 reports. Their dates are assumed: two years after the fiscal 2018 reports, because fiscal 2019's are missing too.
  - That makes two inside-2020-to-2023 forecasts (Jan–Mar and Apr–Jun 2021) use figures dated before the report that holds them. The figures themselves had been public a year earlier, and no quarter outside 2020 to 2023 is touched.
- **Two quarters added after review.**
  - The fiscal 2019 half-year report prints October to December 2018, so 2018Q3 and 2018Q4 can be recovered; the first run had left them out.
  - With them, outside 2020 to 2023 becomes **20 of 28 (71%)** with strict dating, or 21 of 29 (72%) with lenient dating, both at about 7.3% against 14.2%.
  - It still meets the bar, by a smaller margin.
- **Side forms (never chosen).**
  - Without the drift: 20 of 27 outside 2020 to 2023 (9.2%), and 6 of 8 in the last 8.
  - Plain units, no weighting: 17 of 26.
  - First two months only: 17 of 26 (10.4%).
- **PSX not used.** The Pakistan Stock Exchange's data portal forbids robots in its terms. It was asked twice (robots.txt and one company page) before the terms were read, and then dropped. Every company figure comes from Indus's own reports.
- **Pooled with Millat Tractors** (information only, same PAMA file): 69 of 79 outside 2020 to 2023.

## Data

- `units_monthly.csv` (`units.py`):
  - PAMA's yearly workbook `five-years-12.xlsx` (sheets July 2007 to June 2026), Toyota Sale rows only.
  - July to November 2026 from the November 2026 PDF, read by row position.
  - Car line: Corolla, Yaris, Corolla Cross. IMV line: Fortuner, Hilux, "Fortuner & IMVs".
- `reported.csv` (`build_reported.py`):
  - Unconsolidated net sales as first published, from Indus's reports on toyota-indus.com/financial-results/ (robots allow it; no terms page found).
  - Two extractions are in `extraction/`. Second, third and fourth quarters are the cumulative figure less the previous one.
- `score.py` → `periods.csv`, `scores.csv`, `score_first_run.txt` (first run, not edited).
- `get_data.py`, `get_missing.py`, `requests_log.csv`.

## Next step

**Forward test of October to December 2026.**
- `forecast_live.py 2026Q4` reads PAMA's December 2026 PDF, using the copy Millat's 21 January run saves or fetching it itself, and appends the forecast to `live_forecasts.csv`.
- A dry run on October to December 2025 reproduced the scored forecast exactly (65,204.5 PKR m).
- Indus's half-year results usually come in late February.
- Saving PAMA's quarter-end PDFs on the day they appear would settle the lead question.
