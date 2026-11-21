# Port of Tauranga: do ship tracking or Stats NZ port trade forecast containers and tonnes?

## Verdict

**skip:** IMF PortWatch does not beat the simple forecasts for TEUs or tonnes (tonnes 5 of 9 halves, 3 of 5 outside 2020-23; its tonnes barely move with TEUs, correlation 0.18), and Stats NZ port trade does not forecast TEUs. Stats NZ gross weight for total trade tonnes is **promising but too few quarters to trust:** 10 of 17 halves (miss 3.6 against 4.4 points), 6 of 9 outside 2020-23.

## What was tested

- **Figures:** year-on-year growth in container volume (TEU, one 20-foot box) and total trade (tonnes).
  - H1 (Jul-Dec) is released in February. H2 (Jan-Jun) is the full year minus H1, released in August. 26 halves, FY2014 to FY2026.
  - First quarters (Jul-Sep): 11 October trading updates, FY2017 to FY2027. These are the only interim updates; there are no monthly or Q3 figures.
- **Signals:**
  - PortWatch: tonnes (all ships, container ships) and port calls (all, container), 2019 on.
  - Stats NZ: export plus import gross weight, weight without logs, and value at "Tauranga Seaport", 2015 on.

## Data used

- **Company releases** (outside the CSV) from its own site: the WordPress feed, which robots.txt allows and the disclaimer does not restrict, and 37 report PDFs for exact tonnes. All values are in `reported.csv`. Q1 FY2017 comes from a NZ Herald report (outside source, URL in `reported.csv`).
- **IMF PortWatch** (CSV Name): Tauranga (port1278), daily, 1 Jan 2019 to 13 Nov 2026. https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Ports_Data/FeatureServer/0
- **Stats NZ "HS10 by country by port"** (outside source; not in `open-signal-sources.csv`): monthly, Jan 2015 to Oct 2026, licence CC BY 4.0. Publication dates come from 38 monthly release pages (2017 on). https://www.stats.govt.nz/large-datasets/csv-files-for-download/overseas-merchandise-trade-datasets/

## Method

1. Growth of each figure and each signal against the same period a year earlier.
2. Signal forecasts:
   - **fit:** figure growth = a + b × signal growth, fitted on earlier periods only (at least 4).
   - **direct:** figure growth = signal growth.
   - **H1+Q1:** half the company's Q1 growth plus half the fitted Oct-Dec forecast.
3. Simple forecasts:
   - **S1:** same growth as last half.
   - **S0:** same as a year ago (zero growth).
   - **SQ:** H1 only, same growth as the October Q1 update.

   The verdict uses the harder one: SQ for H1 tonnes, S1 for H1 TEUs, and S1 or S0 for H2.
4. 70 versions were tried: 2 figures × 7 signals × 5 forecasts.

## Results

Wins out of halves tested, then average miss in percentage points, signal against the harder simple forecast:

| Figure, signal | All | Without 2020-23 | Last 8 |
|---|---|---|---|
| Tonnes, Stats NZ weight (fit; H1 with Q1) | 10/17, 3.6 v 4.4 | 6/9, 2.9 v 4.0 | 7/8, 1.6 v 3.7 |
| Tonnes, Stats NZ weight (direct) | 12/19, 4.3 v 4.3 | 6/11, 5.7 v 3.8 | 6/8, 2.4 v 3.7 |
| Tonnes, PortWatch tonnes (fit) | 5/9, 2.8 v 3.4 | 3/5, 2.4 v 4.0 | 5/8, 2.2 v 3.7 |
| Tonnes, PortWatch calls (fit) | 5/9, 3.7 v 3.4 | 3/5, 4.0 v 4.0 | 5/8, 3.4 v 3.7 |
| TEU, PortWatch container tonnes (fit) | 2/9, 6.2 v 4.9 | 1/5, 5.7 v 4.0 | 2/8, 6.1 v 4.8 |
| TEU, PortWatch calls (fit) | 5/9, 5.1 v 4.9 | 3/5, 4.3 v 4.0 | 4/8, 5.1 v 4.8 |
| TEU, Stats NZ weight (fit) | 7/17, 6.4 v 3.9 | 4/9, 5.6 v 3.2 | 4/8, 5.8 v 4.8 |

For PortWatch, "without 2020-23" means 2024-26 only. Every version is in `analyse_output.txt`.

**Tracking (correlation of half-year growth):**
- PortWatch tonnes: 0.75 with tonnes, 0.18 with TEUs.
- PortWatch container tonnes and container calls: 0.25 with TEUs.
- Stats NZ weight: 0.70 with tonnes (0.47 outside 2020-23), 0.32 with TEUs.

**Levels:**
- Stats NZ weight is 80-90% of the company's tonnes; the ratio moves 2.4% a year. It leaves out transhipment and coastal cargo.
- PortWatch catches only 47-55%; the ratio moves 3.7% a year.

**Why TEUs fail:** TEUs include transhipment (boxes moved between ships; a quarter of FY2025) and empty boxes, which customs weight does not see. Example: in H2 FY2024, TEUs rose 13.1% while Stats NZ weight fell 0.9% and PortWatch tonnes fell 0.7%.

**The company's Q1 update already forecasts H1 tonnes well:** it misses by 2.95 points, against 5.5 for S0 and 7.0 for S1 (10 halves). For TEUs, "last half's growth" does better (3.1 against 5.1 for Q1).

**First quarters:** PortWatch tonnes won 4 of 7 against S1 (6.6 against 4.7). Stats NZ weight won 8 of 11 against S1 (4.8 against 5.2).

## Lead

| Period | Company reports | Stats NZ last month out | PortWatch complete (about 8 days after period end) |
|---|---|---|---|
| H1 | 49-59 days after; Jul-Sep already in the October update | 20-29 days before the company | 41-51 days before |
| H2 | 51-60 days after; no interim update | 30-39 days before | 43-52 days before |
| Q1 | 17-31 days after | 8 days after to 10 days before | 9-23 days before |

Stats NZ publishes each month 19 to 32 days after it ends (median 25). The PortWatch lag was measured once, today.

## Limits and next steps

- Few periods: 9 halves outside 2020-23 for Stats NZ and 5 for PortWatch, from 70 versions tried. The best Stats NZ result may be luck: its "direct" twin loses outside 2020-23.
- Both signals are today's revised data; first-published vintages were not available.
- H1 tonnes before FY2019 are rounded to 0.1 Mt, so H2 tonne growth in those years is uncertain by about ±0.7 points.
- Next: re-test Stats NZ tonnes on H2 as more halves accrue (outside 2020-23, 3 of 5 against S1 and 5 of 5 against S0), split by cargo (logs, dairy, imports).
