# Brazilian exporters, pooled deep test: do customs records forecast reported sales volume?

Fourth test under version 2 of the protocol. Brazil's customs database (Comex Stat) counts every tonne exported, by product, by the municipality of the exporting plant and by destination, and is public about eight days after each month ends. Six listed exporters were tested together: does that count forecast the volume each company later reports?

## Verdicts

**Family verdict: skip.** Customs records see these companies clearly over a year, but not quarter by quarter. The solo signal (customs tonnes times last quarter's ratio of reported volume to customs) beat "same as a year ago" in 25 of 48 company-quarters for the two companies steady enough to model, lost outside 2020 to 2023 (12 of 25; average miss 10.8 points against 9.8) and lost on the holdout, the last eight quarters, hidden until one final run (6 of 16; 12.4 against 9.6). The fitted model named before the holdout improved on solo (closer in 13 of 16) but still did not beat the simple forecast there (7 of 16; 10.1 against 9.6).

The reason is timing. Customs counts a cargo when it leaves Brazil; the company books the sale weeks later, after the voyage and often after a spell in an overseas warehouse. The ratio of reported volume to customs therefore moves 8 to 13% from one quarter to the next, which is as large as the growth being forecast.

Named before the holdout:

- **Full-lead forecaster:** ridge regression on all inputs (it beat solo by more than the 5% margin on both views; it tied with boosting and their average, and was listed first).
- **Peer forecaster:** the same with the ratio movement of a same-product company that had already reported.

Each line: verdict against the simple forecast; quarters won / tested and average miss against the simple forecast's; outside 2020 to 2023; the holdout; against solo where the model differs; lead in days. For the four companies dropped from the pooled models, the named forecaster is the solo signal.

- build with caution: **Suzano** (pulp sales volume): 14/30, 10.0 v 11.5; outside 7/14, 10.8 v 12.8; holdout 4/8, 12.8 v 13.0. Against solo: closer in 10/30, holdout 6/8 (12.8 v 15.6). The solo signal alone is skip (13/30, 11.5 v 11.5; holdout 4/8, 15.6 v 13.0). Lead 31 days. A gain of 0.2 points on the holdout and fewer than half the quarters won: weak.
- build with caution: **Minerva Foods** (Brazil division sales volume; solo): 15/22, 14.9 v 18.0; outside 5/7, 20.8 v 25.4; holdout 3/4, 17.6 v 24.7. Lead 30 days. Only four holdout quarters (four are excluded for the Marfrig purchase), and the ratio moves 13% a quarter.
- skip: **Minerva Foods, export revenue** (second figure): 16/34 against "same growth as last quarter", 16.1 v 12.3 (before the holdout 12/30, 15.9 v 10.3); customs value in reais adds nothing.
- skip: **Klabin** (pulp export volume; solo): 9/22, 14.1 v 13.2; outside 4/11; holdout 3/8, 17.2 v 14.7. Lead 27 days.
- skip: **CSN Mineração** (iron ore export volume): 11/18, 8.1 v 14.0; outside 5/11, 6.0 v 5.9; holdout 3/8, 7.4 v 6.3. Against solo: holdout 7/8 (7.4 v 9.3). Lead 35 days. Its wins are all in 2021 to 2023.
- skip: **Vale** (iron ore sales volume; solo): 13/48, 11.2 v 6.4; outside 11/32; holdout 2/8. Lead 18 days. Same result as its solo test.
- skip: **Sigma Lithium** (concentrate sales; solo): 4/8, 43.8 v 42.4, all in the holdout; too few quarters and a ratio that moves 51% a quarter.

If every quarter were a coin toss, 0.09 companies would clear all three win-count bars by chance. None did.

**Multiple-testing warning:** 18 volume forecasters and 5 revenue ones. Only the two named ones count.

## Terms

- **Customs tonnes:** export weight recorded by Brazil's customs for a product heading (pulp 4703, beef 0201 and 0202, iron ore 2601), here for the municipalities where the company's plants are registered.
- **Ratio:** reported volume divided by customs tonnes. **Ratio movement:** its change since last quarter (in logs, so 0.08 is about 8%).
- **Solo signal:** this quarter's customs tonnes times last quarter's ratio. Nothing is fitted ("no-fit").
- **Growth:** volume against the same quarter a year earlier, percent. **Miss:** average absolute error, in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecast:** "same as a year ago" (zero growth). It was the harder of the two before the holdout (11.4 against 11.5 points) and on the holdout, where "same growth as last quarter" was slightly harder still (8.9).
- **Walk-forward:** each quarter is forecast by a model fitted only on earlier quarters. **Ridge:** a linear model that shrinks weak inputs towards zero.
- **PortWatch:** the IMF's daily estimates of ship calls and export tonnes by port, from ship tracking.

## The panel

`panel.csv`: 168 company-quarters. All reported figures were read by script; none were typed.

| Company | Figure | Quarters | Source | Customs definition |
|---|---|---|---|---|
| Suzano | pulp sales | Q1 2019 to Q3 2026 | 31 earnings releases on SEC EDGAR | 7 mill towns, plus Três Lagoas (shared with rival Eldorado) and half of Eunápolis (Veracel) |
| Klabin | pulp exports | Q1 2020 to Q3 2026 | company results spreadsheet | Ortigueira (its one market-pulp mill) |
| Minerva | Brazil division sales (home and export) | Q1 2019 to Q3 2026 | company fundamentals spreadsheet | 7 slaughter-plant towns owned before October 2024 |
| CSN Mineração | iron ore exports | Q1 2021 to Q3 2026 | company modelling spreadsheet | Congonhas (mine) and Itaguaí (port, shared) |
| Vale | iron ore sales | Q3 2014 to Q3 2026 | its solo test | Vale-only routes (state and port) |
| Sigma Lithium | concentrate sales | Q3 2023 to Q3 2026 | its solo test | spodumene from Minas Gerais |

Holdout: Q4 2024 to Q3 2026. `scope_changes.csv`, fixed before modelling, excludes Minerva's Q4 2024 to Q3 2025 (it bought Marfrig's plants on 28 October 2024) and, for export revenue, Q3 2017 to Q2 2018 (it bought JBS's plants in neighbouring countries). Suzano's Cerrado mill (July 2024) is kept: its town is in the signal.

Not included: BRF (its international segment includes plants in Turkey and the Gulf, its segments were redefined three times, and it merged into MBRF in 2025), JBS and Marfrig (volumes mix several countries), SLC Agrícola (sells through traders).

## First check: does customs see the company?

Before the holdout (`sees_company.csv`):

| Company | Ratio (median) | Ratio moves per quarter (median) | Growth correlation, year on year | Change correlation, quarter on quarter | Kept? |
|---|---|---|---|---|---|
| Suzano | 0.95 | 7.3% | 0.40 | 0.23 | Yes |
| CSN Mineração | 0.67 | 7.8% | 0.81 | 0.54 | Yes |
| Klabin | 0.99 | 11.3% | 0.76 | 0.78 | **No** |
| Vale | 1.28 | 11.5% | 0.63 | 0.69 | **No** |
| Minerva | 2.37 | 13.4% | 0.77 | 0.43 | **No** |
| Sigma Lithium | 0.60 | 37.7% | too few | too few | **No** |

The limit, set beforehand, was 8% a quarter (Vale failed its solo test at 11%; the steadiest Macau operators moved 3 to 4%). Customs plainly sees these companies: Klabin's exports equal Ortigueira's customs tonnes almost exactly over time (ratio 0.99), and yearly growth correlations are 0.6 to 0.8. But a ratio that is right on average still swings 11% in a quarter. Dropped companies stay in the results with the solo signal only.

## Inputs

Models forecast the ratio movement; a forecast of zero is the solo signal.

| Input | Why it should help | Public when |
|---|---|---|
| **Split:** share of the signal from towns the company does not share; China's share of the tonnes | shared towns include a rival; cargoes to China are booked later | 8th of next month (assumed) |
| **Timing:** share of the quarter's tonnes shipped in its last month, this quarter and last; a window one month earlier | cargo shipped late is booked next quarter | same; the earlier window a month sooner |
| **Own history:** last quarter's ratio movement; the gap to the four-quarter average | ratios swing back | at the last release |
| **PortWatch:** export tonnes at Portocel, Paranaguá, Itaguaí, Tubarão and others, less customs | ships seen but not yet in customs | about 10 days after month end, from 2019 |
| **Peer:** ratio movement of Suzano/Klabin or Vale/CSN Mineração, whichever reported first | same sea lanes, same delays | peer's release |
| National product exports | sector level, for comparison | 8th of next month |

No company publishes monthly volumes, so "own earlier disclosure" is its own history. PortWatch is the only company-level alternative data with history. Its tonnes track yearly growth for CSN Mineração (0.70) and Vale (0.50) but not for pulp or beef (0.28, -0.24, 0.25). Its 0.39 correlation with the ratio movement is partly built in, because customs appears on both sides.

## Results

Kept companies together (Suzano and CSN Mineração). Each cell: wins against the simple forecast / rows, average miss; then how often it was closer than solo.

| Forecaster | All tested | Outside 2020-23 | Holdout |
|---|---|---|---|
| Simple: same as a year ago | –, 12.4 | –, 9.8 | –, 9.6 |
| **Solo: customs × last ratio** | 25/48, 10.5 | 12/25, 10.8 | 6/16, 12.4 |
| Split: unshared towns only (no-fit) | 16/48, 32.3; 13/48 | 6/25, 36.3 | 4/16, 34.0; 6/16 |
| Split and destination (fitted) | 24/48, 10.4; 19/48 | 10/25, 11.4 | 5/16, 13.5; 7/16 |
| Timing: window a month earlier (no-fit) | 20/48, 14.5; 15/48 | 7/25, 15.2 | 5/16, 14.5; 6/16 |
| Timing: late and carried cargo (fitted) | 21/48, 12.0; 10/48 | 10/25, 11.5 | 6/16, 13.3; 4/16 |
| Own history (fitted) | 24/48, 9.4; 19/48 | 12/25, 8.5 | 8/16, 8.7; 11/16 |
| Own history: four-quarter average ratio (no-fit) | 25/48, 8.2; 28/48 | 13/25, 7.5 | 9/16, 7.4; 10/16 |
| PortWatch (fitted) | 27/48, 10.1; 16/48 | 14/25, 10.1 | 8/16, 11.9; 8/16 |
| Peer (no-fit / fitted) | 13.8 / 12.2 | 14.8 / 12.4 | 14.3 / 13.2 |
| National product (sector, no-fit) | 25/48, 9.7; 27/48 | 11/25, 10.7 | 9/16, 9.9; 11/16 |
| Customs growth on last year's figure (no-fit) | 24/48, 10.4; 25/48 | 12/25, 7.8 | 7/16, 7.8; 10/16 |
| **All inputs, ridge *(named, full lead)*** | 25/48, 9.3; 20/48 | 12/25, 8.7 | 7/16, 10.1; 13/16 |
| **All inputs with peer, ridge *(named, peer)*** | 26/48, 9.5; 17/48 | 13/25, 9.0 | 8/16, 9.8; 10/16 |
| All inputs: lasso / boosting | 9.9 / 10.0 | 9.5 / 9.6 | 10.8 / 11.9 |

By era, solo against simple: 2020 to 2023, 13/23 (10.2 v 15.3); 2024 before the holdout, 4/6 (6.0 v 4.0); holdout, 6/16 (12.4 v 9.6). Models were not refitted without 2020 to 2023 (too few quarters); those quarters are scored with models fitted on everything earlier.

What the numbers say:

- **The solo signal fails where it matters.** Its wins came in 2020 to 2023, when volumes swung and any real count helped.
- **What each addition contributed over solo on the holdout:** splitting by town or destination, nothing (worse); timing inputs, nothing (worse); PortWatch, 0.5 points; a peer's report, nothing (worse); own history, 3.7 points; all together in ridge, 2.3 points. Ridge leaned on the unshared-town share (21%), the gap to the average ratio (19%) and PortWatch (18%).
- **Isolating the company's towns did not help.** National product exports did as well as the municipal signal (9.9 against 12.4 on the holdout), and "unshared towns only" was far worse for Suzano.
- **Smoothing the ratio is the one thing to watch.** The four-quarter average ratio, not named, had the smallest miss before the holdout (8.6 against 9.5) and on it (7.4 against 9.6 for the simple forecast; 9/16). For Minerva it won 18/22 (9.5 v 18.0) and 4/4 on the holdout. It missed the 5% margin on one view, so it does not count; it is the forecaster to re-score after four more quarters.
- **Direction and big moves:** solo called the right side of the simple forecast in 73% of quarters (56% on the holdout) and won 15 of 16 big-move quarters (5 of 6 on the holdout, but with no smaller miss: 17.5 v 17.2).
- **Minerva's export revenue:** customs value in reais (dollars per tonne times the central bank's exchange rate) missed by 16.1 points; tonnes alone, 14.2; dollars without the exchange rate, 16.7; "same growth as last quarter", 12.3. The price side made it worse: half the revenue comes from plants in other countries.

## Lead and timeline

Customs for the quarter is complete about the 8th of the next month: 35 days before CSN Mineração reports, 31 before Suzano, 30 before Minerva, 27 before Klabin, 18 before Vale. Vale reports before CSN Mineração in 96% of quarters (22 days earlier); Klabin before Suzano in 58% (2 days).

Solo forecast before each release (kept companies, average miss):

| Days before release | All tested | Outside 2020-23 | Holdout |
|---|---|---|---|
| 60 | 14.3 | 14.5 | 16.7 |
| 30 | 11.0 | 11.6 | 13.0 |
| 14 | 10.5 | 10.8 | 12.4 |
| 3 | 10.5 | 10.8 | 12.4 |

It is as good as final 14 days out. At 30 days two or three months are in hand; at 60, one or two.

## Limits and next steps

- Klabin's, Minerva's and CSN Mineração's figures are the latest spreadsheet values, not first prints. Release dates come from each site's file catalogue; Suzano's are SEC filing dates.
- Customs data are the current revision; the publication day is assumed.
- Minerva's figure includes home sales, so its ratio is 2.4, not 1.
- Only 48 tested rows for the kept companies; the named model was chosen on 9 rows outside 2020 to 2023.
- Next: re-score the four-quarter average ratio after four quarters; collect ship departures at company-only berths (on `studies/collector_list.csv`), which would time each cargo's arrival.

## Deviations from the design

- Five to eight companies were asked for; six were tested and only two were steady enough to pool.
- Klabin's target is export volume from 2020; Minerva's is Brazil division volume, since the company gives no Brazilian export tonnes.
- One company-level alternative-data category (PortWatch), not two.
- Of the tree models only boosting was run, to keep versions few.
- The CVM open-data portal refused the script (HTTP 403) and was not worked around. File lists came from the public catalogue API behind each company's results page. Minerva's site sends an incomplete certificate chain; the missing public certificate was fetched and verification kept on.

Scripts: `get_data.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), `common.py`, `append_collector.py`, shared `studies/deep_helpers.py`. Outputs: `reported.csv`, `panel.csv`, `customs_monthly.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `sees_company.csv`, `forecasts.csv`, `timeline.csv`, `importance.csv`, `scope_changes.csv`, `analyse_output.txt`. Sources in the source list: Comex Stat, IMF PortWatch, SEC EDGAR. Outside it: company investor sites (Klabin, Minerva, CSN Mineração), Banco Central do Brasil series 3698.
