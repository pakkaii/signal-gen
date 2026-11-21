# ADP: does US payroll employment forecast "pays per control"?

## Verdict

**Build with caution:** BLS private payroll growth, plus last quarter's gap to ADP's figure, halves the miss of "same as last quarter" over 48 quarters (0.51 against 1.02 points). The whole gain comes from the 2020 to 2023 swings. Without those years it is no better (0.29 against 0.28 points, 13 of 32 wins), and since mid-2024 it won 2 of 9. ADP's own National Employment Report does as well as the BLS signal but not better, so the verdict is not "no lead".

**Recorded in `ideas.csv` as skip (review note, 21 Nov 2026).** The signal's whole gain comes from 2020 to 2023. Without those years it loses to "same as last quarter" (13 of 32 quarters, 0.29 against 0.28 points), and since mid-2024 it won 2 of 9. Landstar showed the same pattern and was recorded as skip, so ADP is too. Over all 48 quarters it won only 24.

## What was tested

- **Figure:** ADP's US pays per control growth: the year-on-year change in the number of employees paid at the same set of existing clients. Every fiscal quarter from Dec 2013 to Sep 2026 (52 quarters) is in the earnings release (8-K exhibit 99.1). The figure is given to one decimal up to Jun 2020 and as a whole percent from Sep 2020 ("approximately flat" for Sep 2025). Forecasts were tested from Sep 2014 (49 quarters). Fiscal years end on 30 June.
- **Signals:** BLS private payrolls; ADP's National Employment Report (NER), total and small establishments; Treasury withheld taxes. Also ADP's own fiscal-year guidance.

## Data used

- **ADP 8-Ks** (outside the CSV): all 133 from 2014 to 2026, SEC EDGAR (CIK 8670); none between earnings mentions pays per control. See `reported.csv` and `data/guidance.csv`.
- **BLS data / FRED** (CSV Names): USPRIV (CES private payrolls) from ALFRED (https://alfred.stlouisfed.org/series?seid=USPRIV) as it stood the day before each release; the BLS API v1 had hit its daily limit.
- **Small-business BLS version:** none timely. CES has no firm-size split; Business Employment Dynamics comes about seven months after the quarter (Q1 2026 on 28 Oct 2026).
- **ADP NER** (outside the CSV; ADP's own disclosure, with Stanford's Digital Economy Lab): from ALFRED (NPPTTL to Apr 2022; ADPMNUSNERSA and the 1-49 employee series from Aug 2022), marked "Copyrighted: Citation Required" (Automatic Data Processing, Inc., via FRED). ADP's site terms bar automated collection, so nothing came from adp.com.
- **US Treasury Fiscal Data** (CSV Name): Daily Treasury Statement withheld taxes, 2013 to Nov 2026 (Table IV to 13 Feb 2023, then Table II "Taxes - Withheld Individual/FICA"; no visible break).
- **Revelio Labs:** skipped; its terms bar automated downloads and its site refused the request (HTTP 429).

## Method

1. Each signal is year-on-year growth of the quarter's average monthly level, using only data published the day before ADP's release.
2. Three links per signal: **gap** (signal growth plus last quarter's gap between ADP and the signal), **change** (last quarter's figure plus the fitted response to the signal's change) and **level** (fitted line). The fits use earlier quarters only and need at least 8.
3. Guidance: the midpoint of the fiscal-year outlook from the previous release, and the rest-of-year rate it implies.
4. 14 versions in all, compared with "same as last quarter" (the harder simple forecast here: 1.02 points against 2.78 for "same as a year ago"). Also counted: how often each forecast, rounded the way ADP rounds, hits the figure exactly.

## Results

Wins against "same as last quarter"; misses are average absolute misses in percentage points (simple forecast in brackets).

| Version | All quarters | Without 2020-23 | Sep 2014-Mar 2020 | Jun 2020-Dec 2023 | Last 10 quarters |
|---|---|---|---|---|---|
| BLS gap | 24 of 48, 0.51 (1.02) | 13 of 32, 0.29 (0.28) | 12 of 23, 0.26 (0.28) | 10 of 15, 0.99 (2.63) | 2 of 9, 0.39 (0.33) |
| NER gap | 24 of 48, 0.50 (1.04) | 14 of 33, 0.34 (0.31) | 12 of 23, 0.25 (0.28) | 10 of 14, 0.91 (2.82) | 2 of 10, 0.54 (0.40) |
| BLS change | 20 of 43, 0.57 (1.11) | 9 of 27, 0.32 (0.29) | 8 of 18 | 10 of 15 | 2 of 9, 0.38 (0.33) |
| Guidance midpoint | 17 (+10 ties) of 49, 1.17 (1.02) | 12 (+9 ties) of 33, 0.35 (0.31) | | | 2 (+4 ties) of 10, 0.55 (0.40) |
| Withheld tax change | 19 of 42, 1.40 (1.15) | 12 of 26, 0.48 (0.33) | | | 4 of 10, 0.52 (0.40) |
| NER small firms gap | 6 of 17, 0.65 (0.53) | 3 of 11 | | | 3 of 10, 0.63 (0.40) |

- **Against the guidance midpoint**, BLS gap won 29 of 48 (0.51 against 1.18), but only 14 of 32 without 2020-23 (0.29 against 0.35).
- **Exact hits on the rounded figure:** BLS gap 14 of 48 and "same as last quarter" 12 of 48. In the last 10 quarters both got 6 of 9; guidance got 4 of 10.
- **Correlation of quarterly changes** with the change in pays per control: BLS 0.96 overall but 0.15 without 2020-23; NER 0.97 and -0.03; withheld tax 0.66 and -0.04.
- **Withheld tax is noisy:** its growth moves 5.9 points from quarter to quarter, against 3.1 for BLS. In 2014-19 the figures were 3.0 against 0.08, because of withholding-table changes, tax-deadline shifts and bonus timing.
- Other versions (level fits, NER change, implied guidance) did worse; see `analyse_output.txt`.

## Lead

- BLS payrolls are complete 1 to 10 days after the quarter (median 5); ADP reports 19 to 28 days later (median 26), close to the idea's 23. Exception: in the 2025 shutdown, September payrolls came after ADP's 29 Oct 2025 release.
- ADP's own NER is complete 1 to 8 days after the quarter (median 3), about two days earlier. It forecasts no better than BLS, but everyone sees it.
- The fiscal-year guidance comes about 62 days before each quarter ends.

## Limits and next steps

- The figure is rounded to whole percent and moves by 0 or 1 point in normal quarters, so "same as last quarter" is very hard to beat. The signal is only useful when the labour market turns sharply.
- The NER and BLS figures are public and widely watched, so any edge is shared with the whole market.
- Only 17 quarters of the small-establishment NER exist.
- Next: test the size of a turn (for example, a BLS change of more than 1 point) as a trigger, rather than forecasting every quarter.
