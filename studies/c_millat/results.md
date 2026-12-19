# Millat Tractors: quarterly net sales from PAMA's monthly count of its tractor sales (19 December 2026)

**Question.** Millat Tractors (Pakistan Stock Exchange: MTL) makes Massey Ferguson tractors in Pakistan. Every month the Pakistan Automotive Manufacturers Association (PAMA) publishes how many tractors each maker sold, about 10 to 12 days after the month ends. Millat reports its net sales 2 to 10 weeks after each quarter. Does PAMA's count of Millat's own tractors forecast those sales?

**Short answer: build with caution, close to worth building.** The method fixed in advance beat the best simple forecast in 50 of 53 quarters outside 2020 to 2023, with an average miss of 5.9% against 36%. It won 44 of 45 quarters before the last 8, almost all of them never seen before the method was fixed. It is held at caution for three reasons, set out below. These are forecasts of a reported figure, not investment advice.

| Method fixed in advance: last year's sales for the quarter x (tractors sold now / a year earlier) x last quarter's year-on-year change in sales per tractor | Wins against the hardest simple forecast | Average miss | Simple forecast's miss |
|---|---|---|---|
| All quarters, 2008 to 2026 | 65 of 69 | 6.3% | 36.8% |
| Outside 2020 to 2023 | 50 of 53 | 5.9% | 36.0% |
| Outside 2020 to 2023, before the last 8 | 44 of 45 | 5.0% | 36.2% |
| Last 8 quarters (2024Q4 to 2026Q3) | 6 of 8 | 10.7% | 34.6% |
| Last 8, only the 3 not seen before freezing | 3 of 3 | 11.2% | 45.9% |

"Hardest simple forecast" here is the average of the same quarter one and two years ago. It was picked on the quarters before the last 8, where it missed by 37%: Millat's sales swing hugely from quarter to quarter, with tax changes, farm subsidy schemes and harvests. Against every other simple forecast the method also won at least 50 of 56 quarters outside 2020 to 2023.

**Why it works.** PAMA's number is Millat's own factory dispatches of tractors, and tractors were 85% to 96% of its sales. Units move far more than price (quarterly units ranged from 2,177 to 13,500), and last quarter's change in sales per tractor carries price rises and tax changes forward.

## Why only caution

1. **Seen quarters.** The idea scout saw Millat's quarters from July 2025 to September 2026 before the method was fixed: 5 of the last 8. Only 3 of the last 8 are clean (all won), and the rules ask for a clean 8. Eneva and Adani Power, with 3 seen quarters each, were held at caution for the same reason.
2. **One last-8 win hangs on a merger restatement.** Millat merged with Millat Equipment from January 2024 and restated its July to September 2024 sales from 7,825 to 7,996 PKR m. By the frozen rule (half year less the first-printed first quarter), October to December 2024 carries that 171m. The method won that quarter by 0.1 point. On the quarter figure the company printed, it loses. That makes the last 8 5 of 8, exactly on the bar, and 49 of 53 outside 2020 to 2023.
3. **The lead is assumed, not measured.** PAMA's posting dates could not be measured for past months: guessed file names returned "not found", and the Wayback Machine was offline. The test assumes PAMA posts on the 10th of the next month. The one measured posting was November 2026, on 12 December (the file was made on 11 December).
   - For June and December quarters the lead is long whatever the posting day: about 2 months and 5 weeks.
   - For March and September quarters the results come 11 to 19 days after the 10th. Every count holds if PAMA posts by the 20th; at the 21st, two quarters lose their lead. Using only the first two months of the quarter (a side form) does not work: 26 of 47.

## Checks (`checks.py`, `checks_output.txt`, and the three independent reviews)

- **Figures.** Two independent extractions of all 76 Millat reports agree on every figure. A reviewer re-read the scanned annual reports (2008, 2009, 2012), the scrambled half year to December 2013 and the merger years, and found no error. All 228 workbook months were re-derived, plus July to November 2026 from the November PDF. The figures are sales, not production, and Millat's line, not Al-Ghazi's (Fiat).
- **Future data.** About 35 publication dates were checked against the reports. Every company figure used was public before its forecast date.
- **PAMA revisions.** PAMA's yearly workbook may hold revised figures; whether the first prints differed is unverified. With 5% random noise on monthly units, all bars hold in 96% of trials; with 10%, in 82%.
  - The company's own tractor counts match PAMA within about 120 units in almost every quarter.
  - The exceptions are July to September 2008 (PAMA 507 lower) and a 465-unit timing shift between the December 2025 and March 2026 quarters. Neither changes a count.
- **Side forms.**
  - Without the price-per-tractor adjustment (drift = 1): 48 of 53, last 8 6 of 8, a little sturdier on the merger quarter.
  - Two months only: fails (see above).
- **Misses are larger lately.** The last 8 average 10.7% against 5.0% before, and 6 of the 8 are under. This fits the merger and export sales (5.8bn in the half year to December 2025) changing sales per tractor. A live forecast should be read as a range of about ±10 to 20%.

## Data

- `units_monthly.csv`, built by `units.py`: PAMA's yearly workbook (sheets July 2007 to June 2026), plus July to November 2026 from the November 2026 PDF. That PDF is read by row position, because its labels sit a row away from their numbers.
- `reported.csv`, built by `build_reported.py`: quarterly unconsolidated net sales as first published, from Millat's own reports on millat.com.pk (`data/reports/`), two extractions in `extraction/`. Second, third and fourth quarters are the cumulative figure less the previous one.
  - The annual report for the year to June 2021 is missing from the site. Its figure comes from the next year's comparative, inside 2020 to 2023.
- `score.py`, `score_first_run.txt`, `periods.csv`, `scores.csv`.

## Next step

Forward test of October to December 2026: `forecast_live.py` is scheduled for 21 January 2027. It saves PAMA's December PDF with its posting time and appends the forecast to `live_forecasts.csv`. A dry run on October to December 2025 reproduced the scored forecast exactly (18,778.8 PKR m). PAMA's December figure should appear around 10 to 15 January 2027 and Millat's half-year results around mid-to-late February 2027. Saving PAMA's quarter-end PDFs on the day they appear would also measure the lead. Three clean quarters forward (December 2026, March and June 2027) would settle whether it is worth building.
