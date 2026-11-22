# European exporters, deep test: does customs export data forecast the reported figure before the release?

Sixth test under version 2 of the protocol, and the third on customs data. Five European companies make a product that sits in an identifiable line of the export statistics: ASML (chip-making machines, the Netherlands), Ferrari (large-engine cars, Italy), Rémy Cointreau (cognac, France), Mowi (salmon, Norway) and Novo Nordisk (insulin and hormone medicines, Denmark). The question was mostly one of timing: Europe's customs data runs about six weeks behind, and most of these companies report sooner than that.

## Verdicts

**Family verdict: skip.** Nothing here is worth building. Two companies could be tested in full and both failed; three stopped at Stage 0.

Each line: verdict against the simple forecast; quarters won / tested and average miss against the simple forecast's (points of growth); outside 2020 to 2023; the holdout (the last eight quarters, hidden until one final run); lead.

- skip: **ASML** (net system sales). Named forecaster (growth of the latest three public months of Dutch machine exports): 23/47, 26.7 v 27.2; outside 13/31, 27.0 v 23.3; holdout 4/8, 23.8 v 22.2. Solo signal: 18/47, 41.2 v 27.2; holdout 4/8, 32.3 v 22.2. Only one or two of the quarter's three months are public when ASML reports.
- skip: **Ferrari** (shipments in units). Named forecaster (same kind): 8/25, 12.3 v 10.5; outside 2/11, 11.4 v 2.1; holdout 1/8, 13.4 v 2.3. Solo: 6/25, 17.8 v 10.5; holdout 0/8. Two of three months are public, but Ferrari's shipments now move about 2% a year and the customs count moves 12% a quarter.
- not testable: **Mowi** (harvest volume). The signal is the only one that arrives in time (all 13 weeks are public within about ten days of quarter end), but only Q1 2018 to Q3 2022 of the harvest figure could be read by script. For information, on 12 quarters: solo 6/12, 12.8 v 13.9; the last eight of them 3/8, 14.6 v 15.2.
- not testable: **Novo Nordisk** (US sales). Denmark publishes neither its insulin and hormone-medicine export lines nor the destination of most of its pharmaceutical exports (both are marked confidential). What can be seen does not track US sales: 4/24, 19.8 v 8.7.
- not testable: **Rémy Cointreau** (Cognac sales). The customs series is downloaded, but the company's quarterly history was not collected in this run (its site feed refused the script; the year pages that list each release were found too late to parse). Timing only: two of three months are public before a release.

If every quarter were a coin toss, 0.02 of the two fully tested companies would clear the win-count bars by chance. Neither did.

**Multiple-testing warning:** 13 forecasters in all (ASML 3, Ferrari 4, Mowi 3, Novo 3), one run with the holdout hidden and one with it. No fitted model was run (see "First check").

## Terms

- **Customs line:** exports declared at the border under a product code (HS code, the worldwide product list; the EU adds two more digits). Chip-making machines are 8486.20, new petrol cars over 3,000 cc 8703.24.10, plug-in hybrids 8703.60.10, cognac 2208.20.12 and .62, pharmaceuticals chapter 30.
- **Ratio:** the company's reported figure divided by the customs figure for the same quarter. **Solo signal:** the customs months already public, scaled up to a full quarter, times the last known ratio; nothing is fitted ("no-fit").
- **Growth:** the figure against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecast:** "same as a year ago" (zero growth) for ASML, Ferrari and Mowi, "same growth as last quarter" for Novo; whichever was harder before the holdout.
- **Holdout:** each company's last eight quarters, scored once after every choice was frozen.

## Stage 0: timing and access

Readings of the quarter that are public N days before the release (average since 2015; months, or weeks out of 13 for Mowi). "By hand" uses a faster national site where one was found.

| Company | Release after quarter end | 60 days | 30 days | 14 days | 3 days (script) | 3 days (by hand) |
|---|---|---|---|---|---|---|
| ASML | 18 days | 0 | 0.8 | 1 | 1.5 (two only for the fourth quarter) | 1.5 |
| Ferrari | 34 days | 0 | 1 | 2 | 2 | 2 |
| Novo Nordisk | 34 days | 0 | 1 | 2 | 2 | 2 |
| Rémy Cointreau | 28 days (one observed date, applied to all) | 0 | 1 | 1 | 2 | 2 (and 2 at 14 days) |
| Mowi | 43 days to the full report; about 19 to the trading update | 10 of 13 | 13 | 13 | 13 | 13 |

The last month of the quarter arrives after the release for every monthly company: 29 days after for ASML, 14 for Ferrari, 13 for Novo. So "the lead" is a forecast from the first one or two months, public a median 28 days (ASML), 17 (Ferrari) and 18 (Novo) before the release. Mowi is the exception: Norway's weekly salmon exports are complete a median 42 days before the full report (minimum 28) and, if the trading update comes about 19 days after quarter end as in October 2026, about 9 to 16 days before that too. The trading update gives the actual harvest, so it is the date that matters; its history is not on the company's site.

| Source | Result |
|---|---|
| **Eurostat Comext** (SDMX API, dataset DS-045409) | Works with no key: monthly exports by 8-digit product and partner (downloaded from 2010), value and quantity. On 22 November 2026 it held September, stamped 13 November: 44 days. Assumed public on the 16th of the second month after. |
| **Statistics Norway** table 03024 | Works with no key: weekly salmon exports (tonnes and price) from 2000; week 46 was published on Wednesday 18 November, three days after the week ended. |
| **Statistics Denmark** StatBank | Works with no key; September was published on 9 November (40 days). Insulin and hormone medicines to the US show as ".." (confidential), as in Comext. |
| Statistics Netherlands (StatLine) | Open, but its product tables stop at June 2026 and use a coarser code list. No faster than Comext. |
| ISTAT (Italy), French customs | Not probed by script. French customs publishes around the 8th, a week before Comext (assumed, from its calendar); that changes nothing at the release. |
| UN Comtrade preview | Works with no key, but runs months behind. |
| RDW (Dutch vehicle register) | Could not be reached from this machine (name lookup failed). |
| Company figures | ASML: 60 quarters from SEC filings (6-K). Ferrari: 26 quarters from 6-K releases (Q2 2020 on; older layouts not parsed). Novo: 34 quarters from 6-K reports (2025 missing: the layout changed). Mowi: 18 quarters from its news posts; its report PDFs come out garbled in the small PDF reader. Rémy: not collected. |

History before each release is today's revised customs data, not what was first published, and the publication days are assumed.

## First check: does customs see the company?

Before the holdout (`sees_company.csv`):

| Company | Ratio (median; first four → last four quarters) | Ratio moves per quarter | Typical gap between growth and the simple forecast | Growth correlation, year on year | Change correlation, quarter on quarter |
|---|---|---|---|---|---|
| ASML (51 quarters) | 1.00; 1.09 → 1.10 (1.44 in the last four of all) | 14.8% | 24.8 points | 0.42 | 0.40 |
| Ferrari (17) | 0.48; 0.50 → 0.50 | 12.1% | 9.7 (1.7 on the holdout) | 0.60 | 0.10 |
| Mowi (14, all) | 0.45; 0.43 → 0.44 | 10.5% | 8.2 | 0.05 | 0.68 |
| Novo (20) | 0.88; 1.17 → 0.91 (2.1 in the latest four) | 16.6% | 4.9 | 0.10 | -0.15 |

None is steady. The limit set beforehand was 8% a quarter for running fitted models and 5% for trusting last quarter's ratio; every company is above both, so only no-fit forecasters were scored and the four-quarter average ratio was the forecaster named in advance. The correlations have no shared term (reported figure against customs directly).

- **ASML:** Dutch exports of these machines equal ASML's system sales almost exactly over time (ratio 1.00), so customs does see the company. But ASML books a sale when the customer accepts the machine, which can be a quarter or more after it ships, and one machine can cost over EUR 100 million. Over the last four quarters sales ran 44% ahead of exports.
- **Ferrari:** the line also holds Lamborghini and other makers (Ferrari is about half the count), and Ferrari holds its shipments nearly flat by design.
- **Mowi:** its harvest is about 45% of Norway's salmon export tonnes, and it moves with them quarter to quarter (0.68) but not year on year.
- **Novo:** the visible series is all Danish pharmaceuticals to the US plus "country confidential". It bears no relation to US sales (part of the US supply is made in the US, and customs values are prices between Novo's own units).

## Results

Each cell: wins against the simple forecast / quarters, average miss v the simple forecast's.

| Forecaster | All tested | Outside 2020-23 | Holdout |
|---|---|---|---|
| **ASML** (47 quarters, Q1 2015 to Q3 2026) | | | |
| Solo: customs × last ratio | 18/47, 41.2 v 27.2 | 11/31, 45.2 v 23.3 | 4/8, 32.3 v 22.2 |
| Four-quarter average ratio | 18/47, 36.0 | 10/31, 38.0 | 2/8, 36.5 |
| **Growth of the latest three public months *(named)*** | 23/47, 26.7 | 13/31, 27.0 | 4/8, 23.8 |
| **Ferrari** (25 quarters, Q3 2020 to Q3 2026) | | | |
| Solo: units × last ratio | 6/25, 17.8 v 10.5 | 0/11, 16.1 v 2.1 | 0/8, 15.2 v 2.3 |
| Four-quarter average ratio | 7/25, 14.1 | 2/11, 10.5 | 2/8, 10.8 |
| Price side: customs value instead of units | 6/25, 15.8 | 0/11, 15.0 | 0/8, 16.0 |
| **Growth of the latest three public months *(named)*** | 8/25, 12.3 | 2/11, 11.4 | 1/8, 13.4 |
| **Mowi** (12 quarters, Q2 2019 to Q3 2022; for information) | | | |
| Solo: weekly tonnes × last ratio | 6/12, 12.8 v 13.9 | 2/2 | 3/8, 14.6 v 15.2 |
| Four-quarter average ratio | 7/12, 11.8 | 2/2 | 5/8, 11.9 |
| **Novo** (24 quarters, Q2 2018 to Q4 2024; for information) | | | |
| Solo | 4/24, 19.8 v 8.7 | 2/9, 16.7 v 10.6 | 2/8, 19.0 v 12.6 |

By era, ASML's named forecaster: 2015 to 2019, 9/20 (28.4 v 24.7); 2020 to 2023, 10/16 (26.0 v 34.6); holdout 4/8.

- **The solo signal is worse than doing nothing** for ASML and Ferrari. One or two lumpy months scaled up to a quarter, times a ratio that swings 12 to 15%, misses by more than the growth itself.
- **Smoothing the ratio helped a little** (ASML 36.0 against 41.2; Ferrari 14.1 against 17.8), not enough.
- **The timing version was named for both** because it beat the average-ratio forecaster by more than 5% on both views before the holdout. It drops the ratio and uses a full three-month window that ends one or two months early. It was closer than solo in 31 of 47 ASML quarters (6 of 8 on the holdout) but still no better than "same as a year ago", and worse outside 2020 to 2023.
- **Direction and big moves, ASML:** the named forecaster called the right side of the simple forecast 68% of the time and was closer in 14 of the 16 biggest-move quarters (miss 33.0 against 50.1; 3 of 3 on the holdout). That is the one hint of information, and it is a five-month-old window confirming a boom that ASML's own order figures already announce.
- **The other simple forecast:** on ASML's holdout "same growth as last quarter" was harder still (17.7 points), which the named forecaster also failed to beat (4/8).
- **Ferrari's value version** (euros instead of cars) added nothing.
- **Mowi:** called the right side 83% of the time on 12 quarters, with a smaller miss on both simple forecasts, but ten of the twelve fall in 2020 to 2022. A hint, not a result.

## Lead and timeline

ASML's no-fit forecast (four-quarter average ratio; falling back to the latest three public months when no month of the quarter is out), average miss on all tested quarters: 32.7 at 60 days, 41.4 at 30, 43.8 at 14, 36.0 at 3, against 27.2 for the simple forecast. It gets worse as the first month arrives: one month says little about a quarter of machine deliveries. Ferrari: 21.5, 24.1, 15.7 and 15.7 before the holdout, against 14.4. Mowi: 12.8 at 60 days before the report (10 weeks in hand) and the same at 3.

## Limits and next steps

- Mowi is the only idea here with a real lead and it was not tested properly. Next: collect its harvest volume and trading-update dates by hand (about 30 numbers; on `studies/collector_list.csv`), then rerun with the trading update as the release date.
- Customs counts departure, companies book delivery or acceptance. For ASML the gap is the installation and acceptance time; a test of the half-year or full-year figure, where two or three quarters of exports are in hand, would be fairer.
- Rémy Cointreau remains open: its quarterly releases are PDF files listed by year on its publications page.
- Novo Nordisk cannot be tested with customs data at all.
- Ferrari's history starts in 2020, so only three quarters before the holdout lie outside 2020 to 2023.

## Deviations from the design

- Three of five companies stopped at Stage 0 (Novo: confidential line; Mowi and Rémy: reported history).
- Forecasters 3 (destination split) and 5 (exchange rate), and ridge and lasso, were built in `features.py` but never run: the steadiness rule stopped every company at the no-fit forecasters. Ferrari's value version is the only price-side test.
- Forecaster 4 is "growth of the latest three public months", a window ending one or two months early, not exactly a one-month lag.
- No alternative-data input (the Dutch vehicle register was unreachable; Taiwanese and Korean import statistics were not collected) and no peer forecaster (TSMC's monthly revenue and other salmon farmers' updates were not collected).
- Ferrari was separated from other makers only by product line and, for hybrids, by a floor of EUR 150,000 a car; not by region of origin.
- Only one figure per company: no ASML regions, Ferrari car revenue or Mowi price.
- Mowi's and Novo's "holdouts" are the last eight quarters that could be read (to Q3 2022 and Q4 2024).
- Mowi's release date is the full report; Rémy's timing uses one observed release date.

Scripts: `get_data.py` (signals), `get_reported.py` (ASML, Ferrari, Novo from SEC filings), `get_mowi.py`, `secutil.py`, `common.py`, `pdftext.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), `append_collector.py`, shared `studies/deep_helpers.py`. Outputs: `*_reported.csv` (one source URL per row), `panel.csv`, `customs_sub.csv`, `features.csv`, `timing.csv`, `summary.csv`, `verdicts.csv`, `sees_company.csv`, `forecasts.csv`, `timeline.csv`, `scope_changes.csv` (empty: no quarter was excluded; restated year-ago figures are taken from the same release), `analyse_output.txt`. Sources in the source list: Eurostat Comext, SEC EDGAR, UN Comtrade, RDW. Outside it: Statistics Norway, Statistics Denmark, Statistics Netherlands, the ECB's exchange rates, mowi.com.

## Update: Mowi and Rémy Cointreau (22 November 2026)

The two companies left untested now have their own figures. **The company figures came through the owner's Quartr connection** (the companies' own results slides, one page link per value in `mowi_reported.csv` and `remy_reported.csv`); every signal is still free public data already in `data/`. Nothing new was downloaded.

- build with caution: **Mowi** (harvest volume, tonnes). Named forecaster (Norway's weekly export tonnes × the average of the last four ratios): 17/30 quarters won, miss 9.8 v 11.9 points; outside 2020 to 2023 11/14, 6.8 v 12.4; holdout 7/8, 6.9 v 12.9. Whole quarter public a median 42 days before the full report and, on an assumed date, about 17 before the trading update.
- build with caution: **Rémy Cointreau** (Cognac division sales). Named forecaster (first two months of French cognac export value × the average of the last four ratios): 14/21, 11.2 v 19.4; outside 2020 to 2023 8/11, 8.3 v 14.0; holdout 5/8, 9.6 v 13.6. Two of three months are public a median 11 days before the sales release (minimum 6).

**What was collected.** Mowi: total harvest for Q4 2018 and Q4 2022 to Q3 2026 (the 18 older news-post figures were kept and agree wherever re-read; yearly sums match the printed totals), plus Norway's harvest and "price achievement" (Mowi's price as a percentage of the market reference price) for Q4 2018 to Q3 2026. Rémy: 26 quarters, June 2020 to September 2026. Checks against the ideas list: Mowi 185,641 tonnes (listed as 186,000), Norway 133,788 (134,000), Rémy EUR 196.8m (same).

**Does the signal see the company?** (before the holdout)

| | Ratio (median; first four → last four) | Ratio moves per quarter | Growth correlation, year on year | Change correlation, quarter on quarter |
|---|---|---|---|---|
| Mowi total ÷ Norwegian export tonnes | 0.46; 0.41 → 0.52 | 12.0% | 0.15 | 0.80 |
| Mowi Norway ÷ the same | 0.27; 0.24 → 0.31 | 9.4% | 0.09 | 0.89 |
| Rémy Cognac sales ÷ French cognac export value | 0.23; 0.26 → 0.23 (range 0.18 to 0.41) | 22.3% (11.6% against the same quarter a year before) | 0.89 | 0.61 |

No term is shared between the two sides. Mowi's share of Norway's exports drifts up and swings with the season, so the smoothed ratio was named for the total. Rémy's "share" is not a true market share: its sales are booked at its own distributors' prices and include France, while customs records the price to the importer. It averages about a quarter of export value and is far from steady, mostly by season; year on year the two move together (the 2021 to 2023 boom and bust).

**Results** (wins against "same as a year ago", the harder simple forecast for both; miss v its miss)

| Forecaster | All tested | Outside 2020-23 | Holdout (Q4 2024 to Q3 2026) |
|---|---|---|---|
| Mowi total: solo (last ratio) | 14/30, 12.2 v 11.9 | 8/14, 10.4 v 12.4 | 4/8, 10.2 v 12.9 |
| **Mowi total: four-quarter ratio *(named)*** | 17/30, 9.8 | 11/14, 6.8 | 7/8, 6.9 |
| Mowi total: signal growth on last year | 19/30, 11.3 | 12/14, 8.5 | 7/8, 7.7 |
| Mowi Norway: solo *(named for this figure)* | 17/27, 10.1 v 14.8 | 9/11, 8.4 v 16.2 | 7/8, 8.8 v 17.0 |
| Rémy: solo | 11/21, 20.5 v 19.4 | 6/11, 10.0 v 14.0 | 4/8, 10.9 v 13.6 |
| **Rémy: four-quarter ratio *(named)*** | 14/21, 11.2 | 8/11, 8.3 | 5/8, 9.6 |
| Rémy: litres, growth on last year | 15/21, 15.2 | 7/11, 11.4 | 4/8, 10.5 |

- **Mowi:** right side of the simple forecast 73% of the time (8/8 on the holdout) and closer in all 10 biggest-move quarters (7.3 v 22.8). But it lost in 2020 to 2023 (6/16, 12.4 v 11.4), and four holdout quarters include Nova Sea (bought October 2025), which flatters any forecast against "same as a year ago". Without them: 13/26, 10.4 v 11.2; holdout 3/4, 8.1 v 9.7. Norway's own harvest is tracked better than the group total.
- **Rémy:** right side 86% of the time, closer in 6 of 7 big-move quarters. Against "same growth as last quarter", which was harder on the holdout (miss 10.9), it won only 3/8. Litres and the US-plus-Asia split added nothing.

**Limits.** Quartr lists no Mowi trading updates, so only the 19 October 2026 date is known; the 17-day lead assumes the same timing every quarter. Mowi's Norway figure for 2018 and all figures for 2015 to 2017 were not collected (budget). Rémy's releases before July 2021 and October 2021 are not in Quartr: five release dates are estimates (flagged), and ten comparison-year figures come from the following year's deck. Rémy has only 13 tested quarters before the holdout, 10 of them in 2020 to 2023. Its regional mix by division was not read, so no weighted destination split was run. Customs history is today's revised data.

**Multiple testing:** 12 forecasters (Mowi 3, Mowi Norway 3, Rémy 6), no fitted models, one holdout run. ASML, Ferrari and Novo Nordisk are unchanged; `features.py` and `analyse.py` were not rerun. Scripts: `make_reported_quartr.py`, `analyse_mowi_remy.py` (`--no-holdout`); outputs `mowi_remy_summary.csv`, `mowi_remy_forecasts.csv`, `mowi_remy_sees_company.csv`, `analyse_mowi_remy_output*.txt`.
