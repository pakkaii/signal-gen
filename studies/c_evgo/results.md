# EVgo: do the government's charger listings forecast EVgo's reported stalls?

## Verdict

**build with caution:** the Station Locator count beat the simple forecast on average (gross new stalls: average miss 100 against 113, won 9 of 13 quarters), but not reliably, and a check against counts as they stood at the time did worse than the simple forecast (won 5 of 8, average miss 52 against 47).

## What was tested

- **Figure:** EVgo's DC fast-charging stalls in operation at quarter end, and new stalls added in the quarter, from its quarterly releases, Q2 2021 to Q3 2026. A "stall" is one parking space with a fast charger. The totals include eXtend stalls (stalls EVgo builds and runs for partners, mainly at Pilot and Flying J travel centres) and, from Q4 2024, its fleet-only stalls.
- **Signal:** EVgo DC fast ports in the US Department of Energy's Alternative Fueling Station Locator with an open date on or before each quarter end. A "port" is one charger connection that can serve one car at a time, so it should equal a stall.
- **Periods:** 17 quarterly changes in stalls in operation and 19 quarters of new stalls with a signal. After 6 quarters for fitting, 11 and 13 quarters were tested.

## Data used

- **Alternative Fueling Station Locator** (CSV Name), API `https://developer.nlr.gov/api/alt-fuel-stations/v1.json` with `DEMO_KEY` and network `eVgo Network`, all statuses. Downloaded 20 Nov 2026: 1,219 stations and 5,441 DC fast ports. NREL was renamed in 2025, and the old developer.nrel.gov address no longer resolves.
- **NREL quarterly reports "EV Charging Infrastructure Trends"**, Q2 2021 to Q2 2024. This is an outside source, published from the same Station Locator: https://afdc.energy.gov/fuels/electricity-infrastructure-trends. The reports give no EVgo port count, only EVgo's share of public DC fast ports (to 0.1%) and the national total. Multiplying the two gives a count as it stood at the time, accurate to about ±15 ports. The values are in `data/nrel_trends_evgo.csv`.
- **EVgo's figures** (outside source): the SEC earnings releases (EX-99.1), with one URL per row in `reported.csv` and `reported_new_stalls.csv`. Q1 2022 stalls in operation were never disclosed. Q2 and Q3 2022 counts appeared only a year later, as "~1,900" and "2,100+". Most "new stalls" figures are worded "more than N".

## Method

1. Counted ports per quarter end from today's snapshot (`analyse.py`).
2. Took the change in that count over each quarter.
3. Fitted reported change = a + b × port change on earlier quarters only, refitting each quarter (an "expanding window").
4. Simple forecast: the same as last quarter's reported figure.
5. Repeated the test using only quarters after 2023.
6. Point-in-time check: compared the change in the counts from the NREL reports with the reported change.

## Results

| Test | Quarters tested | Signal won | Average miss, signal vs simple (stalls) | Correlation of signal and figure |
|---|---|---|---|---|
| New stalls, all quarters | 13 | 9 (69%) | 100 vs 113 | 0.70 |
| New stalls, without 2020 to 2023 | 5 | 3 | 105 vs 152 | 0.63 |
| Net change in stalls, all quarters | 11 | 6 | 122 vs 127 | 0.54 |
| Net change, without 2020 to 2023 | 5 | 2 | 122 vs 172 | 0.48 |
| Point-in-time counts, 2021 to mid-2024 (no fit) | 8 | 5 | 52 vs 47 | 0.47 |

Levels:

| | Count ÷ reported stalls |
|---|---|
| Today's snapshot | 0.37 to 0.61 (2021 to mid-2024) |
| NREL reports at the time | 0.98 to 1.10 |

At the time the database matched EVgo's figure closely. Today's file has lost most of the history.

## Why today's snapshot biases a backtest

- **Removed stations are missing.** EVgo has retired hundreds of old 50 kW stalls (about 160 in 2022, 100 in Q2 2025, 175 in Q2 2026). They are no longer in the file. That is why the snapshot count for mid-2021 is 575 against 1,548 reported. Past levels look too low, and so do the gross additions of earlier years.
- **Open dates were rewritten in bulk.** 119 existing stations carry the open date 14 Dec 2024 (580 ports), 64 carry 25 Jul 2025 (324 ports), and 134 carry 7 Mar 2018. As a result Q4 2024 shows 971 new ports against about 480 reported. Re-dating moves old ports into a single quarter, which creates false spikes.
- **Late entries look on time.** A station logged weeks after it opened now shows its true date, although a reader at the time would not have seen it. This flatters the backtest.

Taken together, the snapshot test is not a clean test of what could have been known at the time. The point-in-time check, which avoids these problems, did no better than the simple forecast.

## Lead

- The Station Locator updates daily, and EVgo sends data through a live feed (the NREL reports call it OCPI). The count is in effect complete at quarter end.
- EVgo reports 32 to 89 days after quarter end, typically 40. Its Q4 figures come latest, at 62 to 89 days.
- The only earlier company disclosure found is a preliminary release of 17 Jan 2024. It gave "over 3,500 stalls in operation or under construction", which is a different measure. Releases between quarters repeat the last reported count.
- So the lead is real, about 40 days.

## Limits and next steps

- The signal is worth building only if it is stored live: save the API reply each quarter end, so that later revisions cannot rewrite history. After about 8 stored quarters, rerun this test on the stored counts.
- Net change is hard to forecast, because the timing of EVgo's legacy-stall removals is lumpy and the snapshot cannot see removals at all.
- Small samples: only 5 quarters could be tested after 2023.
- A free registered NREL key would allow more calls, but `DEMO_KEY` was enough here, since one call returns all EVgo stations.
- Scripts: `get_data.py`, `make_reported.py`, `analyse.py`.
