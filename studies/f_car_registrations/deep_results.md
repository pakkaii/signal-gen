# Car registrations, deep test: do free registration counts forecast the deliveries car makers report?

Seventh test under version 2 of the protocol, and the first under the owner's rules of 22 November 2026 (part of a period is enough; a segment of 15% or more is enough). A registration is the moment a new car gets its number plate, usually within days of hand-over. Six car makers publish their deliveries within 1 to 29 days of the period's end. This test asks whether free registration counts, complete or part-complete before that release, forecast the figure.

## Verdicts

**Family verdict: build with caution, on one company.** Europe-wide registrations of Volkswagen Group cars, public for the first two months of each quarter, forecast the group's Western Europe deliveries closely and three weeks before Volkswagen reports. The same method fails for Tesla. The other four companies could not be tested by script today: three because the company's own history is not machine-readable, one (NIO) because the only signal is a hand-collected weekly figure. Only two companies were scored, so the family rests on one result with 14 quarters.

Each line: quarters won / tested and average miss against the simple forecast's (points of growth); outside 2020 to 2023; the holdout (the last eight quarters, hidden until one final run); direction; lead.

- **worth building: Volkswagen Group (Western Europe deliveries).** Solo forecaster, nothing fitted: 11/14, 3.5 v 7.7; outside 2020-23 8/10, 2.5 v 3.5; holdout 6/7, 0.8 v 3.2. Right side of the simple forecast 93% of the time, 5/5 big-move quarters. Lead by script: the forecast is final a median 21 days before the release. Caveat: only 14 quarters, with gaps (see Limits).
- **skip: Tesla (total deliveries).** Named forecaster (four-quarter ratio): 2/14, 95 v 20; outside 2020-23 2/11, 27.2 v 15.9; holdout 2/8, 22.6 v 16.4. Solo: 4/14; holdout 4/8, 17.3 v 16.4. Two months of European registrations do not tell you Tesla's quarter.
- **not testable: Polestar (retail sales).** The scripted countries (Germany and Finland) see 8% to 14% of sales, under the 15% rule, and the Dutch register was down on the test day. Eight quarters of the reported figure were read.
- **not testable: BMW Group (battery-electric deliveries).** The signal is ready (German battery-electric BMW and MINI registrations, 22% of the figure in Q3 2026, public a week before BMW reports), but BMW's history is in press releases a script could not collect within the effort cap. About 27 numbers typed by hand would unlock it.
- **not testable: Renault Group (quarterly sales).** Europe-wide registrations are 58% of the figure and normally arrive a week before the release, but Renault's history sits behind a page a script may not read. Renault also posts monthly sales on its own site; if those come first, this is "no lead".
- **not testable: NIO (monthly deliveries).** By script nothing exists before NIO's day-1 release. Test with hand work: weekly Chinese insurance registrations typed from news articles (`hand_downloads.md`).

If every quarter were a coin toss, 0.05 of the 2 scored companies would clear the win-count bars by chance. **Versions tried:** 7 formulas on 2 companies (13 scored; nothing fitted), each at 4 points on the timeline, with three runs before the holdout while the scoring rules were corrected (see Deviations). The holdout was scored once.

## Terms

- **Deliveries / retail sales:** cars handed to customers, counted by the company. **Registrations:** cars given a number plate, counted by the state. **Maker group:** all brands of one company (Volkswagen, Audi, Skoda, Seat, Cupra, Porsche).
- **Growth:** the quarter against the same quarter a year earlier, percent. **Miss:** average absolute error in points of growth. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecasts:** "same growth as last quarter" and "same as a year ago" (growth of zero). The harder one before the holdout was chosen per company: last quarter for Tesla (22.4 v 42.2), a year ago for Volkswagen (12.2 v 21.9).
- **Ratio:** reported deliveries divided by registrations for the full quarter. **Solo:** registrations public at release, scaled to a full quarter by last year's monthly pattern, times last quarter's ratio. **No-fit:** a formula with nothing estimated.
- **Holdout:** Q4 2024 to Q3 2026.

## Stage 0: what a script can read

| Source | Script? | History by brand | Public after the month | Covers |
|---|---|---|---|---|
| **ACEA** monthly release (Europe-wide, by maker group) | Yes: the site's own listing gives each release's date; the PDF tables parse | June 2020 on (2019 via prior-year columns); Tesla from February 2022. Older posts link to the wrong month's file | median 22 days (17 to 30) | EU + EFTA + UK, cars only |
| **KBA** table FZ 10 (Germany) | Yes, at one file per 30 seconds as its robots file asks | Catalogue from 2004; April 2020 on downloaded; battery-electric split | median 6 days (5 to 11), date printed in the file | Germany |
| **Traficom** (Finland) | Yes, keyless | 2014 on, by make and fuel | 3 to 5 days | Finland |
| **RDW** (Netherlands) | **Down on 22 Nov 2026** (no address for the portal; RDW's site reports a fault) | Could not be checked | Daily | Netherlands |
| **OFV** (Norway) export file | Yes (allowed path, CC-BY) | None: this year and last, top makes | Daily | Norway |
| Norway's and Denmark's statistics offices | Yes | No monthly table by make | | |
| **EU-EVs** | No: robots file bars the brand and model pages | Hand only | | |
| **SMMT** (UK) | Top ten models only | None by brand | | inside ACEA |
| **CnEVPost** (China, weekly) | No: news articles, unofficial | Hand only | 2 to 3 days after each week | China |

Company history: Tesla from SEC filings (35 quarters); Volkswagen from its press-release tables (33 quarters; 2019 Q1-Q2, most of 2020 to 2022 and Q1 2026 are in PDFs); Polestar from SEC filings (8 quarters; earlier ones are worded differently and one was restated); NIO's monthly releases are in SEC filings (80 filed on days 1 to 3 of a month); BMW and Renault not readable. Full table: `timing.csv`.

**The Dutch check asked for could not be run.** The query is in `get_data.py` (a server-side count by make and month); the comparison with Dutch industry totals has to wait for the portal.

## Timing

| Company | Reports after | Europe-wide months public | German months public |
|---|---|---|---|
| Tesla | 2 days | 2 of 3 (the second a median 11 days before) | 2 of 3 |
| Polestar | 9 days | not shown separately | 3 of 3 (2.5 days before) |
| Volkswagen | 12 days | 2 of 3 (21 days before) | 3 of 3 (5 days before) |
| BMW | 13 days | 2 of 3 | 3 of 3 |
| Renault | 29 days | 3 of 3 in most quarters (day 22) | 3 of 3 |
| NIO | 1 day | none | none |

No company publishes before any useful part of the signal exists, so none is "no lead" on timing alone, except possibly Renault through its own monthly files.

## First check: do registrations see the company?

| Company, source | Share of the figure (median; first → last) | Ratio movement per quarter | Typical change in growth | Correlation of growth | Correlation of changes |
|---|---|---|---|---|---|
| Volkswagen, Europe-wide (19 quarters) | 104%; 107 → 105 | 1.7% | 5.8 points | 0.98 | 0.90 |
| Volkswagen, Germany (16) | 35%; 32 → 35 | 4.2% | 5.8 | 0.91 | 0.82 |
| Volkswagen, Finland (33) | 0.7% | 7.8% | 5.8 | 0.45 | 0.24 |
| Tesla, Europe-wide (18) | 18%; 10 → 18.5 | 12.2% | 18.1 | 0.93 | 0.80 |
| Tesla, Germany (25) | 3.3% | 28% | 18.1 | 0.70 | 0.88 |
| Polestar, Germany (8) | 8.3% | 21% | 10.9 | 4 quarters only | |

Volkswagen is seen almost one for one: the Europe-wide count is the same cars as the Western Europe figure (plus a few countries, less vans and trucks), and the ratio moves 1.7% a quarter against growth that changes by 6 points. Tesla is seen on full quarters (0.93), but Europe is a fifth of its deliveries and that fifth swings 12% a quarter. Because the ratio moved more than 5%, the four-quarter ratio was named for Tesla in advance. Finland fails the check and was dropped.

## Results

Each cell: wins against the simple forecast / quarters, average miss v the simple forecast's.

**Volkswagen Group**

| Forecaster | Before holdout | Holdout | All | Outside 2020-23 |
|---|---|---|---|---|
| **Solo: Europe-wide × last ratio *(named)*** | 5/7, 6.2 v 12.2 | 6/7, 0.8 v 3.2 | 11/14, 3.5 v 7.7 | 8/10, 2.5 v 3.5 |
| Europe-wide × four-quarter ratio | 3/4, 4.7 | 5/7, 1.3 | 8/11, 2.5 v 4.1 | 7/10, 2.7 |
| Europe-wide growth, no ratio | 5/7, 5.1 | 5/7, 2.2 | 10/14, 3.6 | 7/10, 2.8 |
| Germany × last ratio | 3/5, 8.0 | 4/7, 2.9 | 7/12, 5.0 v 6.1 | 5/10, 3.9 |
| Germany growth, no ratio | 4/6, 8.2 | 5/7, 3.1 | 9/13, 5.5 v 8.0 | 6/10, 3.8 |
| Blend: Europe-wide months, Germany for the third | 4/6, 4.1 | 4/7, 2.4 | 8/13, 3.2 v 8.0 | 5/10, 2.5 |
| Lag: months moved one earlier | 6/7, 3.1 | 4/7, 3.0 | 10/14, 3.0 | 6/10, 3.4 |
| The other simple forecast (last quarter) | 21.9 | 4.7 | 13.3 | 6.1 |

**Tesla**

| Forecaster | Before holdout | Holdout | All | Outside 2020-23 |
|---|---|---|---|---|
| Solo: Europe-wide × last ratio | 0/6, 151 v 26 | 4/8, 17.3 v 16.4 | 4/14, 75 v 20 | 4/11, 24.0 v 15.9 |
| **Europe-wide × four-quarter ratio *(named)*** | 0/6, 192 | 2/8, 22.6 | 2/14, 95 | 2/11, 27.2 |
| Europe-wide growth, no ratio | 0/7, 251 | 3/8, 26.3 | 3/15, 131 | 3/11, 28.6 |
| Germany × last ratio | 1/13, 72 v 22 | 3/8, 27.7 | 4/21, 55 v 20 | 3/11, 31.8 |
| Lag: months moved one earlier | 1/7, 40 | 3/8, 22.0 | 4/15, 30 | 4/11, 20.8 |
| The other simple forecast (a year ago) | 45.4 | 10.6 | 33.3 | 9.5 |

- **Volkswagen: the plain solo forecaster carries the result, and no addition beat it on the holdout.** The four-quarter ratio (1.3), growth without a ratio (2.2), the German third month (2.4), Germany alone (2.9) and the lag (3.0) all missed by more than solo (0.8); none was closer than solo in more than 2 of 7 quarters. The lag was best before the holdout and worst of the Europe-wide versions on it, so it is not counted.
- **Germany alone is not enough.** With a third of the figure and all three months public it barely beats the simple forecast (5.0 v 6.1; 3.9 v 3.5 outside 2020-23). Two months of the right countries beat three months of one.
- **By era, Volkswagen solo:** 2020-23, 3/4 (5.8 v 18.2); 2024 before the holdout, 2/3; holdout 6/7. On the holdout it also beat the other simple forecast in 7/7.
- **Tesla: registrations through the second month mislead.** Tesla ships to Europe in waves that land in the last month of a quarter. April and May 2022 show 1,467 and 1,466 Tesla registrations Europe-wide and June 23,223; a year later April and May were 14,030 and 29,819. Growth read off the first two months was +1,395% for a quarter that grew 83%. On the holdout the forecasters called the right side of the simple forecast in 7 of 8 quarters but missed by more than it, and "same as a year ago" (10.6) beat everything.
- **Pooled model:** not run. The design needed three testable companies; there were two.

## Lead and timeline

Volkswagen, solo forecast (average miss v simple, all tested):

| Days before release | Europe-wide months public | Miss | Holdout |
|---|---|---|---|
| 30 | 1 | 5.4 v 8.1 (8/13) | 3.3 v 3.3 |
| 14, 7 and 1 | 2 | 3.5 v 7.7 (11/14) | 0.8 v 3.2 |

The forecast is as good as it gets once the second month is published, a median 21 days before the release and about 9 days before the quarter ends. **Lead by script: 21 days. By hand: the same** (no faster Europe-wide source; the German third month, 5 days before the release, did not improve it). Tesla: the last input is public 11 days before the release, to no use.

## Limits and next steps

- **Fourteen quarters, with gaps.** Volkswagen's tested quarters are the fourth quarters of 2020 to 2023 and ten quarters from 2024 (Q1 2026 missing). Seven were before the holdout. The 13 missing quarters are in PDFs (`hand_downloads.md`).
- Eight of Volkswagen's earlier figures come from the prior-year column of a later release (revised numbers), with release dates assumed at 12 days.
- ACEA counts cars; Volkswagen's figure includes vans and trucks. ACEA's publication dates are recorded; the 2019 figures and Finland's dates are estimated.
- Tesla could still be tested on its China and Europe volume with the third month, by hand (weekly Chinese insurance figures; Dutch and Norwegian daily counts once collected).
- Next: type BMW's and Renault's histories, rerun the Dutch download, start the collectors (four rows added to `studies/collector_list.csv`), and re-score Volkswagen after four more quarters.

## Deviations from the design

- **Dutch RDW data, the planned starting point, was unreachable**, so the fleet-versus-new-registrations check was not done and Polestar fell below the 15% rule.
- Two companies scored, not six; no pooled ridge; no country split weighted by sales mix (the mix is not published by country). The blend of Europe-wide and German months stands in for it.
- **German history: the results above use April 2020 onward, but `data/kba/` now holds January 2015 onward.** Several copies of the German download ran at the same time by mistake (background runs thought to have ended had not), and they finished after the analysis was frozen. Two consequences. First, for about 40 minutes KBA received up to four or five requests a minute instead of the two its robots file asks for; the script itself waits 30 seconds, so run only one copy. Second, rerunning `build_panel.py` will pick up the extra months and change the two German rows and the blend row for Volkswagen (adding 2016 to 2019 quarters); the Europe-wide forecasters, including the named ones, do not use German data. The reader for the 2015 to 2017 `.xls` files has not been tested, and a rerun of `analyse.py` without `--no-holdout` would score the holdout a second time.
- Before the holdout the scoring was corrected three times: the simple forecast is chosen per company, not pooled; quarters with only German data are scored for the German forecasters; and the protocol's rule that no challenger is named with fewer than 12 quarters before the holdout was applied (the lag version would otherwise have been named for both).
- Polestar's 8 quarters were typed from the SEC releases the script downloaded (`polestar_reported.csv`).

Scripts: `get_data.py`, `parsers.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout` hides the last eight quarters), `append_collector.py`, shared `studies/deep_helpers.py` and the PDF reader in `studies/f_korea_exporters/pdftext.py`. Outputs: `panel.csv`, `registrations_monthly.csv`, `features.csv`, `summary.csv`, `verdicts.csv`, `sees_company.csv`, `timeline.csv`, `forecasts.csv`, `timing.csv`, `scope_changes.csv`, `hand_downloads.md`, `analyse_output.txt`. Sources outside the source list: Traficom (Finland), Volkswagen Group's press site, SEC EDGAR.

## Update, 22 November 2026: Volkswagen with 12 more quarters

The 12 quarters of Western Europe deliveries that a script could not read (Q1 and Q2 2019, the first three quarters of 2020, 2021 and 2022, and Q1 2026) were read from Volkswagen's interim reports through the owner's Quartr connection (`vw_reported_extra.csv`, one document link per value). The reports give passenger cars and trucks in separate tables, both running totals from January; the figure used is the two added together, less the earlier quarters.

- **Check against known figures:** the sums reproduce five press-release figures within 1% (Q3 2019 to within 18 vehicles). From 2020 the truck table covers a slightly wider region ("EU27+3"), so ten of the twelve values run about 0.75% above the press-release definition. They were not adjusted.
- **Release dates** for these quarters are estimated at 12 days after quarter end, Volkswagen's usual gap.

Result for the forecaster named in the original run (Europe-wide registrations times last quarter's ratio, no fitting):

| | Quarters won | Miss against the simple forecast's (points of growth) |
|---|---|---|
| All tested | 19 of 25 | 6.7 against 13.9 |
| Outside 2020 to 2023 | 9 of 11 | 2.6 against 3.7 |
| Last eight quarters | 7 of 8 | 1.0 against 3.4 |

Direction right 92% of the time; all 9 of the biggest-move quarters won.

**Verdict for Volkswagen: worth building,** with one caveat: only 11 quarters fall outside 2020 to 2023, one short of the 12 the rule asks for.

With the longer history, the script's naming rule would now choose a blend that adds German registrations for the missing third month (18 of 25; 5 of 8 on the last eight, miss 2.3). It is not counted: the last eight quarters had already been seen when the rule picked it, and it did worse on them than the plain version.

**German data in this update.** The rerun for this update read whatever German monthly files were in `data/kba/` at the time, which by then included months before April 2020 (see the note under "Deviations" on how they were downloaded). That affects only the "Germany alone" and blend rows, which are for information. The Volkswagen verdict rests on the Europe-wide figures and uses no German data.


## Update, 22 November 2026: BMW, Renault and Polestar

The three companies whose own history a script could not read were read from their reports through the owner's Quartr connection (`bmw_reported.csv`, `renault_reported.csv`, four more rows in `polestar_reported.csv`; one document link per value; written by `make_reported_quartr.py`). No figure was estimated: each is printed, or is one printed running total minus another. The signals are unchanged and free (Europe-wide and German registrations). The test is in `analyse_new.py`, separate from `analyse.py`, so nothing changed for Volkswagen or Tesla (their rows in `panel.csv` and `features.csv` were checked to be identical).

**Verdicts** (quarters won / tested and average miss against the simple forecast's, in points of growth):

- **skip: BMW Group (battery-electric deliveries).** Named forecaster (German battery-electric registrations of BMW and MINI times the four-quarter ratio): 6/19, 30.0 v 21.0; outside 2020-23 3/11, 21.3 v 14.0; last eight quarters 3/8, 20.8 v 14.6. The plain version: 8/19, 24.0 v 21.0; last eight 4/8, 14.5 v 14.6. Direction right 68%, big moves 5 of 7.
- **promising but too few quarters to trust: Renault Group (worldwide sales).** Europe-wide registrations times last quarter's ratio: 9/15, 5.5 v 6.1; outside 2020-23 7/11, 4.5 v 5.9; last eight 6/8, 4.3 v 6.9. Direction right 60%, big moves 4 of 5. The script's mechanical label is "build with caution"; it is marked down for the two reasons below.
- **not testable: Polestar (retail sales).** German registrations cover 7% of sales (under the 15% rule), and only 8 quarters have a year-ago figure on the new definition, all inside the last eight.

**What was read.** BMW: 27 quarters, Q1 2020 to Q3 2026. Renault: 20 quarters on today's scope, Q3 2021 to Q3 2026 (Q4 2021 missing), plus 6 older figures that include Russia and are not used. Polestar: Q4 2023 to Q3 2024 as restated. Checks against figures already held: BMW Q3 2026 110,257, Renault Q3 2026 497,799 and Polestar Q4 2024 12,256 (rebuilt by subtraction) all match exactly.

**Does the signal see the company?**

| Company, source | Share of the figure (median; lowest) | Ratio movement per quarter | Typical change in growth | Correlation of growth |
|---|---|---|---|---|
| BMW, Germany battery-electric (23 quarters) | 17%; 10% | 14.7% | 24 points | 0.29 |
| Renault, Europe-wide (20) | 56%; 50% | 2.8% | 5.3 points | 0.93 |
| Renault, Germany (20) | 6% | 12.3% | 5.3 | 0.37 |
| Polestar, Germany (12) | 7% | 21.5% | 20.7 | 0.22 |

- **BMW fails this check.** Germany is a sixth of BMW's electric deliveries and that share swings between 10% and 38% (German subsidies ended in December 2023 while sales elsewhere kept growing). Its registrations are also uneven inside a quarter (the third month is 19% to 56% of the quarter).
- **Renault is seen well, but its growth is small.** The ratio moves 2.8% a quarter and Renault's sales typically grow or shrink by about 4%, so the noise is nearly as large as the thing being forecast. Renault's registrations are even through the quarter (third month 35% to 46%), so two months are a fair sample.
- **Why Renault is marked down.** Before the last eight quarters the forecast lost (3/7, 6.9 v 5.2), then won 6/8: a record that flips is not counted under the protocol. And on the last eight quarters "same as a year ago" (4.0) was slightly closer than the forecast (4.3). Re-score after four more quarters.

**Lead.** Renault: the forecast is as good as it gets once the second month of the Europe-wide table is out, a median 28 days before Renault's release. Renault publishes half-year and full-year sales in a separate release about 18 days after the period (17 January 2024 and 20 January 2026 are in its documents), before the third month of the table; the other dates are estimated. Whether Renault posts monthly sales files before the Europe-wide table appears is **unverified**; "no lead" does not apply either way, because two months of registrations are public before the quarter ends. BMW: German figures are out about 7 days before the usual release date, but in October 2025 BMW reported on day 7, before the German September file.

**Limits.** 25 of BMW's 27 release dates and 7 of Renault's 20 are estimated. BMW's 2020 figures and two 2024 running totals (first quarter, nine months) come from the prior-year column of a later report (where both versions are known they differ by 10 cars). BMW's total deliveries and Europe split were not collected by quarter. Versions tried: 3 formulas for BMW, 6 for Renault, nothing fitted; the last eight quarters were scored once. The Dutch register was not retried: another study's downloader was still running, and the rule is one downloader at a time.

## Independent review, 22 November 2026: Volkswagen

Three reviewers checked the Volkswagen result. Two kept it at worth building; one put it at caution. Recorded as **promising but too few quarters to trust**: the rule needs 12 quarters outside 2020 to 2023 and there are 11, all from 2024 on, and 8 of them are the last eight, which were scored once on 14 quarters and again after 12 quarters were added. No use of future data was found. One more quarter (Q4 2026, due January 2027) would settle it. See `studies/REVIEW_OF_PASSES.md`.

## Live forecast for October to December 2026 (set up 27 December 2026)

`forecast_live.py` uses the plain form named in the test: cars registered in October and November, scaled to a quarter, times last quarter's ratio of deliveries to registrations. Its check gives the published scores (19 of 25; 9 of 11 outside 2020 to 2023; 7 of the last 8). The one to beat is a year ago, 879,800 vehicles. It must be saved by 8 January 2027: Volkswagen has reported 9 to 20 days after a quarter ends.

**The owner has to supply the two monthly numbers.** On 27 December 2026 the robots file of ACEA, the carmakers' association that publishes the registrations, let ordinary scripts in but named Claude among the robots it keeps out. Only that file was opened. Under this project's rules nothing more is fetched there without a ruling, so the script makes no web request. `get_data.py acea` should not be run again for the same reason.

**What the twelfth quarter decides.** With it there are 12 quarters outside 2020 to 2023, and the idea gets its first verdict by the usual bar.

**Saved on 27 December 2026.** The owner downloaded ACEA's releases of 24 November and 22 December 2026 and handed them over. Volkswagen Group, EU + EFTA + UK: 286,055 cars in October and 287,793 in November (source: ACEA). Our forecast is 823,281 vehicles, 6.4% below a year ago. A year ago (the one to beat) is 879,800; last quarter's growth carried on gives 854,813. If Volkswagen reports fewer than about 851,540 vehicles, ours is the closer one.
