# US refiners, pooled deep test: does alternative data improve on the crack spread?

First test under version 2 of the protocol: seven refiners in one panel, with ship tracking, satellite heat and weekly plant operations added to the price data.

## Verdicts

The forecaster named before the holdout (the last eight quarters, hidden until one final run) is **one crack-spread model fitted across all seven companies**. It uses free price data only and is complete about four weeks before each company reports. One line per company, on its own quarters:

- **Valero (VLO): build with caution:** average miss 1.34 dollars a barrel against 3.34 for the simple forecast, 22 of 31 quarters won, but 10 of 15 without 2020 to 2023 and 4 of 8 on the holdout.
- **Marathon Petroleum (MPC): build with caution:** miss 2.16 against 3.91, 23 of 31 won, but 9 of 15 without 2020 to 2023 and 4 of 8 on the holdout.
- **Phillips 66 (PSX): build with caution:** miss 2.85 against 3.89, but only 15 of 31 quarters won (4 of 8 on the holdout).
- **PBF Energy (PBF): build with caution:** miss 2.18 against 4.17, but only 17 of 31 quarters won (4 of 8 on the holdout). Same answer as the pilot.
- **HF Sinclair (DINO): worth building:** miss 3.69 against 5.85, 25 of 31 won, 11 of 15 without 2020 to 2023, 7 of 8 on the holdout (5.40 against 8.76).
- **Delek US (DK): worth building:** miss 3.44 against 5.90, 23 of 31 won, 12 of 15 without 2020 to 2023, 7 of 8 on the holdout (1.30 against 4.50). Caveat: Delek reports a margin for each refinery, not for the company; the figure tested is an average computed here.
- **CVR Energy (CVI): build with caution:** miss 6.84 against 8.86, 24 of 31 won, 10 of 15 without 2020 to 2023, 5 of 8 on the holdout. The misses are very large (14 dollars a barrel on the holdout) because CVR's reported margin swings with biofuel-credit costs that no price series here captures.
- Par Pacific: dropped, not tested (see below).

Across all companies the named forecaster won 149 of 217 company-quarters (69%), with a miss of 3.21 against 5.13, and 35 of 56 on the holdout (4.24 against 6.77). It always beats the simple forecast on average and never quite reliably. Two of seven companies clearing every bar is about what luck allows, so read the family as "build with caution".

**Alternative data added nothing.** No ship, satellite or operations input improved the forecast, alone or in any model. **Pooling helped a little** (miss 3.21 against 3.42 for a separate crack model per company), and it helped by making the model simpler, not by letting it use more inputs.

**Multiple-testing warning:** 85 versions were tried (66 per-company fits, 16 pooled models, 3 peer models), most also refitted without 2020 to 2023. Only the two forecasters named beforehand count.

## Terms

- **Refining margin per barrel:** what a refiner earns on each barrel of crude oil before running costs. Each company defines its own line (table below).
- **Crack spread:** fuel price minus crude oil price, per barrel. Here it is built for each of EIA's five regions and weighted by where each company's refining capacity sits.
- **Simple forecast:** "same as last quarter". ("Same as a year ago" was much worse: 7.82 against 4.57.)
- **Win:** a quarter where the forecast was closer than the simple forecast. **Miss:** average absolute error, dollars a barrel. **Direction:** how often the forecast was on the right side of last quarter's figure.
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters. In the panel this is done by date, so no company's future reaches another's past.
- **Ridge, lasso:** straight-line models that shrink weak inputs. **Tree, forest, boosting:** models built from yes/no splits.

## The panel

Quarterly figures from Q4 2014 to Q3 2026, parsed from each company's earnings release on SEC EDGAR (`panel.csv`, with release date and source document per row). 2015 to 2018 are training only; 31 quarters (Q1 2019 to Q3 2026) are tested; the holdout is Q4 2024 to Q3 2026.

| Company | Line used |
|---|---|
| PBF | Gross refining margin excluding special items, per barrel of throughput |
| VLO | Refining margin per barrel of throughput |
| MPC | Refining & Marketing margin per barrel (an older, wider "gross margin" line before 2018) |
| PSX | Realized refining margin per barrel, worldwide |
| DINO | Refinery gross margin per produced barrel sold (HollyFrontier before 2022; "adjusted" from 2023) |
| CVI | Refining margin per total throughput barrel (a different, inventory-adjusted line before Q2 2018; that quarter's change is left out) |
| DK | Throughput-weighted average of the refinery-level margins (two refineries until mid-2017, four after; that quarter's change is left out) |

**Dropped: Par Pacific.** It gives no company-wide margin per barrel for most of the period, its refinery set changed four times, and its largest refinery (Hawaii) prices off Singapore, not a US crack spread.

`refineries.csv` lists each company's refineries (68 rows, Par Pacific's included) with location, capacity (EIA Refinery Capacity Report) and coordinates (EPA Greenhouse Gas Reporting Program). EIA's own refinery map now needs a token.

## Inputs

**Conventional:** the capacity-weighted regional crack spread; the same shifted one month earlier (crude is bought weeks before fuel is sold); Brent minus WTI (the discount on inland crude).

**Alternative** (all free and keyless):

| Input | Physical link | History | Public when | Terms |
|---|---|---|---|---|
| **Ship tracking:** IMF PortWatch, estimated tanker import tonnes at the port nearest each coastal refinery (20 ports) | Crude arriving by sea | From 2019. 18 tested quarters, 10 before the holdout; MPC, PBF, PSX, VLO only (DINO from 2022) | About 10 days after each day | Open, cite IMF PortWatch |
| **Satellite heat:** NASA FIRMS VIIRS detections within 2 km of each refinery, radiative power summed | Flaring and process heat | 2012 to 31 Dec 2025. 28 tested quarters; 5 of the 8 holdout quarters | Hours (live feed); yearly archive later | Open, cite NASA FIRMS |
| **Weekly operations:** EIA refinery utilisation by region, capacity-weighted | How hard the region's plants ran | Full | Following Wednesday | Public domain |

The 2026 satellite data needs a registered key, so those quarters have no heat input. Nothing was stretched to fill the gaps: each input is scored only on the quarters it has, next to the plain crack model on the same quarters.

**Not usable:** Texas emission-event reports (the state site refuses scripts), GDELT outage news (rate limit: one company of eight came back), EPA greenhouse-gas filings (yearly, published long after earnings), Sentinel-5P pollution (needs an account), EIA refining-district data (monthly, arrives after earnings). All are on `studies/collector_list.csv`.

## Results

All seven companies together. Each cell: wins/company-quarters, then average miss.

| Forecaster | All tested | Without 2020-23 (refitted) | Holdout | Direction (all) |
|---|---|---|---|---|
| Simple: same as last quarter | –, 5.13 | –, 4.91 | –, 6.77 | – |
| Solo crack, fitted per company | 144/217, 3.42 | 68/105, 3.61 | 37/56, 4.33 | 75% |
| No-fit (last margin plus the crack's change) | 121/217, 4.03 | 49/105, 3.97 | 28/56, 5.09 | 76% |
| Per company: crack, lag, Brent-WTI (ridge) | 141/217, 3.62 | 72/105, 3.77 | 35/56, 4.25 | 77% |
| Per company: crack + weekly operations (ridge) | 143/217, 3.65 | 69/105, 3.84 | 36/56, 4.50 | 75% |
| Per company: crack + satellite heat (ridge) | 124/196, 3.33 (solo on the same quarters: 3.17) | 52/84, 2.97 (2.90) | 20/35, 3.39 (3.51) | 72% |
| Per company: crack + tanker imports (ridge) | 53/79, 3.14 (solo: 2.87) | too few quarters | 24/39, 2.98 (2.91) | 84% |
| **Pooled crack, one slope *(named, full lead)*** | **149/217, 3.21** | **67/105, 3.46** | **35/56, 4.24** | **77%** |
| Pooled ridge: conventional | 156/217, 3.39 | 74/105, 3.58 | 39/56, 4.14 | 81% |
| Pooled ridge: + operations + heat | 152/217, 3.38 | 77/105, 3.67 | 39/56, 4.19 | 79% |
| Pooled ridge: + operations + heat + tankers | 90/126, 3.89 (solo: 3.72) | too few quarters | 37/56, 4.24 | 83% |
| Pooled forest: conventional | 149/217, 3.83 | 64/105, 4.17 | 37/56, 4.20 | 77% |
| Pooled boosting: conventional | 141/217, 4.05 | 60/105, 4.19 | 38/56, 4.13 | 74% |
| Pooled tree: conventional | 126/217, 4.79 | 70/105, 3.87 | 41/56, 5.37 | 65% |
| **Peers' average change, no fitting *(named, short lead)*** | **142/217, 3.40** | **63/105, 3.80** | **35/56, 4.81** | **76%** |

Lasso versions and the other tree models are in `summary.csv`; none is better.

By era, the named forecaster's miss against the simple forecast: 2019, 2.76 against 2.87 (14 of 28 won); 2020 to 2023, 3.07 against 5.34 (85 of 112); 2024 to 2026, 3.58 against 5.65 (50 of 77).

What the numbers say:

- **The crack spread works and nothing beats it.** It cuts the simple forecast's miss by 30 to 37% over all tested quarters, without 2020 to 2023 and on the holdout. Extra inputs made the average miss slightly worse almost everywhere.
- **Big moves are where it pays.** In the third of quarters with the largest changes it won 61 of 73 (17 of 19 on the holdout), with the right direction 84% of the time. In quiet quarters, such as 2019, it is a coin toss.
- **The alternative data do see the plants.** Before the holdout, changes in weekly operations moved with reported throughput (correlation 0.42 across the panel, 0.80 for Valero), tanker calls 0.53, satellite heat 0.22 (0.62 for Phillips 66).
- **But they do not see what the crack misses.** Their correlation with the part of the margin change the crack leaves unexplained is about zero (operations −0.08, heat 0.02, tanker calls 0.03, tanker tonnes 0.18 on 99 rows). Margin per barrel is a price figure. Ships and heat measure volume. A refinery that runs harder does not earn more per barrel.
- **Models gave the alternative inputs little weight:** in the pooled ridge model with every input, the crack terms carry 80% of the weight, the lagged crack 9%, weekly operations 5%, tankers 3%, heat 2%.
- **Two company-and-input pairs out of 19 looked better with alternative data:** HF Sinclair with heat (2.48 against 2.96 on the same 28 quarters, 5 of 5 on its holdout quarters) and Valero with tankers (1.49 against 1.76 on 18 quarters). Two of 19 is what chance gives.
- **Tree models were worst again,** even with 217 rows to learn from.
- **Peers' reports did not help.** Before the holdout the peer forecaster was close (2.91 against 2.85); on the holdout it was worse (4.81 against 4.24), because margins diverged between companies in 2026.
- **Valero:** its own separate crack model clears every bar (25 of 31, 12 of 15, 6 of 8 on the holdout), but that was not the forecaster named beforehand.

## Lead and timeline

The crack is complete three days after quarter end. Companies report a median 26 days (Valero) to 37 days (Delek) after quarter end, so the lead is 23 to 34 days. Valero reports first; the others follow a median 5 to 13 days later, which is all the lead a peer-based forecast has.

The named forecast as it stood before each release (all tested company-quarters):

| Days before release | Wins | Miss |
|---|---|---|
| 60 (two months of the quarter known) | 158/217 | 3.21 |
| 30 | 149/217 | 3.21 |
| 14 | 149/217 | 3.21 |
| 3 | 149/217 | 3.21 |

The forecast is as good with one month still to run (on the holdout: 3.92 at 60 days, 4.24 at 30). The last month's prices mostly show up in the next quarter's margin. The practical lead is nearer 60 days than 28.

Phillips 66 and CVR sometimes publish preliminary results two to three weeks early. Those give profit ranges, not margin per barrel, so "no lead" does not apply.

## Limits and next steps

- Tanker data cover 10 quarters before the holdout, 7 of them in 2020 to 2023. That is too few to rule the input out for good, but it showed no sign of help.
- Port figures cover whole ports (Houston, New Orleans), not one company's dock.
- Midwest and Rockies cracks use Gulf Coast fuel prices against WTI, because Chicago prices are not in EIA's keyless files. Phillips 66's European refineries are ignored.
- What the crack misses is mostly company-specific prices: crude discounts by grade, biofuel-credit costs, inventory accounting. The next inputs to try are prices (credit prices, Canadian and Permian crude discounts), not more measures of activity.
- The better use of ship and satellite data is forecasting **throughput**, which they do track. That is a separate test.

Scripts: `get_data.py`, `build_panel.py`, `analyse.py` (under a minute; `--no-holdout` hides the last eight quarters), `features.py`, shared `studies/deep_helpers.py`. Outputs: `panel.csv`, `refineries.csv`, `features.csv`, `summary.csv`, `forecasts.csv`, `timeline.csv`, `alt_checks.csv`, `importance.csv`.
