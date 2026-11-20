# Far East Hospitality Trust: does Singapore's monthly hotel data forecast the trust's RevPAR?

## Verdict

**skip:** using only the months published before the trust reports, the citywide hotel figure won 14 of 32 normal-time quarters against the simple forecast, and its average miss was larger (4.3 against 4.0 percentage points). Even with the full quarter, which usually comes out a day or more after the trust reports, it only roughly ties (18 of 32, 3.6 against 4.0).

## What was tested

- **Figure:** the trust's quarterly RevPAR (revenue per available room: room income divided by all rooms available, occupied or not) for its Singapore hotels, and its change on a year earlier.
- **Signal:** citywide RevPAR for all gazetted (licensed) Singapore hotels: room revenue divided by available room nights, for the quarter's months, against the same months a year earlier.
- **Periods:** 50 reported quarters, Q1 2014 to Q3 2026 (Q2 2026 not found). Forecasts tested from Q2 2014 to Q1 2026: 48 quarters, 32 of them outside 2020 to 2023.

## Data used

- **data.gov.sg** (CSV Name): "Hotel Statistics, Monthly" from the Singapore Tourism Board, January 2008 to September 2026, via `https://data.gov.sg/api/action/datastore_search?resource_id=d_8e62605f0c1c948702b6ea0fe45242d3`.
- **SingStat Table Builder** (CSV Name): the same table is M550081. Its API refused Python's plain request (HTTP 403), so I did not use it for data. I read its metadata page once with WebFetch to get the update date (https://tablebuilder.singstat.gov.sg/api/table/metadata/M550081).
- **The trust's own documents** (outside source, its investor site https://feht.listedcompany.com/newsroom.html/cat/7773): press releases, quarterly business updates and results presentations, 2014 to 2026. Each value's URL is in `reported.csv`.
- **Not used:** visitor arrivals (SingStat M550001 was updated the same day as the hotel table and to the same month, so it adds no lead), and Changi Airport traffic (its site refuses automated readers).

## Method

1. `get_data.py` downloads the hotel table and the trust's results PDFs. `parse_reported.py` holds each quarter's RevPAR and the trust's stated year-on-year change, and checks a quoted phrase for each in the source text. Since 2020 the trust reports 2Q and 4Q mostly as half-years, so six of those quarters come from quarterly charts in later presentations. Where no change is stated, it is worked out from the levels.
2. **Before-release signal:** a month counts only if it ended at least 7 weeks before the trust's first release (the CSV warns the data can take that long). In practice that means the first two months.
3. Other versions: each month out 31 days after it ends (the one lag I could observe), and the full quarter (hindsight).
4. Forecasts: "trust's change = city's change", and a straight line fitted on earlier quarters only (at least 8). Simple forecast: "same year-on-year change as last quarter".

## Results

Forecast "trust's change = city's change". Misses are in percentage points (pp) of year-on-year change.

| Signal version | Quarters | Signal closer | Average miss: signal vs simple | Correlation |
|---|---|---|---|---|
| Before release, all | 48 | 22 of 48 | 13.8 vs 11.0 | 0.79 |
| Before release, without 2020-2023 | 32 | 14 of 32 | 4.3 vs 4.0 | 0.49 |
| Lag of 31 days, without 2020-2023 | 32 | 17 of 32 | 4.0 vs 4.0 | 0.55 |
| Full quarter (hindsight), all | 48 | 25 of 48 | 13.7 vs 11.0 | 0.76 |
| Full quarter (hindsight), without 2020-2023 | 32 | 18 of 32 | 3.6 vs 4.0 | 0.63 |

The fitted line did worse: 10 of 24 before release without 2020 to 2023 (average miss 4.4 against 3.6), and 14 of 24 with the full quarter (3.7 against 3.6).

Why it misses: the trust's mid-priced hotels often move differently from the city total. In 2025 the city's first-two-month figure ran from -1.6% to +12.9%. The trust's fell 4.3% to 6.0% in the first three quarters and rose only 0.7% in the fourth, so the signal was too high in all four quarters. Big concerts and events lift the luxury and large hotels most. During 2020 to 2022 the trust's hotels were on fixed rents and government contracts, so they barely followed the city (Q2 2021: city +112%, trust -19%).

## Lead

- The trust's first release comes a median of 30 days after quarter end (range 25 to 55): business updates for Q1 and Q3 at the end of April and October, half-year results at the end of July, full-year results in mid-February.
- SingStat shows the September 2026 hotel figures added on 30 October 2026. The trust's Q3 2026 update came out on 29 October 2026. So the quarter's last month arrives about a day after the trust reports, or later. Only the first two months are known ahead, and with them the signal does not beat the simple forecast.
- I could not find the past release dates of the hotel table. The 7-week rule is the cautious assumption, and the 31-day version gives almost the same result.
- The trust gives no monthly figures before its updates.

## Limits and next steps

- The free table gives only the all-hotel total and three size groups, not hotel tiers. The Tourism Board's mid-tier figure, which the trust itself quoted until about 2016, would match better, but I did not find it as a free monthly series.
- Six quarterly values (Q2 2020, Q4 2020, Q2 2021, Q2 2022, Q4 2023, Q4 2024) were read from chart labels in later presentations. They were matched to quarters by checking them against stated quarters and half-year averages. Q2 2026 is missing.
- The trust's portfolio changed a little over time (hotels added, a Japanese hotel from 2025, which is excluded here).
- Quarter by quarter numbers: `comparison.csv`. Full printout: `analyse_output.txt`.
