# Store and restaurant chains, pooled deep test: do alternative activity signals forecast sales?

Second test under version 2 of the protocol: 48 US-listed chains in one panel, with store-finder counts, Wikipedia views, web-traffic rank and job postings added to official retail statistics.

## Verdicts

**Family verdict: skip.** No alternative signal, alone or combined, forecast revenue growth better than a small model built on official statistics, and that conventional model itself is only **build with caution**: it beats the simple forecast on average (by 4% on the holdout) but wins only half the quarters. Sales growth of these chains is close to unforecastable from the free data tried here.

Two forecasters were named before the holdout (the last eight calendar quarters, hidden until one final run):

- **Alternative:** the average of a ridge model on conventional inputs plus Indeed job postings and a boosting model on conventional inputs.
- **Conventional:** a ridge model on four conventional inputs.

One line per company for the **alternative** forecaster: quarters won / tested, average miss against the simple forecast's (points of growth), then the holdout.

- worth building: Casey's (CASY): 27/30, 4.7 v 10.0; holdout 6/7, 5.4 v 9.7
- worth building: Murphy USA (MUSA): 25/31, 5.1 v 12.4; holdout 6/8, 3.9 v 6.2
- build with caution: Abercrombie & Fitch (ANF): 12/30, 9.2 v 9.4; holdout 4/7
- build with caution: Academy Sports (ASO): 6/19, 3.1 v 3.1; holdout 3/7
- build with caution: Bloomin' Brands (BLMN): 14/31, 5.7 v 9.3; holdout 2/8
- build with caution: Brinker (EAT): 13/31, 5.3 v 9.4; holdout 4/8
- build with caution: Burlington (BURL): 18/30, 16.5 v 18.5; holdout 5/7
- build with caution: Cheesecake Factory (CAKE): 15/31, 9.7 v 16.2; holdout 3/8
- build with caution: Dave & Buster's (PLAY): 12/20, 64.4 v 71.0; holdout 3/7
- build with caution: Dick's Sporting Goods (DKS): 14/26, 13.3 v 14.3; holdout 2/3
- build with caution: Dine Brands (DIN): 12/23, 9.1 v 13.6; holdout 4/8
- build with caution: Floor & Decor (FND): 19/31, 8.2 v 8.8; holdout 3/8
- build with caution: Grocery Outlet (GO): 14/25, 2.9 v 3.4; holdout 4/8
- build with caution: Krispy Kreme (DNUT): 7/14, 4.5 v 4.7; holdout 3/8
- build with caution: Macy's (M): 15/30, 8.3 v 8.7; holdout 4/7
- build with caution: Noodles & Company (NDLS): 13/31, 6.0 v 7.8; holdout 4/8
- build with caution: Portillo's (PTLO): 8/14, 2.3 v 2.6; holdout 4/8
- build with caution: Ross Stores (ROST): 14/30, 13.5 v 15.5; holdout 3/7
- build with caution: Shake Shack (SHAK): 18/31, 5.9 v 11.5; holdout 3/8
- build with caution: Starbucks (SBUX): 14/31, 6.4 v 9.5; holdout 2/8
- build with caution: TJX (TJX): 16/30, 12.6 v 14.6; holdout 3/7
- build with caution: Texas Roadhouse (TXRH): 18/31, 5.8 v 9.3; holdout 4/8
- build with caution: Valvoline (VVV): 16/25, 4.7 v 7.0; holdout 3/8
- skip: Advance Auto Parts (AAP): 17/31, 3.4 v 4.3 (no better without 2020-23); holdout 5/8
- skip: Bath & Body Works (BBWI): 9/16, 1.8 v 1.6; holdout 6/8
- skip: Cava (CAVA): 4/6, 5.1 v 5.1 (six quarters only)
- skip: Chipotle (CMG): 16/31, 5.2 v 5.1; holdout 3/8
- skip: Dollar General (DG): 16/30, 3.2 v 2.9; holdout 2/7
- skip: Dollar Tree (DLTR): 15/30, 2.2 v 1.9; holdout 2/7
- skip: Domino's (DPZ): 13/31, 6.6 v 3.1; holdout 3/8
- skip: Dutch Bros (BROS): 6/14, 4.7 v 4.6; holdout 4/8
- skip: El Pollo Loco (LOCO): 18/31, 4.6 v 4.3; holdout 4/8
- skip: Five Below (FIVE): 15/30, 21.6 v 19.0; holdout 2/7
- skip: Leslie's (LESL): 8/18, 7.9 v 6.5; holdout 4/7
- skip: Lululemon (LULU): 16/30, 7.7 v 9.7 (4/14 without 2020-23); holdout 5/7
- skip: Mister Car Wash (MCW): 5/12, 2.0 v 1.9; holdout 3/6
- skip: Natural Grocers (NGVC): 19/30, 2.9 v 2.8; holdout 6/7
- skip: O'Reilly (ORLY): 12/31, 4.1 v 3.6; holdout 2/8
- skip: Papa John's (PZZA): 17/31, 6.5 v 4.0; holdout 5/8
- skip: Petco (WOOF): 7/17, 2.1 v 1.2; holdout 3/7
- skip: Sleep Number (SNBR): 13/29, 8.6 v 11.4 (3/13 without 2020-23); holdout 2/6
- skip: Sprouts (SFM): 14/31, 2.8 v 2.6; holdout 5/8
- skip: Sweetgreen (SG): 7/14, 3.8 v 3.7; holdout 4/8
- skip: Tractor Supply (TSCO): 16/31, 5.2 v 4.3; holdout 2/8
- skip: Ulta Beauty (ULTA): 18/30, 8.7 v 7.9; holdout 4/7
- skip: Warby Parker (WRBY): 7/14, 3.0 v 2.8; holdout 4/8
- skip: Wendy's (WEN): 15/31, 5.9 v 4.8; holdout 6/8
- skip: Wingstop (WING): 16/31, 10.2 v 7.9; holdout 5/8

**Casey's and Murphy USA pass because of the petrol price, not alternative data.** Most of their revenue is fuel, and the conventional forecaster does as well (Casey's 24/30 and 6/7 on the holdout). If every quarter were a coin toss, about one of 48 companies would clear the win-count bars anyway; two did (three for the conventional forecaster: Burlington, Casey's, Krispy Kreme). "Build with caution" here only means "beat the simple forecast on average"; most of those companies won half their quarters or fewer.

**Multiple-testing warning:** 66 versions (20 pooled forecasters, one average, 45 per-company Wikipedia fits), each also refitted without 2020 to 2023. Only the two named forecasters count.

## Terms

- **Revenue growth:** total revenue against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast. **Direction:** share of quarters on the right side of the simple forecast.
- **Simple forecast:** "same growth as last quarter" (average miss 11.1 points before the holdout; "same as a year ago" was far worse at 19.5).
- **Walk-forward:** each calendar quarter is forecast by a model fitted only on earlier quarters, across all companies.
- **Ridge, lasso:** straight-line models that shrink weak inputs. **Tree, forest, boosting:** models built from yes/no splits. **No-fit:** a formula with nothing estimated.

## The panel

`panel.csv`: 2,161 company-quarters from 2013 to autumn 2026, all from SEC XBRL "companyfacts" (figures tagged in 10-Q and 10-K filings). Fourth quarters (238) are the annual figure minus three quarters. Growth uses the year-ago figure restated in the same filing. 160 rows touched by a 53-week year use revenue per day. Release dates are the first 8-K item 2.02 after quarter end (19 rows fall back on the 10-Q date); the median is 33 days after quarter end. Tested: Q1 2019 to Q3 2026 (1,318 rows); holdout Q4 2024 to Q3 2026 (359 rows; the last quarter has 29 companies so far).

**Dropped:** Planet Fitness (a gym; no matching retail category), EVgo, Public Storage, Firehouse Subs (part of a Canadian group) and the 17 non-US chains (no SEC filings). Bath & Body Works is used only from late 2021 (before that it was L Brands). 27 quarters where a purchase or accounting change moved revenue are excluded (`scope_changes.csv`: Dollar Tree/Family Dollar, Dick's/Foot Locker, Dave & Buster's/Main Event, Advance Auto/GPI, Dine Brands 2018-19). Mister Car Wash, Sleep Number and Leslie's stopped or changed their listing in 2026; their history is kept.

## Inputs

**Conventional:** change in Census advance retail sales growth for the matching kind of store (restaurants: food services); the company's own change in growth last quarter and a year ago; petrol price (fuel sellers only).

**Alternative**, with the "does it see the company" check (correlation of the input's change with the change in revenue growth, before the holdout):

| Input | History | Public when | Pooled / median per company | Kept? |
|---|---|---|---|---|
| **Store-finder counts** (All The Places), growth on a year earlier | Late 2022 on; 211 rows passed quality checks | Weekly | 0.03 / 0.11 (6 companies) | Yes |
| **Wikipedia views** of the brand article (Wikimedia API, people only) | Late 2016 on | Next day | 0.04 / 0.17 | Yes |
| **Web-traffic rank** (Tranco list, one list a month, measured against the panel median) | 2020 on | Same day | −0.05 / 0.01 | **Dropped: sees nothing** |
| **Job postings** (Indeed Hiring Lab, retail or food-service sector, CC BY) | 2021 on | About a week | 0.18 / 0.29 | Yes, but it is a sector figure, not a company one |

Store-finder growth matches the companies' own reported store-count growth closely (correlation 0.97, median gap 0.7 points), and chains adding stores fastest grow sales fastest (0.77 across companies). But only a quarter of company-quarters passed the scraper checks, and quarter-to-quarter changes in store growth are tiny next to swings in sales per store.

Not usable: the Census API (now needs a key; the text files were used, which hold revised figures, not first prints), Google Trends, app ranks, Similarweb, OpenTable (no keyless history). See `studies/collector_list.csv`.

## Results

All companies together. Each cell: wins/rows, average miss.

| Forecaster | All tested | Without 2020-23 (refitted) | Holdout | Direction (holdout) |
|---|---|---|---|---|
| Simple: same growth as last quarter | –, 8.87 | –, 2.96 | –, 3.06 | – |
| No-fit: last growth plus change in Census growth | 678/1318, 7.10 | 306/644, 3.16 | 165/359, 3.29 | 57% |
| **Conventional ridge *(named)*** | **653/1255, 8.07** | **375/635, 2.62** | **183/357, 2.94** | **64%** |
| Conventional forest | 689/1255, 8.70 | 387/635, 2.76 | 171/357, 3.02 | 50% |
| Wikipedia alone | 586/1312, 9.01 | 310/644, 2.98 | 178/359, 3.08 | 52% |
| Conventional + Wikipedia ridge | 645/1255, 8.18 | 363/635, 2.64 | 185/357, 2.96 | 64% |
| Conventional + job postings ridge | 626/1255, 7.92 | 374/635, 2.64 | 170/357, 3.05 | 56% |
| **Average of best linear and best tree *(named, alternative)*** | **659/1255, 7.71** | **383/635, 2.64** | **177/357, 2.98** | **55%** |

Short panel, on the rows where store counts exist (conventional ridge on the same rows in brackets):

| Forecaster | All tested | Holdout |
|---|---|---|
| No-fit: last growth plus change in store-count growth | 91/200, 3.26 (simple 2.98) | 60/139, 3.21 (simple 2.93) |
| Conventional + store counts ridge | 99/168, 2.72 (2.75) | 79/139, 2.75 (2.77) |

By era, named conventional against simple: 2019, 2.32 v 2.70 (83/140); 2020 to 2023, 13.5 v 14.9 (318/620); 2024 to 2026, 2.93 v 3.03 (252/495).

What the numbers say:

- **Nothing reaches the 70% bar.** Every forecaster wins 46 to 60% of quarters.
- **What each alternative input added over the conventional model, on the holdout:** Wikipedia, nothing (2.99 v 2.98; 1% of the model's weight); job postings made it worse (3.05 v 2.94) after looking better before the holdout (4.63 v 5.18); store counts, nothing (2.75 v 2.77; 2% of weight); web rank failed the first check.
- **Big moves:** in the third of quarters with the largest changes the conventional model won 297 of 419 (77 of 119 on the holdout, 5.6 v 6.4) with direction right 79% (65% on the holdout). That is its only real use.
- **2020 to 2023 swamps everything:** misses were five times larger, so forecasters were ranked on both views.
- **Trees were worst again,** and fitting Wikipedia per company was much worse than pooling (holdout 4.48 v 2.92).

## Lead and timeline

Wikipedia, store counts and web rank are complete at quarter end, about 32 days before the median release; Census data about 17 days after. The named conventional forecast before each release:

| Days before release | All tested: wins, miss | Holdout miss |
|---|---|---|
| 60 | 615/1255, 9.75 | 3.00 |
| 30 | 645/1255, 8.64 | 2.92 |
| 14 | 649/1255, 8.47 | 2.95 |
| 3 | 653/1255, 8.15 | 2.94 |

On the holdout the forecast at 30 days is as good as the final one; at 60 days it is no better than the simple forecast overall. Some chains publish preliminary sales in January; those dates were counted as the release.

## Limits and next steps

- Census figures are revised ones; first prints would be slightly worse. Calendar-quarter buckets let 4 of 1,318 tested rows be forecast with a model that saw a company released a few days later.
- Total revenue mixes store growth, sales per store, franchising and fuel. Company-reported comparable sales would be a cleaner target but needs release parsing.
- Store counts did forecast **openings** in the earlier study; they do not carry over to sales. Wikipedia views measure curiosity, not spending.
- The signals worth collecting are closer to transactions: app ranks, search interest, card-spending reports. None has free history; they are on the collector list.

Scripts: `get_data.py`, `build_panel.py`, `features.py`, `analyse.py` (about two minutes; `--no-holdout` hides the last eight quarters), `companies.py`, shared `studies/deep_helpers.py`. Outputs: `panel.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `forecasts.csv`, `timeline.csv`, `alt_checks.csv`, `importance.csv`, `scope_changes.csv`.
