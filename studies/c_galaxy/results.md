# Galaxy Entertainment: does Macau's monthly gaming revenue forecast Galaxy's quarter?

## Verdict

**build with caution:** the Macau market total, scaled by Galaxy's share from the quarter before, beat the simple forecast on average in every cut, and won 23 of 30 quarters overall, but only 7 of 14 (gaming revenue) and 9 of 14 (net revenue) once 2020 to 2023 are left out. Galaxy's share of the market moves by about 1 percentage point a quarter, which is about 5% of Galaxy's revenue, and that is what the market figure cannot see.

## What was tested

- **Figures:** Galaxy's quarterly group gross gaming revenue (GGR: the money casinos keep from bets, before commissions and player rebates) and group net revenue (after those deductions, plus hotels, malls and its construction-materials arm), in HK$ million.
- **Signal:** Macau's monthly GGR from the Gaming Inspection and Coordination Bureau (DICJ), summed over the quarter and converted at DICJ's own rate of 1.03 patacas per HK dollar.
- **Target:** year-on-year growth of each figure.
- **Periods:** reported values Q1 2018 to Q3 2026 (35 quarters); growth forecasts tested Q2 2019 to Q3 2026 (30 quarters; 14 outside 2020 to 2023).

## Data used

- **Macau monthly gaming statistics** (CSV Name): DICJ yearly tables, January 2010 to October 2026, from `https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/<year>/report_en.xml` (the files behind https://www.dicj.gov.mo/web/en/information/DadosEstat_mensal/index.html).
- **Galaxy's own HKEX announcements** (outside source, the company's filings): quarterly "selected unaudited key performance indicators" for Q1 and Q3, interim and annual results for Q2 and Q4, from https://www1.hkexnews.hk (stock 00027). Each value's URL is in `reported.csv`.

## Method

1. `get_data.py` downloads the DICJ tables and 52 Galaxy PDFs from HKEX. `parse_reported.py` reads the group table in each Q1 and Q3 announcement, which shows the year-ago, previous and current quarters. Q2 and Q4 values come from the next table, dated to the interim or annual results that first published them.
2. Main forecast ("last quarter's share"): the quarter's market total times Galaxy's share of the market last quarter (already published), turned into growth on Galaxy's figure a year earlier.
3. Alternatives: Galaxy grows as fast as the market, or a straight line fitted to earlier quarters' growth (expanding window).
4. Simple forecast: "same year-on-year growth as last quarter". Misses are in percentage points (pp) of growth.

## Results

Main forecast ("last quarter's share") against the simple forecast:

| Figure | Quarters | Signal closer | Average miss: signal vs simple (pp) | Median miss: signal vs simple (pp) | Correlation of growth |
|---|---|---|---|---|---|
| GGR, all | 30 | 23 of 30 | 7.9 vs 130.8 | 3.5 vs 20.4 | 0.99 |
| GGR, without 2020-2023 | 14 | 7 of 14 | 4.4 vs 32.3 | 2.5 vs 5.7 | 0.91 |
| GGR, Q3 2024 on | 9 | 4 of 9 | 4.7 vs 8.0 | 4.0 vs 5.7 | 0.80 |
| Net revenue, all | 30 | 23 of 30 | 9.3 vs 61.8 | 7.1 vs 14.7 | 0.99 |
| Net revenue, without 2020-2023 | 14 | 9 of 14 | 4.0 vs 21.9 | 2.8 vs 6.1 | 0.95 |
| Net revenue, Q3 2024 on | 9 | 5 of 9 | 4.5 vs 7.4 | 2.7 vs 6.1 | 0.80 |

The simple forecast's huge average misses come from the border closures and from Q1 2024, when it carried forward 407% growth. The "Q3 2024 on" rows leave those out. "Same growth as the market" won 10 of 14 for net revenue without 2020 to 2023 (miss 4.4 pp) and 22 of 30 overall, which clears the "worth building" bar for net revenue alone. It won only 5 of 14 for GGR, and it was one of three methods tried, so the verdict does not rest on it. The fitted line did no better.

**Galaxy's market share** (its GGR over the market's) ranged from 15.4% to 24.0% over 2018 to 2026. It climbed, with dips, from 17.3% in Q1 2024 to 22.0% in Q3 2026. Outside 2020 to 2023 it moved 0.85 pp a quarter on average (largest 1.95 pp) and 1.46 pp against a year earlier (largest 2.69 pp). At a 20% share, 1 pp is 5% of Galaxy's GGR. From Q4 2024 to Q3 2026, Galaxy's GGR grew 0.4 to 13 pp faster than the market every quarter, which is why "same growth as the market" missed on GGR.

## Lead

- DICJ publishes each month's total on the first day or two of the next month (CSV row), so the quarter's market total is complete about 1 to 2 days after quarter end.
- Galaxy's first release of the figure comes a median of 42 days after quarter end: 40 days for Q1 and Q3 (KPI announcements), 48 days for Q2 and Q4 (results). The range is 24 to 58 days.
- Galaxy publishes no monthly figures and gives no revenue guidance. I found no earlier company disclosure, so the lead is real: about 40 days.

## Limits and next steps

- The forecast is only as good as the share guess. Better share estimates (analysts' mid-month estimates) are not free.
- 14 normal-time quarters is a small sample, and 2024 growth still carries the weak 2023 base.
- Luck matters: high-roller win rates swing Galaxy's results (good luck added about HK$584m to EBITDA in Q3 2026, per https://agbrief.com/news/macau/06/11/2026/galaxy-entertainment-q3-adjusted-ebitda-rises-10-to-hk3-7-billion-as-good-luck-adds-hk584-million/), and the market total does not show which operator was lucky.
- Definitions: Galaxy's GGR included City Clubs (satellite casinos) until 26 June 2022. Q2 2018 GGR is only given rounded to HK$0.1 bn. Q1 2018 is used only as a base, because its own release used the older revenue basis.
- Quarter by quarter numbers: `comparison.csv`. Full printout: `analyse_output.txt`.
