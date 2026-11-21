# Landstar System: do truck prices and freight shipments forecast truck revenue per load and loads?

## Verdict

**skip:** the signals move with Landstar's figures, but they forecast them no better than "same year-on-year growth as last quarter". The small edge over all years (5.6 against 5.9 points for revenue per load, 4.0 against 4.5 for loads) comes only from 2020 to 2023. Without those years the signal loses on both figures. Landstar also gave its own quarter-to-date figures before the signal was complete in 11 of 47 quarters.

## What was tested

- **Figures:** year-on-year growth of Landstar's total truck revenue per load and total truck loads, Q4 2014 to Q3 2026 (48 quarters). Forecasts were tested from Q1 2017 (38 to 39 quarters), after 8 quarters of fitting. As an extra, loads hauled by BCOs (independent owner-operators) and by brokerage carriers (other firms Landstar hires) were tested separately.
- **Signal for revenue per load:** the BLS producer price index (a monthly government price index) for long-distance truckload general freight trucking, series PCU484121484121. **This replaces DAT Trendlines.**
- **Signal for loads:** the Cass Freight Index, shipments: freight bills paid through Cass, a payment processor.

## Data used

| Source | What | In CSV? |
|---|---|---|
| Landstar 8-K exhibits, [SEC EDGAR](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=853816&type=8-K) | Earnings releases 2015 to 2026 and mid-quarter updates | Yes, "SEC EDGAR APIs" |
| [BLS API v1](https://api.bls.gov/publicAPI/v1/timeseries/data/), no key | The PPI, monthly, 2004 to Oct 2026 | Yes, "BLS data" |
| [ALFRED](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=FRGSHPUSM649NCIS&vintage_date=2022-04-19) (FRED's archive of past versions) | The PPI and Cass shipments (FRGSHPUSM649NCIS), each as it stood the day before every Landstar 8-K | Yes, "FRED" |

**Sources rejected:** DAT's terms forbid any "automated means", and its free page shows only 12 months. Cass's own site forbids robots and has no data file. FRED carries the Cass series instead, back to 1999 in its past versions.

**Terms:**
- BLS data are public. The API allows 25 requests a day; that limit was hit, so the first run's file was kept. It matches FRED's copy exactly.
- SEC EDGAR is free within its fair-access limits.
- FRED allows personal, non-commercial downloads. It bars excessive scraping and storing its content. The Cass series is Cass's copyright, so any use beyond personal use needs Cass's permission.
- A regular build should use FRED's free API key (registration needed, not done here) and ask Cass.

## Method

1. Took "Total truck transportation" revenue, loads and revenue per load for the quarter, and the prior-year quarter printed in the same release. Q4 2016 and Q4 2022 had 14 weeks, so their loads were scaled by 13/14.
2. Release date: the earliest 8-K that gave the figures away (a mid-quarter update or preliminary results), otherwise the earnings release.
3. Signal growth: the quarter's months published by the day before that date, against the same months a year earlier.
4. Main model, using changes because Landstar's levels differ from the market's: change in figure growth = a + b × change in signal growth. The line was fitted on earlier quarters only. A first model on levels lost and is shown for comparison.
5. Simple forecast: last quarter's year-on-year growth.

## Results

Miss is the average gap between forecast and actual growth, in percentage points. A t above about 2 would suggest more than luck.

| Figure | Years | Quarters | Signal closer | Signal miss | Simple miss | t |
|---|---|---|---|---|---|---|
| Revenue per load | all | 39 | 22 (56%) | 5.6 | 5.9 | 0.4 |
| Revenue per load | without 2020-23 | 23 | 12 (52%) | 5.5 | 4.9 | -0.6 |
| Loads | all | 38 | 18 (47%) | 4.0 | 4.5 | 0.7 |
| Loads | without 2020-23 | 23 | 11 (48%) | 2.7 | 2.4 | -0.7 |
| Revenue per load, levels model | all | 39 | 19 (49%) | 8.1 | 5.9 | -2.4 |
| Loads, levels model | all | 38 | 11 (29%) | 6.6 | 4.5 | -1.8 |

- **Correlation:** signal growth against figure growth is 0.73 for revenue per load and 0.78 for loads. For quarter-to-quarter changes, which the forecast needs, it is 0.47 and 0.80, but only 0.25 and 0.30 without 2020 to 2023.
- **Dating by the earnings release** instead changes little. Loads come out 3.6 against 4.6 (t 1.4), but the signal is still closer in only 48% of quarters without 2020 to 2023.
- **Split:**
  - BCO loads tie, 4.1 against 4.1.
  - Brokerage loads come closest to working: closer in 23 of 37 quarters, 4.8 against 5.9 (t 1.6). Without 2020 to 2023 they tie, 3.8 against 3.9.
  - The split revenue per load figures behave like the total.

## Lead

- **When Landstar reports:** a median of 25 days after the quarter ends (19 to 43 days; Q1 2025 was delayed to 13 May).
- **When the signal is complete:**
  - By the day before the release, the PPI had all three months in 44 of 47 quarters and Cass in 46 of 47.
  - From 2022, both were complete 14 days after quarter end in 13 of 19 quarters. By 21 days, Cass was complete in 19 of 19 and the PPI in 17 of 19.
  - So the lead is about 5 to 10 days.
- **Landstar published first in 11 quarters.** Each time an 8-K gave quarter-to-date truck loads and revenue per load, a median of 31 days before the quarter ended:
  - 2016-03-29: loads +4%, revenue per load -10%
  - 2018-04-03: +11% and +21%
  - 2020-09-09 and 2020-11-17
  - 2021-05-28, 2021-08-17 and 2021-11-30: +20 to 22% and high teens
  - 2022-02-28: +24% and +27%
  - 2023-05-23: -16 to -18% and -14 to -16%
  - 2025-04-02: about -4% and about flat
  - 2026-01-21, preliminary Q4 2025: about -1% and +1%

  The 2019 updates gave no numbers. These quarters use the 8-K date in `reported.csv`.
- **Other early guidance:** every earnings release also gives ranges for next quarter's loads and revenue per load, and 22 releases describe the new quarter's first 3 to 4 weeks.

## Limits and next steps

- National price and shipment indexes only partly match Landstar's mix, which is heavy on flatbed.
- Calendar months do not line up exactly with Landstar's fiscal weeks.
- The real benchmark is Landstar's own guidance, which is stronger than the simple forecast. A signal that cannot beat the simple forecast will not beat the guidance.
- Scripts: `get_data.py`, `build_reported.py`, `lead.py`, `analyse.py`. Output is in `data/analyse_output.txt`.
