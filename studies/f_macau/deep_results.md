# Macau casino operators, pooled deep test: can anything forecast the share movement?

Third test under version 2 of the protocol: all six Macau casino licence holders in one panel. The solo signal (the regulator's monthly market total times the operator's share last quarter) is already known to work. This test asks whether rivals' earlier reports, the VIP/mass split, Wikipedia views, border-gate arrivals or the operator's own history can forecast what the solo signal misses: the quarter-to-quarter movement in each operator's share.

## Verdicts

**Family verdict: skip the additions, keep the solo signal.** Nothing tested improves on "market total times last quarter's share". On the holdout (the last eight quarters, hidden until one final run) the two forecasters named in advance missed by 5.37 and 5.31 points of growth against the solo signal's 5.39, and were closer than it in 21 and 24 of 46 company-quarters: a coin toss. The solo signal itself remains a strong forecaster against the simple forecast (33 of 46 on the holdout, 5.4 against 9.9 points; 158 of 184 over all tested quarters).

Named before the holdout:

- **Full-lead forecaster:** solo signal adjusted by a least-squares fit on the operator's share of Wikipedia page views (English and Chinese).
- **Peer forecaster:** solo signal adjusted by a least-squares fit on rivals' already-published results.

Each line: verdict against the simple forecast (the protocol's rule), quarters won / tested and average miss against the simple forecast's; then outside 2020 to 2023; the holdout; then **against the solo signal**; then the lead.

**Full-lead forecaster (Wikipedia adjustment)**

- build with caution: Sands China: 25/31, 8.4 v 128.8; outside 2020-23 10/15, 4.8 v 8.3; holdout 6/8, 4.6 v 7.8. Against solo: closer in 15/31, holdout 3/8, 4.63 v 4.52 (worse). Lead 22 days.
- worth building: Galaxy Entertainment: 27/31, 9.2 v 70.4; outside 12/15, 4.1 v 12.6; holdout 5/8, 4.9 v 9.9. Against solo: 15/31, holdout 4/8, 4.90 v 4.95. Lead 42 days.
- worth building: Melco Resorts (Macau): 30/31, 8.4 v 83.7; outside 14/15, 5.1 v 16.7; holdout 8/8, 5.6 v 11.4. Against solo: 17/31, holdout 4/8, 5.58 v 5.69. Lead 36 days.
- worth building: Wynn Macau: 27/31, 7.5 v 157.0; outside 11/15, 5.5 v 12.9; holdout 5/8, 6.5 v 8.8. Against solo: 12/31, holdout 5/8, 6.51 v 6.73. Lead 35 days.
- worth building: MGM China: 25/31, 13.3 v 127.7; outside 12/15, 5.4 v 17.9; holdout 5/8, 5.1 v 8.6. Against solo: 16/31, holdout 4/8, 5.09 v 5.44. Lead 32 days.
- worth building: SJM Holdings: 25/29, 8.3 v 76.6; outside 11/13, 4.1 v 17.3; holdout 5/6, 5.5 v 14.0. Against solo: 13/29, holdout 1/6, 5.53 v 4.84 (worse). Lead 35 days.

**Peer forecaster (rivals' reports, fitted)**

- build with caution: Sands China: 26/31, 8.4 v 128.8; outside 10/15, 4.7 v 8.3; holdout 6/8, 4.6 v 7.8. Against solo: 15/31, holdout 4/8, 4.55 v 4.52. A rival reports first in only 17% of quarters, so this is the solo signal.
- worth building: Galaxy Entertainment: 26/31, 9.0 v 70.4; outside 12/15, 4.1 v 12.6; holdout 5/8, 4.9 v 9.9. Against solo: 14/31, holdout 4/8, 4.94 v 4.95. Lead 6.5 days after the last rival.
- worth building: Melco Resorts (Macau): 29/31, 8.9 v 83.7; outside 13/15, 5.1 v 16.7; holdout 8/8, 5.1 v 11.4. Against solo: 18/31, holdout 6/8, 5.11 v 5.69. Lead 5.5 days.
- worth building: Wynn Macau: 27/31, 8.3 v 157.0; outside 11/15, 5.3 v 12.9; holdout 5/8, 6.5 v 8.8. Against solo: 13/31, holdout 5/8, 6.52 v 6.73. Lead 6 days.
- build with caution: MGM China: 24/31, 12.5 v 127.7; outside 11/15, 5.7 v 17.9; holdout 4/8, 4.8 v 8.6. Against solo: 17/31, holdout 5/8, 4.80 v 5.44. Lead 6 days.
- worth building: SJM Holdings: 25/29, 9.5 v 76.6; outside 11/13, 4.0 v 17.3; holdout 5/6, 6.1 v 14.0. Against solo: 11/29, holdout 0/6, 6.13 v 4.84 (worse). Lead 6 days.

**Read these lines with care.** Every "worth building" above is the solo signal's doing: the solo signal alone gets the same verdicts (Sands and MGM caution, the other four worth building). Judged by the same rule with the solo signal as the forecast to beat, the full-lead forecaster is skip for four operators and build with caution for Melco and MGM (gains of 0.1 to 0.35 points, half the quarters); the peer forecaster is skip for all six (`verdicts.csv`, column `verdict_v_solo`, added after the holdout run). If every quarter were a coin toss, 0.05 companies would clear the win-count bars by chance; the bars against the simple forecast are easy here because the market total does the work.

**Multiple-testing warning:** 19 forecasters, each also refitted without 2020 to 2023 (38 fits). Only the two named ones count.

## Terms

- **GGR (gross gaming revenue):** what casinos keep from bets. The regulator DICJ publishes the Macau total on the 1st of the next month.
- **Share:** an operator's revenue divided by market GGR. **Share movement:** the change in that share since last quarter (in logs, so 0.05 is about 5%).
- **Solo signal:** this quarter's market total times last quarter's share. It assumes the share movement is zero.
- **Growth:** revenue against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecast:** "same as a year ago" (zero growth). It was the harder of the two before the holdout (141 against 146 points; outside 2020 to 2023, 18.9 against 52.4).
- **VIP and mass:** high-rollers playing on credit through agents, and ordinary visitors. **Satellite casino:** a casino run by a third party under an operator's licence.
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters, across all operators. **No-fit:** a formula with nothing estimated.

## The panel

`panel.csv`: 282 company-quarters, 2014 to Q3 2026. Sands China, Galaxy and Melco come from the three solo tests. New here: Wynn Macau (Wynn Palace plus Wynn Macau operating revenues, from 49 Wynn Resorts releases on SEC EDGAR), MGM China (net revenues, 49 MGM Resorts releases) and SJM (gaming revenue, typed from 51 HKEX announcements into `sjm_cumulative.csv`; second and fourth quarters are half-year and full-year figures minus the earlier quarters). Galaxy starts in 2018, as in its solo test. The six operators' revenue adds up to 98% of market GGR (median), so shares do add up.

Sands reports first (22 days after quarter end, first in most quarters), then MGM (32), Wynn (35), SJM (35), Melco (36) and Galaxy (42). Outside 2020 to 2023, shares moved by 3.4% a quarter for Sands, 3.6% Galaxy, 3.7% SJM, 5.0% Melco, 6.4% Wynn and 6.7% MGM.

Tested: Q1 2019 to Q3 2026 (184 rows; 88 outside 2020 to 2023). Holdout: Q4 2024 to Q3 2026 (46 rows). `scope_changes.csv`, fixed before modelling, excludes Q1 2018 for everyone (accounting change), SJM's Q4 2016 and Q1 2017 (reporting change) and SJM's Q4 2025 and Q1 2026 (satellite casinos closed). Property openings are kept and flagged as an input.

## Inputs

Models forecast the share movement; a forecast of zero is the solo signal. The "does it see the company" check is the correlation of each input with the share movement, on quarters before the holdout (all quarters / outside 2020 to 2023):

| Input | Why it should help | Public when | Correlation | Kept? |
|---|---|---|---|---|
| **Wikipedia views**, operator's share of the six, English | attention to a resort follows visits | day after month end | -0.04 / 0.00 | **Dropped** |
| **Wikipedia views**, Chinese | most visitors are Chinese speakers | same | 0.06 / 0.10 | Yes (weak) |
| **Border gates**: share of arrivals through Cotai-side gates (Hengqin, Taipa ferry, airport), signed by where the operator's resorts are | visitors entering beside Cotai favour Cotai resorts | DSEC, about the 22nd of the next month | -0.11 / -0.09 | **Dropped: wrong sign** |
| **Overnight visitors' share**, signed the same way | Cotai resorts have the rooms | same | -0.08 / 0.12 | Yes (weak) |
| VIP share of market GGR (DICJ quarterly table), per operator | operators differ in VIP exposure | assumed 20 days after quarter end | -0.08 / -0.10 | Stage 2 only |
| Own share movement last quarter | luck reverses | at last release | -0.20 / 0.05 | Yes |
| Own property opening (four quarters) | new capacity takes share | known in advance | 0.07 / 0.24 | Yes |
| A rival's opening | and others lose it | known in advance | -0.02 / -0.14 | Yes |
| Rivals' reports: market left over | shares add up | rival's release | -0.29 / 0.18 | Yes |
| Rivals' reports: their average share movement | | rival's release | -0.27 / -0.22 | Yes |

Sector inputs against the market total (changes against changes): visitor arrivals 0.84 over all quarters but 0.27 outside 2020 to 2023; hotel occupancy 0.93 and 0.29. Hong Kong Immigration's daily counts at the bridge and the Macau ferry terminal start in 2021 (0.69 on 14 quarters, all of it the reopening). These are sector figures, and the market total is already public on day one, so they were not used.

Only Wikipedia is truly company-level alternative data with history. Gate and overnight arrivals are official statistics that see Cotai against the peninsula, not a company. Room prices, review counts and loyalty-app ranks have no history and are on `studies/collector_list.csv`.

## Results

All operators together. Each cell: wins against the simple forecast / rows, average miss; then how often it was closer than the solo signal.

| Forecaster | All tested | Outside 2020-23 (refitted) | Holdout |
|---|---|---|---|
| Simple: same as a year ago | –, 107.7 | –, 14.2 | –, 9.9 |
| **Solo: market × last share (no-fit)** | 158/184, 9.3 | 68/88, 4.9 | 33/46, 5.4 |
| Peer: market left after rivals reported (no-fit) | 148/184, 13.1; 63/184 | 65/88, 4.9; 37/88 | 33/46, 4.5; 26/46 |
| Split: VIP mix by operator | 160/184, 9.4; 86/184 | 70/88, 5.0; 44/88 | 33/46, 5.5; 19/46 |
| Own history and openings | 158/184, 13.8; 89/184 | 70/88, 4.9; 49/88 | 33/46, 5.1; 25/46 |
| **Wikipedia *(named, full lead)*** | 159/184, 9.2; 88/184 | 70/88, 4.8; 44/88 | 34/46, 5.4; 21/46 |
| Border gates and overnight visitors | 157/184, 10.7; 84/184 | 69/88, 4.8; 42/88 | 34/46, 5.5; 23/46 |
| **Rivals' reports, fitted *(named, peer)*** | 157/184, 9.4; 88/184 | 68/88, 4.8; 50/88 | 33/46, 5.3; 24/46 |
| All inputs, ridge (no rivals / with rivals) | 9.9 / 9.7 | 5.1 / 5.0 | 5.4 / 5.4 |
| All inputs, boosting (no rivals / with rivals) | 10.2 / 10.0 | 5.4 / 5.1 | 5.4 / 5.4 |

By era, solo against simple: 2015 to 2018, 62/73 (4.8 v 21.3); 2019, 18/24 (3.6 v 8.4); 2020 to 2023, 90/96 (13.3 v 193); 2024 before the holdout, 17/18 (5.2 v 32.9); holdout, 33/46 (5.4 v 9.9).

What the numbers say:

- **Nothing beats the solo signal.** Every addition lands within 0.3 points of it on the holdout and wins about half the quarters against it. The machine-learning models were slightly worse than solo outside 2020 to 2023 (5.0 to 5.6 against 4.9); trees were worst again.
- **What each input added over solo on the holdout:** VIP split, nothing (5.5 v 5.4); Wikipedia, nothing (5.37 v 5.39); gates and overnight visitors, nothing (5.5); own history, 0.3 points (5.1), but it was far worse over all quarters (13.8 v 9.3); fitted rivals' reports, 0.1 points.
- **The one thing to watch:** the no-fit peer formula (not named) had the best holdout: 4.5 against 5.4, closer than solo in 26 of 46, median miss 3.3 against 4.7, helped most by Melco (7/8) and SJM (5/6). Before the holdout it was the worst forecaster (15.9 against 10.6; 5.4 against 4.3 outside 2020 to 2023), so by the protocol this is luck until it repeats.
- **Direction and big moves:** the solo signal called the right side of the simple forecast in 95% of quarters (85% on the holdout) and won every big-move quarter (62/62; 16/16 on the holdout). Against solo, the named forecasters won 9 and 10 of the 16 big holdout quarters.
- **Shares move for reasons none of these inputs see:** luck at the VIP tables, promotions, room renovations. Correlations of 0.1 are too weak to fit.

## Lead and timeline

The market total is complete on the 1st of the month after quarter end: 22 days before Sands reports, 32 to 36 before MGM, Wynn, SJM and Melco, 42 before Galaxy. A rival has already reported in 85 to 98% of quarters for everyone except Sands (17%), with a median of about 6 days between the last rival and the operator's own release (minimum 1).

Named full-lead forecast before each release (average miss):

| Days before release | All tested | Outside 2020-23 | Holdout |
|---|---|---|---|
| 60 | 41.6 | 5.9 | 6.3 |
| 30 | 12.4 | 5.3 | 5.7 |
| 14 | 9.2 | 4.8 | 5.4 |
| 3 | 9.2 | 4.8 | 5.4 |

The forecast is as good as final 14 days out, when all three months of GGR are public. At 30 days a third of rows still lack the last month; at 60 days most have one month.

## Limits and next steps

- The year-ago figure comes from the same release as the result, so restated comparisons (mainly 2018) are slightly better known here than they were at the time.
- The VIP/mass table's publication date is assumed. Border-gate figures are the latest revision, not first prints.
- Galaxy's figure is group net revenue (it includes a building-materials business) and SJM's is gaming revenue only.
- Models need 16 earlier quarters, so tests start in 2019 and only 42 rows outside 2020 to 2023 came before the holdout. The named full-lead forecaster was chosen on a margin of 0.07 points.
- Next: re-score the no-fit peer formula after four more quarters, and start the collector for room prices, review counts and app ranks, the only property-level signals left.

## Deviations from the design

- Galaxy from 2018, not 2015. The VIP mix is fitted per operator rather than weighted by reported mixes (not collected for all six).
- Models fit the share movement, not the change in growth, because growth reached thousands of percent in 2021.
- Hong Kong Immigration data was checked but not modelled (history from 2021). Airport and ferry figures come from DSEC arrivals by gate; no separate airport series.
- The "against solo" verdict column was added after the holdout run, using the same rule.
- Wynn's preliminary results for Q4 2015 and Q1 2016 (a narrow range) are treated as the release.

Scripts: `get_data.py` (with `get_alt.py`), `parse_us.py`, `make_sjm_csv.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), shared `studies/deep_helpers.py`. Outputs: `panel.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `forecasts.csv`, `timeline.csv`, `alt_checks.csv`, `importance.csv`, `scope_changes.csv`, `analyse_output.txt`. Sources outside the source list: SEC EDGAR, HKEX, DSEC time-series service, Hong Kong Immigration open data; Wikipedia pageviews and DICJ are in the list.
