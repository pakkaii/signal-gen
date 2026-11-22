# Okuma: do Japan's monthly machine tool orders forecast Okuma's quarterly orders?

> **Independent review, 22 November 2026:** downgraded to "build with caution": against "same as last quarter", which this test did not score, the forecast won 24 of 36 quarters (67%); the split version was chosen from six on the quarters it was scored on; and a trade newspaper may publish Okuma's own monthly orders (unverified). See `studies/REVIEW_OF_PASSES.md`.

## Verdict

**worth building:** the split version (JMTBA domestic and foreign orders times Okuma's share of each in the latest published half-year) beat "same growth as last quarter" in 26 of 36 quarters (average miss 8.5 against 14.8 points), 18 of 20 without 2020 to 2023 (6.6 against 13.0) and 9 of 10 in the last ten quarters. The plain total-market version is weaker (25 of 39; 15 of 23 without 2020 to 2023). The split version is the best of five tried, but it wins by a wide margin.

## What was tested

- **Figure:** Okuma's consolidated orders received (受注高) per quarter, in million yen, as year-on-year growth. Okuma reports year-to-date totals, so single quarters are derived (Q2 = six months minus three months). The year-earlier quarter comes from the prior-year column of the same release; none was ever restated.
- **Signal:** JMTBA (Japan Machine Tool Builders' Association) monthly orders, summed over the same three months: total, domestic (内需) and foreign (外需).
- **Periods:** 40 quarters, Oct–Dec 2016 to Jul–Sep 2026; 39 tested. Fiscal 2015 is missing: the free archive of Okuma's releases starts in October 2016.

## Data used

- **JMTBA machine tool orders** (CSV Name): every monthly final report (受注確報) from January 2014 to September 2026, linked from https://www.jmtba.or.jp/statistics/. Each report states when the next one will be posted, which gives the posting dates. Robots.txt allows this.
- **JMTBA preliminary reports (受注速報)** (outside source): only the latest is on JMTBA's site. 100 earlier months came from Internet Archive copies (https://web.archive.org). On average they differ from the final figure by 0.15% (largest 3.0%).
- **Okuma's releases** (outside source): the earnings release (決算短信) and reference sheet (参考資料) for every quarter, from TDnet copies at https://www2.jpx.co.jp/disc/61030/. URLs are in `reported.csv`. Okuma's own IR library loads from xj-storage.jp, whose robots.txt forbids all readers. The Japan/overseas split is given only by half-year, in the reference sheets (21 halves).

## Method

1. For each Okuma release, each month's JMTBA figure came from the final report if that was posted before the release day (same day counts as too late). Otherwise it came from the preliminary report. In 2 quarters no copy of the preliminary survives, so the final figure stood in.
2. Five signal forecasts of Okuma's growth:
   - F1, market growth (the same as the market total times Okuma's share a year earlier);
   - F2, market total times last quarter's share;
   - F3, domestic and foreign growth weighted by Okuma's Japan share;
   - F4, domestic and foreign orders times Okuma's share of each in the latest published half;
   - F5, a straight line fitted on earlier quarters only.
3. Simple forecasts: (S1) same year-on-year growth as last quarter; (S2) same as a year ago. Orders are mildly seasonal (fiscal Q1 averages 23% of the year, Q4 26%). S1 is the harder one (miss 14.7 against 25.6 points), so the verdict uses it.

## Results

Misses are in percentage points of growth. "Wins" counts the quarters where the signal forecast was closer than S1.

| Cut | F4 split share: wins | miss, F4 vs S1 | F1 market growth: wins | miss, F1 vs S1 |
|---|---|---|---|---|
| All quarters | 26 of 36 | 8.5 vs 14.8 | 25 of 39 | 10.5 vs 14.7 |
| Without 2020-2023 | 18 of 20 | 6.6 vs 13.0 | 15 of 23 | 8.7 vs 13.1 |
| 2017-2019 | 8 of 9 | 7.4 vs 13.1 | 9 of 12 | 8.2 vs 13.4 |
| 2020-2023 | 8 of 16 | 10.8 vs 17.0 | 10 of 16 | 13.0 vs 17.0 |
| 2024 on | 10 of 11 | 6.1 vs 12.8 | 6 of 11 | 9.3 vs 12.8 |
| Last 10 quarters | 9 of 10 | 6.6 vs 13.0 | 6 of 10 | 8.6 vs 13.0 |

- **Other versions against S1**, all quarters and then without 2020 to 2023: F2 won 24 of 39 and 13 of 23; F3 24 of 36 and 14 of 20; F5 19 of 32 and 10 of 16.
- **Against S2**, every version won 72% to 80% of quarters.
- **Luck check:** for F4, the sign test (the chance of this many wins by coin-flip luck) gives p = 0.011 for all quarters and p < 0.001 without 2020 to 2023. Both survive having tried five versions.
- **Correlation** of JMTBA growth with Okuma growth: 0.91 for the total and 0.96 for the domestic series (0.91 and 0.93 without 2020 to 2023). Quarter-to-quarter changes in growth correlate at 0.66.

**Share.** Okuma's quarterly orders ran at 11.0% to 16.6% of the JMTBA total (mean 13.3%). The share moved 1.16 points a quarter on average, which is 8.7% of its level (largest move 3.5 points). By half-year, Okuma's share of the domestic market stayed between 12.5% and 16.3%, and of the foreign market between 10.7% and 16.0%. Over the same years Japan fell from 50% of Okuma's orders to about 27%. That mix shift is why the split version beats the total-share version. Okuma is itself a JMTBA member, so its own Japan-made orders are inside the total.

## Lead

- **Timing:** the preliminary report for a quarter's last month is posted 9 to 17 days after the month ends (median 11). Okuma reports 26 to 42 days after quarter end (median 31). In the 24 quarters with a known preliminary date, the lead was 15 to 33 days (median 20). The idea assumed about 25.
- **Final reports:** these came before Okuma's release in only 25 of 39 quarters (same day in 4). Use the preliminary.
- **Earlier Okuma disclosures:** none gives the quarter's number. There are no monthly orders, and no TDnet notice between results days concerns orders. Okuma gives a full-year order forecast, always on a results day. Its implied second-half forecast missed actual growth by 10.7 points on average over 9 halves.

## Limits and next steps

- **2020 to 2023 is weaker:** F4 won 8 of 16 there, though it still missed less on average.
- **Coarse split:** the shares are half-yearly averages, because Okuma gives no destination split in Q1 or Q3.
- **Each quarter:** run `get_data.py`, `parse_jmtba.py`, `parse_sokuhou.py`, `build_reported.py` and `analyse.py` after the third month's preliminary report (around the 11th). Outputs: `analyse_output.txt`, `comparison.csv` (quarter by quarter) and `summary.csv`.
