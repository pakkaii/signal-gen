# Cheniere Energy, deep test: can free data count its LNG cargoes before it reports?

Test date 22 November 2026. Cheniere chills natural gas into liquid (LNG, liquefied natural gas) at two terminals it owns, Sabine Pass in Louisiana and Corpus Christi in Texas, and loads it onto tankers. Each quarter it reports the cargoes exported and their volume in TBtu (trillion British thermal units, a measure of energy), about 37 days after the quarter ends.

## Verdict

**build with caution: the US Department of Energy publishes a list of every LNG cargo, and for these two terminals it is Cheniere's own figure almost exactly. Two of a quarter's three months are now public before Cheniere reports, and a no-fit forecast from them roughly halves the simple forecast's miss.** Named forecaster (official months, scaled to the quarter, times last quarter's ratio), volume in TBtu:

| | Quarters won | Miss v the simple forecast's (points of growth) | Miss in TBtu |
|---|---|---|---|
| All tested (Q1 2018 to Q3 2026) | 22 of 35 | 6.3 v 10.8 | 21 v 43 |
| Outside 2020 to 2023 | 13 of 19 | 5.2 v 9.4 | 15 v 33 |
| 2024 on | 7 of 11 | 2.1 v 5.4 | 12 v 31 |
| Holdout (Q4 2024 to Q3 2026) | 5 of 8 | 2.3 v 5.7 | 13 v 33 |

Right side of the simple forecast 77% of the time; 11 of the 12 biggest-move quarters won. It is "caution", not "worth building", because the win rate is 63% (the bar is 70%; 22 wins in 35 coin tosses happens 9% of the time by luck), and because in the eight quarters with no new production unit "same as a year ago" was closer (2.4 v 3.6). The miss, though, is smaller in every view and against all three simple forecasts on the holdout.

**Cargo count (second figure):** the rule named the blend with PortWatch: 20 of 29, 3.7 v 9.5 points; holdout 5 of 8, 1.75 v 4.9 points, or 2.9 v 8.0 cargoes on about 180.

**Versions tried:** 9 formulas and 2 ridge models on volume, 9 formulas on cargoes (20 scored), at 5 points on the timeline. Two runs before the holdout; the holdout forecasts were produced once (see Deviations).

## Terms

- **Train:** one production unit at a terminal. **Substantial completion:** hand-over of a finished train from builder to owner.
- **Growth:** the quarter against the same quarter a year earlier. **Miss:** average absolute error. **Win:** a quarter where the forecast was closer than the simple forecast.
- **Simple forecasts:** "same level as last quarter", "same growth as last quarter", "same as a year ago". The hardest before the holdout was the level one (12.4 points v 29.4 and 30.6), so it is the one to beat.
- **Ratio:** Cheniere's figure divided by the count. **No-fit:** a formula with nothing estimated. **Ridge:** a linear model that shrinks weak inputs.
- **Holdout:** the last eight quarters, hidden until the final run.

## Stage 0: the sources, measured on the test day

| Source | Script? | History | Newest record and lag | How clean |
|---|---|---|---|---|
| **DOE cargo list** ("U.S. LNG Exports and Re-Exports Details", energy.gov) | Yes, keyless | Every cargo since February 2016: date, ship, terminal, volume | August 2026, posted 22 October: **52 days** after month end. Monthly, around the 22nd to 27th | Exact, by terminal |
| **EIA** exports by point of exit | Yes, keyless workbook | Sabine Pass 2016, Corpus Christi 2018 | August 2026, stamped 28 October: 58 days | Same numbers as DOE, no cargo count, six days later |
| **EIA weekly vessel counts** | **Gone** | Text only; EIA's robots file bars the archive | The page says 22 January 2026 was the last issue | |
| **IMF PortWatch** | Yes, keyless | Daily from 2019 | 13 November: 9 days old, refreshed weekly (11 assumed) | Port level, all tankers. Sabine Pass port: usable. Corpus Christi port: not |
| **MarineCadastre** ship-tracking archive | Not downloaded | 2009 on | Months late | Berth level; back-testing only |
| **AISStream** | Needs a free key | None | Live | Berth level once recorded |
| **Cheniere's releases** (SEC EDGAR) | Yes | 39 quarters with a release date, Q1 2017 to Q3 2026 | Median 37 days after quarter end (29 to 57) | The figure |

**The lag was not "about two months", and it changed.** For data months up to August 2023 the dates printed on DOE's site show 75 to 77 days (the August 2023 file, posted 15 November 2023, was opened and ends on 31 August). From September 2023 it is 52 to 58 days. So one month of a quarter was public at release until 2023 (two for fourth quarters), and two since Q4 2023. No dates survive for months before April 2021 (the 76-day rule is assumed) and few between October 2023 and February 2026 (the 25th of the second month after is assumed; the three Decembers and all of 2026 are measured). The creation date inside the older PDFs is a template's date and was not used.

**Cheniere inside the quarter:** months are even on average (33.7%, 32.9%, 34.0% of the quarter), but a single month ranged from 13.5% to 53.2%, and in 16 of 34 quarters the first month scaled up missed the quarter by more than 5%. Part-period data is a fair sample except in start-up, shutdown and maintenance quarters.

Cheniere gives no monthly figures, so "no lead" does not apply.

## First check: does each count see the company?

| Count | Ratio movement per quarter | Typical quarterly change of the figure | Correlation of quarterly changes | Of changes in growth |
|---|---|---|---|---|
| DOE volume v TBtu (38 quarters) | 0.5% | 6.5% | 1.00 | 1.00 |
| DOE cargo count v cargoes | 0.0% (median) | 6.4% | 1.00 | 1.00 |
| PortWatch calls, Sabine Pass port (30) | 4.2% | 4.6% | 0.88 | 0.89 |
| PortWatch calls, Corpus Christi port | 5.6% | 4.6% | 0.12 | 0.14 |
| PortWatch calls, both ports | 4.7% | 4.6% | 0.49 | 0.45 |
| PortWatch export tonnes, both ports | 6.4% | 6.3% | 0.24 | 0.30 |

- **The DOE list is the figure.** The cargo count matched Cheniere's exactly in most quarters from 2017 to 2024. Since Q2 2025 the list runs 3 to 5 cargoes (2% to 3%) short each quarter. A copy of the list as posted in November 2023 is within 0.6% of today's for every month from 2017 to August 2023, so past months are not revised much.
- **PortWatch sees Sabine Pass only.** About 1.5 tanker calls per LNG cargo there; at Corpus Christi about 7, because it is a major oil port. The Corpus Christi count was dropped. Golden Pass, another company's plant on the Sabine waterway, shipped its first cargo in April 2026, so even the Sabine count is getting dirtier.

## Results, volume (wins / quarters, miss in points)

| Forecaster | Before holdout | Holdout | All | Outside 2020-23 | 2024 on |
|---|---|---|---|---|---|
| **Solo: official months × last ratio *(named)*** | 17/27, 7.5 v 12.4 | 5/8, 2.3 v 5.7 | 22/35, 6.3 | 13/19, 5.2 | 7/11, 2.1 |
| Official months × four-quarter ratio | 17/27, 7.3 | 6/8, 1.9 | 23/35, 6.1 | 14/19, 5.0 | 8/11, 1.8 |
| Blend: official months + PortWatch (Sabine port) for later days | 17/21, 5.0 | 6/8, 1.9 | 23/29, 4.1 | 11/13, 2.1 | 9/11, 1.9 |
| Blend with both ports (as first designed) | 14/21, 6.1 | 5/8, 2.4 | 19/29, 5.1 | 10/13, 2.1 | 8/11, 2.1 |
| PortWatch alone (Sabine port) | 14/22, 9.4 | 1/8, 13.0 | 15/30, 10.4 | 6/14, 9.0 | 4/11, 10.0 |
| Official growth on last year's figure | 17/27, 15.1 | 5/8, 2.8 | 22/35, 12.3 | 12/19, 7.7 | 8/11, 2.9 |
| Latest three public months × last ratio | 20/27, 7.3 | 5/8, 3.3 | 25/35, 6.4 | 14/19, 5.7 | 7/11, 3.1 |
| Ridge on the forecasts | 8/9, 2.3 | 5/8, 2.5 | 13/17, 2.4 | | 8/11, 2.2 |
| Ridge without the free data | 4/15, 11.8 | 4/8, 5.2 | 8/23, 9.5 | | 4/11, 6.2 |
| Simple: same growth as last quarter | 29.4 | 4.9 | 23.8 | 17.5 | 4.2 |
| Simple: same as a year ago | 30.6 | 8.9 | 25.7 | 23.3 | 7.2 |

- **Solo carries it.** On the holdout it also beat "same growth as last quarter" (6 of 8, 2.3 v 4.9) and "same as a year ago" (6 of 8, 2.3 v 8.9).
- **The four-quarter ratio** added a little (1.9 v 2.3 on the holdout), not the 5% on both views needed to be named.
- **The PortWatch blend is the most interesting addition, and unproven.** It fills the missing last month with Sabine Pass tanker calls. It fixed the two maintenance quarters solo got wrong (Q2 2023: actual −4.8, solo +7.2, blend −1.7; Q2 2025: actual −0.5, solo +5.8, blend +0.3) and won all 8 no-new-unit quarters. It was not named for volume, so it does not count. Re-score after four quarters.
- **PortWatch alone fails** (1 of 8 on the holdout): the new Corpus Christi trains add cargoes the Sabine count cannot see.
- **Ridge added nothing** over solo (2.5 v 2.3). Without the free data it is no better than the simple forecast, so the edge is the data's.
- **By era, solo:** 2018-19, 6/8; 2020-23, 9/16 (7.6 v 12.5); no new unit, 5/8 (3.6 v 12.9, but 2.4 for "same as a year ago").

## Lead and timeline (solo, holdout)

| Days before release | Official months public | Miss v simple |
|---|---|---|
| 60 | 0 | no forecast (the blend, on PortWatch alone: 8.6 v 5.7, worse) |
| 30 | 1.1 | 3.1 v 5.7 (5/8) |
| 14 | 1.25 | 3.2 |
| 3 | 1.9 | 2.2 |

**Lead by script:** a usable forecast 30 days before the release; the final one when the second month is posted, a median 10 days before (1 to 28). **By hand: the same.** Until 2023 the lead was 18 days with one month.

## Venture Global

The DOE list also carries Venture Global's two terminals by name (Calcasieu Pass from March 2022, Plaquemines from December 2024), with the same 52-day lag, so its cargo count is known with two months public before a release 41 days after quarter end. Nothing needs collecting first: the same script would give its test today. The limit is the company's side, about eight reported quarters. Do not use PortWatch for it without a per-port check.

## Limits, deviations and next steps

- **Publication dates are partly assumed** (see Stage 0); only 12 quarters fall under today's lag. Q4 2025 had all three months public one day before the release, which depends on that date. Release dates are SEC filing dates.
- PortWatch values are today's revised ones, not as first published.
- Deviations: three simple forecasts instead of two; a seventh formula (latest three public months) from the protocol; the PortWatch forecasters were rebuilt on the Sabine Pass port after the first check and before the holdout; tested quarters start in 2018 because 2017 growth is a start-up from nothing; the final script was run three times with identical forecasts (once to add a table comparing the named forecaster with each simple forecast, once to regenerate files). Quartr was not needed: every reported figure parsed from SEC filings.
- Next: save each DOE file with the day it appears (four rows added to `studies/collector_list.csv`); re-score solo and the blend after four quarters; run Venture Global.

Scripts: `get_data.py`, `build.py`, `make_scope.py`, `analyse.py` (`--no-holdout` hides the holdout), `checks.py`, `append_collector.py`. Outputs: `reported.csv`, `monthly.csv`, `features.csv`, `deep_summary.csv`, `sees_company.csv`, `timing.csv`, `timeline.csv`, `scope_changes.csv`, `verdicts.csv`, `forecasts_*.csv`, `doe_publication_dates.csv`, `doe_pdf_dates.csv`, `analyse_output*.txt`. Sources outside the source list: US Department of Energy (energy.gov), EIA, SEC EDGAR.

## Independent review, 22 November 2026

Three reviewers were asked to break this result. All three ended at **build with caution** and found no use of future data. What they added:

- **The gain is in quarters when capacity was changing.** Seven of the last eight quarters fall within a year of a new production unit at Corpus Christi, where the simple forecasts are weak by construction. In the eight quarters with no new unit, the forecast won 4 and "same as a year ago" was closer (2.4 against 3.6 points).
- **A simple forecast that knows the start-up dates was never scored by the test.** A reviewer built one (last year's volume plus a fixed amount for each new unit) and the edge over it was much smaller. Start-up dates are public, so the proven gain over what anyone knows is small.
- **Against a capacity-aware benchmark the miss is about 6.3 against 8.4 points,** not 6.3 against 10.8, and one quarter (Q4 2020) carries much of the difference.
- **Publication dates of the government file before April 2021 and for parts of 2023 to 2026 are assumed by rule;** archive checks could not confirm them.
- The 70% win bar fails on both views (63% and 68%), so caution is the ceiling.
