# PBF Energy: do regional crack spreads forecast the gross refining margin per barrel?

## Verdict

**build with caution:** the throughput-weighted crack spread cut the average miss by about 40% (2.26 against 3.64 dollars a barrel over 39 quarters), but it was closer than "same as last quarter" in only 21 of 39 quarters (54%), and 11 of 23 (48%) without 2020 to 2023. It is reliable for the big swings, not for the small ones.

## What was tested

- **Figure:** PBF's "gross refining margin, excluding special items, per barrel of throughput", company total, each quarter from Q4 2014 to Q3 2026 (48 quarters; 39 tested after an 8-quarter warm-up). Gross refining margin is what PBF earns per barrel processed before running costs and depreciation; "special items" are mainly inventory write-downs.
- **Signal:** the crack spread (fuel price minus crude price, in dollars a barrel) in each of PBF's four regions, averaged over the quarter's trading days, weighted by PBF's throughput (barrels processed a day) in each region. A plain average of the four regions was also tested.
- **Regions** were also tested on their own: each region's reported margin against its own crack.

## Data used

- **EIA daily spot prices** (CSV name: EIA open data, used through its keyless history files rather than the keyed API), all from https://www.eia.gov/dnav/pet/hist_xls/ : Brent (RBRTEd.xls), WTI Cushing (RWTCd.xls), NY Harbor conventional gasoline and ULSD (ultra-low-sulphur diesel), US Gulf Coast conventional gasoline and ULSD, Los Angeles RBOB (CARBOB) gasoline and CARB diesel. Daily to 17 Nov 2026.
- **PBF earnings releases** (outside source): exhibit 99.1 of each results 8-K on SEC EDGAR, https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1534504 . One URL per quarter is in `reported.csv`; regional margins and throughput are in `regional.csv`.

## Method

1. Built four regional cracks from EIA prices (no regional crude or Chicago product prices are in the keyless files, so proxies were used):
   - East Coast (Delaware City, Paulsboro): NY Harbor half gasoline, half diesel, minus Brent.
   - Mid-Continent (Toledo): Gulf Coast half gasoline, half diesel, minus WTI.
   - Gulf Coast (Chalmette): Gulf Coast half and half, minus Brent.
   - West Coast (Torrance, Martinez): Los Angeles two parts CARBOB, one part CARB diesel, minus Brent.
2. Averaged each over the quarter.
3. Weighted the regions by PBF's reported throughput in the previous quarter (public before the quarter starts); regions not yet owned get zero. The quarter-on-quarter change uses the same weights for both quarters, so a refinery purchase is not counted as a crack change.
4. Fitted "change in margin = a + b x change in crack" on earlier quarters only (expanding window) and forecast each later quarter as last quarter's margin plus the fitted change.
5. Compared with the simple forecast "same as last quarter". Repeated with 2020 to 2023 left out of both fitting and testing.

Scripts: `get_data.py`, `build_reported.py`, `analyse.py`. Quarter-by-quarter numbers: `signal_by_quarter.csv`, `backtest_crack_weighted.csv`.

## Results

Company total, dollars a barrel. "Wins" counts quarters where the crack forecast was closer. Correlation is between the quarter's change in crack and change in margin (1 = move perfectly together).

| Signal | Quarters | Wins | Average miss: crack | Average miss: simple | Correlation |
|---|---|---|---|---|---|
| Throughput-weighted, all | 39 | 21 (54%) | 2.26 | 3.64 | 0.90 |
| Throughput-weighted, without 2020-23 | 23 | 11 (48%) | 2.09 | 2.67 | 0.83 |
| Plain average, all | 39 | 25 (64%) | 2.28 | 3.64 | 0.90 |
| Plain average, without 2020-23 | 23 | 16 (70%) | 1.98 | 2.67 | 0.85 |

By region (each region's margin against its own crack):

| Region | Wins, all | Miss crack vs simple, all | Wins, without 2020-23 | Miss, without 2020-23 |
|---|---|---|---|---|
| East Coast | 25 of 39 | 2.38 vs 3.87 | 10 of 23 | 2.47 vs 2.68 |
| Mid-Continent | 23 of 39 | 3.15 vs 4.99 | 13 of 23 | 2.83 vs 4.34 |
| Gulf Coast | 26 of 35 | 2.48 vs 3.73 | 15 of 19 | 1.74 vs 2.91 |
| West Coast | 18 of 32 | 3.91 vs 6.17 | 8 of 16 | 3.92 vs 4.69 |

What the numbers say:

- **Direction is right, size of small moves is not.** The crack caught every big swing: Q2 2022 (margin up 19.05, forecast up 13.2), Q4 2023 (down 12.36, forecast down 10.6), Q2 2026 (up 13.87, forecast up 9.5). In quiet quarters the margin moves 1 to 3 dollars for reasons the benchmark cannot see (PBF's own crude mix, outages, inventory timing), so it is a coin toss.
- **PBF keeps only about 30 to 65% of the benchmark crack** (yearly averages), and that share drifted down from about 0.65 (2015, 2018) to about 0.4 (2024 to 2026). So the level is off; the change is what carries information.
- **Weighting by throughput did not help** over a plain average; the difference between the two (21 against 25 wins) is within noise.
- **Gulf Coast is the best single region** (26 of 35, 15 of 19 without 2020 to 2023), but on fewer quarters.

## Lead

- EIA's files ran to 17 Nov 2026 when downloaded on 20 Nov, so the quarter's crack is complete about 3 days after quarter end.
- PBF released its margin 27 to 47 days after quarter end (median 31.5).
- Earlier company disclosures: two interim updates found among the results 8-Ks, on 5 Oct 2015 (a net income range and throughput for Q3 2015) and 7 May 2020 (preliminary Q1 2020 ranges before a debt offering). Neither gives the margin per barrel. PBF publishes no monthly figures. Lead: about 28 days.

## Limits and next steps

- The crude benchmarks are proxies: PBF's tables use LLS, ANS, and Chicago products, which the keyless EIA files do not carry. EIA's keyed API (free registration) or a Chicago product price would sharpen the Mid-Continent and West Coast cracks.
- No allowance for PBF's heavy-crude discounts, renewable fuel credit (RIN) costs or by-products, which explain much of the gap between crack and margin.
- A better next step: forecast with the crack but shrink small predicted changes towards zero, or add the WTI-Brent and heavy-crude discounts.
