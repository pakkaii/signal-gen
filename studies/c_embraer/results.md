# Embraer: quarterly Commercial Aviation revenue from its own jet deliveries (22 December 2026)

**Question.** Embraer, the Brazilian planemaker, announces how many commercial jets it delivered each quarter, by model, some weeks before it reports revenue. Revenue from commercial jets comes mostly from deliveries. Do the delivery counts forecast its Commercial Aviation revenue? This is the method that worked for Airbus and Boeing.

**Short answer: build with caution, close to worth building.**
- The method fixed in advance beat the hardest simple forecast in **33 of 43 quarters outside 2020 to 2023 (77%)**. Its average miss was **7.0% against 18.9%**.
- Before the last 8 quarters it won 28 of 35 (80%).
- On the numbers it passes, and the frozen rules would call it worth building. It is held one step lower for three reasons:
  - The last 8 are exactly 5 of 8, so any single flipped win fails that bar.
  - Only 3 of the 6 unseen quarters among the last 8 were won.
  - Lately the forecast runs low.

These are forecasts of a reported figure, not investment advice.

**The method** (frozen before any figure was collected):
- revenue = (jets delivered this quarter, weighted by size) × last year's revenue per weighted jet for the same quarter.
- Weights: the smaller E170 and E175 count 1; the larger E190, E195 and the E2 models count 1.4, roughly their list prices against an E175.

| Against 'same quarter a year ago' (the hardest simple forecast) | Won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023 (2012 to 2026)** | **33 of 43** | **7.0%** | **18.9%** |
| Before the last 8 | 28 of 35 | 7.5% | 20.2% |
| Last 8 (2024Q4 to 2026Q3) | 5 of 8 | 5.0% | 12.8% |
| Last 8, the 6 not seen before freezing | 3 of 6 | 4.3% | 11.3% |
| All quarters, 2012 to 2026 | 49 of 59 | 6.3% | 34.1% |

Against the other simple forecasts it also won at least 35 of 42 outside 2020 to 2023. The three last-8 losses are quarters where "same as a year ago" happened to be almost exact, because deliveries were flat (misses of 0.6% to 4.1%).

## How it was collected

- **Revenue and deliveries come from Embraer's quarterly earnings releases**, read through the owner's Quartr connection. Two independent readings agree on every figure for 63 quarters (2011 to 2026).
- **Embraer's own delivery releases**, published 2 to 52 days after each quarter, could not be read by script: embraer.com's terms forbid copying or downloading its content.
  - The counts were therefore taken from the earnings release.
  - A reviewer checked 8 quarters (2012 to 2026) against press coverage of the delivery releases: same counts and model splits every time.
- **From late 2024 the releases give only E1 and E2 counts.** E1 is now only the E175 (confirmed by press for 5 quarters), so the weights still apply exactly. One release (Q1 2026) contradicts itself; the text, confirmed by later releases and the delivery release, is used.
- **Results dates** are the dates printed in the releases. Q2 2022 is dated to its original release (4 August 2022); Quartr holds only a November reissue, whose revenue line did not change.

## Checks (`checks.py` → `checks_output.txt`; two independent reviewers)

- **2018 segment break.** In 2018 Embraer moved aircraft services out of Commercial Aviation into a new segment. The 2018 forecasts therefore compare against a 2017 base that included services, and missed by 21% to 36%. Without 2018: 30 of 39 (77%), miss 4.8% against 14.7%.
- **Weights.** The result holds for any weight from 1.0 to 1.6 (33 to 36 of 43). It fails at 2.0.
- **Margins.** No win is within 2 points, so two wins could flip and 70% would still be met.
- **Lead (corrected 22 Dec 2026, after the business-jet test looked up the dates).** An earlier version said the delivery releases came 10 to 22 days after the quarter. They came 2 to 52 days after it, and 16 were later than day 22 (2018Q4 to 2020Q1, 2020Q4, 2021Q1, 2021Q4 to 2023Q4). With the true dates no quarter loses its lead and no win changes: still 33 of 43. Dates and links: `../c_embraer_exec/extraction/`. Results come 3 to 12 weeks after the quarter.
  - Every count is unchanged if the release came as late as day 22.
  - At day 25 it is 32 of 43, still a pass.
  - The shortest lead was 2 days (early 2021); outside 2020 to 2023 it was 8.
- **Noise.**
  - Moving a jet between the two weight groups in half the quarters changes nothing (100% of trials keep every bar).
  - Adding or removing a jet in half the quarters keeps the bar outside 2020 to 2023, but not always the 5-of-8: the bar outside 2020 to 2023 held in 92% of 1,000 trials and before the last 8 in 99%, but the last 8 kept 5 of 8 in only 69%.
- **One-sided recent misses.** In the last 8 the forecast was too low 7 times (average −4.7%). Revenue per jet is drifting up, and the year-ago ratio lags it.
- **Side forms (never chosen).**
  - Plain delivery counts: 33 of 43, miss 7.5%.
  - Last quarter's ratio: 32 of 43, miss 6.0%, and 6 of the last 8.
- **No future data.** Every input was published before the forecast date, and every lead is positive.

## Next step

**Forward test, quarter by quarter.** Embraer's delivery release for October to December 2026 should come in early January 2027, and results in late February or March.
- The delivery release cannot be fetched by script (embraer.com terms). Its two numbers (E1 and E2 jets delivered) can be read by the owner from the release or press coverage and entered by hand.
- A re-score after four more quarters (2026Q4 to 2027Q3) would settle whether it is worth building.

## Files

- `frozen_choices.json`;
- `extraction/` (two Quartr readings, with the Quartr page link per figure);
- `build_reported.py` → `reported.csv`;
- `score.py` → `periods.csv`, `scores.csv`, `score_first_run.txt` (first run, not edited);
- `checks.py` → `checks_output.txt`.

## Forward test (set up 22 Dec 2026, before October-December 2026 ended)

The frozen method is unchanged. [forecast_live.py](forecast_live.py) takes the quarter's delivery counts typed in by hand from Embraer's delivery release (embraer.com's terms forbid scripted copying): `forecast_live.py 2026Q4 --e1 N --e2 N --posted YYYY-MM-DD --source "..."`. It refuses to save before the quarter ends, after the quarter's results are in reported.csv, or over a row already saved, and appends to `live_forecasts.csv`.

For 2026Q4 the forecast will be (E1 + 1.4 x E2) x 974 / 39.2, US$m; "same quarter a year ago" (the hardest simple forecast) is 974. Dry runs with the counts already in reported.csv reproduce the scored forecasts: 2025Q4 986.0 (actual 974), 2026Q1 285.8 (293), 2026Q2 602.1 (625), 2026Q3 647.4 (696).

A one-off scheduled run on 23 Jan 2027 looks for press coverage of the delivery release and prepares the command; the owner checks the counts against Embraer's release and saves it. Embraer's Q4 results are expected late February or early March 2027.
