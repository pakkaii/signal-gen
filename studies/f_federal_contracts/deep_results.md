# Federal contractors, pooled deep test: do dollars committed by the government forecast reported revenue?

Seven US-listed companies that live on federal contracts, 2016 to 2026. The signal is **obligations** from USAspending: the dollars an agency legally commits to a contract on a given day (a commitment to pay, made before the work is billed; not a payment).

## Verdicts

**Family verdict: skip.** Obligations do not forecast revenue growth. Used directly they are five times worse than assuming "same growth as last quarter". Inside a fitted model they add nothing measurable: the model with obligations and the same model without them miss by the same 3.79 points, and neither beats the simple forecast (3.71).

One forecaster was named before the holdout (the last eight calendar quarters, hidden until one final run): a **pooled ridge model** (one straight-line model fitted across companies, with weak inputs shrunk towards zero) on obligations growth at three lags plus last quarter's change in revenue growth. Each line shows quarters won / tested, average miss against the simple forecast's (points of growth), then the holdout.

- skip: **Maximus** (U.S. Federal Services segment). Fails the first check: obligations growth moves opposite to segment growth (correlation -0.14). No-fit forecast: 6/26, miss 22.4 v 5.9; holdout 2/8, 34.8 v 3.8.
- skip: **GEO Group**. Fails the first check (correlation -0.03); only 38% of revenue is visible. No-fit forecast: 3/38, miss 21.0 v 3.0; holdout 2/8, 9.4 v 2.8.
- skip: **CoreCivic**. 14/35, 3.59 v 2.97; holdout 4/8, 4.54 v 4.39. Only 14% of revenue is visible.
- skip: **Leidos**. Fails the first check narrowly (0.28 against a bar of 0.30). No-fit forecast: 6/21, 6.29 v 2.37; holdout 3/8.
- build with caution: **Booz Allen Hamilton**. 18/35, 3.49 v 3.73; outside 2020-23 10/19, 3.51 v 3.94; holdout 3/8, 4.27 v 4.31. A 6% smaller miss and a coin-toss win rate.
- build with caution: **CACI**. 9/18, 3.28 v 3.42; outside 2020-23 3/7. No holdout quarters could be scored (acquisitions in late 2024).
- build with caution: **V2X**. 10/17, 5.33 v 5.51; holdout 5/8, 5.12 v 5.37. Right side of the simple forecast 76% of the time.

The three "build with caution" lines meet the wording of the rule (a smaller average miss with and without 2020-23) by 3% to 6% of the miss. None wins 70% of quarters and none is evidence of an edge; with seven companies, 0.2 would be expected to win 70% by chance, and none did.

## Stage 0: what the source gives

- **Scriptable, no key.** `api.usaspending.gov` answers plain scripts. Search goes back to 1 October 2007. A transaction download (up to 500,000 rows a request) returns every contract action with its date, dollars, agency and the date it was **first reported**.
- **Publication lag, measured on 22 November 2026.**
  - *Civilian agencies:* the median action is filed the day it happens; 93% to 99.5% of dollars are filed within seven days, and the site showed filings up to three days old. A civilian month is complete about 10 days after it ends.
  - *Defense:* the newest actions visible were dated about 28 July 2026, 117 days back, whatever their filing date. July 2026 showed 80% of July 2025's dollars and August 3%. The rule used here is action date plus 120 days.
- **Data as it stood at the time:** only partly recoverable. The first-report date (kept since October 2015) shows *which* actions were public on a date, and the test uses it. Amounts are today's: a correction overwrites the original.
- **Outlays** (money actually paid): the fields exist but came back empty for contract searches. Not usable.
- **Recipient names are messy.** The text search matches any substring of a name, a parent name or an ID code ("CACI" catches "Acacia Center for Justice", $923m). Names are today's (old Corrections Corporation of America rows appear as CoreCivic). The parent link is patchy: only $1.9bn of Veterans Evaluation Services' $8.3bn carries Maximus as parent. `recipients.csv` lists every name downloaded, kept or dropped, with the reason.
- **Reported history:** revenue from SEC XBRL (structured filing data); Maximus's segment revenue is not in it and was read from the segment table of each 10-Q and 10-K (41 quarters of growth from December 2015).

## Does the signal see the company?

Using today's obligations and quarters before the holdout only. "Share visible" is four quarters of obligations to the company divided by four quarters of the figure.

| Company | Share visible (range) | Defense share | Four-quarter ratio moves per quarter | Revenue growth changes per quarter | Best correlation with revenue growth (lag) |
|---|---|---|---|---|---|
| Maximus (segment) | 85% (74-94%) | 1% | 2.2% | 6.1 pts | -0.14 |
| GEO Group | 38% (19-52%) | 0% | 8.3% | 2.7 pts | -0.03 |
| CoreCivic | 14% (8-23%) | 0% | 17.0% | 2.3 pts | 0.33 (4 quarters) |
| Booz Allen | 73% (66-79%) | 40% | 2.0% | 3.4 pts | 0.47 (2) |
| Leidos | 62% (59-65%) | 43% | 3.7% | 0.8 pts | 0.28 (0) |
| CACI | 58% (52-64%) | 56% | 3.6% | 1.8 pts | 0.35 (4) |
| V2X | 101% (70-127%) | 97% | 8.1% | 3.1 pts | 0.49 (2) |

Three things stand out.

1. **Single quarters are useless.** The ratio of one quarter's obligations to that quarter's revenue moves 38% to 70% from one quarter to the next: agencies commit a year's money in one action, often in September.
2. **Even a full year of obligations is too jumpy.** The four-quarter ratio moves 2% to 17% a quarter. Revenue growth itself changes by only 1 to 6 points a quarter, so the noise is as large as the thing being forecast or larger. Maximus's trailing-year obligations doubled in September 2020 (a $886m quarter) while segment growth was slowing.
3. **Changes do not line up.** Quarter-to-quarter changes in obligations growth against changes in revenue growth give correlations scattered around zero with mixed signs at every lag. The level correlations of 0.3 to 0.5 for the Defense-heavy firms reflect a shared multi-year trend, not timing.

For GEO and CoreCivic the idea's own pitfall is confirmed: most centres are contracted through local governments or states, and CoreCivic's federal obligations are a seventh of revenue.

## The booking problem and the lag

Obligations summed over a trailing year were tested at lags of 0 to 4 quarters. No steady lead appeared. The lag with the smallest miss before the holdout was 0 for Maximus and Booz Allen, 1 for CoreCivic, Leidos and V2X, 2 for CACI and 3 for GEO, and choosing it improved the miss by under 10%. The pooled model put its weight on the newest year (38%) and the year four quarters back (42%), which is what a trend looks like, not a booking lead.

## Forecasters and results

Simple forecasts: "same growth as last quarter" was harder than "same as a year ago" for all seven companies (pooled miss 3.71 against 7.07) and still was on the holdout (4.0 against 9.2).

Pooled results. The no-fit rows cover all seven companies; the ridge rows cover the four that passed the first check.

| Forecaster | All tested | Outside 2020-23 | Holdout |
|---|---|---|---|
| A. No-fit: growth of trailing-year obligations applied to last year's revenue | 52/222, 17.2 v 3.7 | 37/138, 19.1 v 4.1 | 18/51, 13.7 v 4.2 |
| B. The same at each company's best lag | 59/222, 15.8 | 41/138, 16.6 | 17/51, 13.5 |
| C. Trailing-year obligations x four-quarter average ratio | 47/187, 13.1 | 30/117, 15.3 | 19/48, 9.9 |
| D. Main customer agencies only (Maximus, GEO, CoreCivic) | 15/107, 24.4 | 10/69, 24.9 | 5/24, 22.0 |
| **E. Pooled ridge with obligations (named)** | **51/105, 3.79 v 3.71** | **30/58, 4.08 v 4.23** | **12/24, 4.64 v 4.69** |
| E0. The same ridge without obligations | 54/105, 3.79 | 31/58, 4.34 | 13/24, 4.86 |

- **By era (E):** 2016-19 10/24, 3.70 v 3.76; 2020-23 21/47, 3.42 v 3.07; 2024 before the holdout 8/10; holdout 12/24.
- **Direction:** E called the right side of the simple forecast 62% of the time (E0: 55%).
- **Big moves** (the third of quarters where growth moved most): E won 25 of 35, miss 6.57 v 7.37; E0 won 17 of 35. This is the one place obligations show something, and it is too small to trade on: 4 of 8 on the holdout.
- **Split by agency (D)** made things worse: immigration enforcement and Marshals money for the prison companies, and health, veterans and education money for Maximus, is lumpier than the total.
- **Fitted on every company, including those that failed the first check (information only):** 3.66 with obligations, 3.64 without.

Why the named forecaster is the ridge: it beat the no-fit forecaster by far more than the 5% margin set beforehand (3.53 v 16.87 before the holdout), simply because it leans on last quarter's growth and gives obligations little weight.

**Forecaster 6 (a second kind of company-level data) was not run.** Three candidates were checked:

- Immigration detention headcounts by facility: `ice.gov` refused a plain script (HTTP 403).
- Defense daily contract announcements: `defense.gov` refused a plain script (HTTP 403).
- SAM.gov award notices: public and keyless, but about 1 GB per fiscal year (about 12 GB for the test window), beyond this test's budget.

All three are in `studies/collector_list.csv`.

## Timing

Everything used was public three days before each release. Companies report 27 to 39 days after the quarter ends.

- **Civilian dollars** for the quarter are complete about 10 days after it ends: a lead of roughly 17 to 29 days (by script; there is no faster source by hand).
- **Defense dollars** for the quarter appear about three months after the company has reported. For Booz Allen, Leidos, CACI and V2X the forecast therefore runs on Defense data one to two quarters old.
- **Timeline (E, all tested):** miss 3.75 at 60 days before release, 3.76 at 30, 3.80 at 14, 3.79 at 3. The forecast is as good 60 days out as at the end, because the newest obligations add nothing.

## Method notes

- **Panel:** Maximus (segment), GEO Group, CoreCivic, Booz Allen, Leidos (from 2020, after the Lockheed services merger settled), CACI (from 2017), V2X (from 2018). 222 tested company-quarters; holdout December 2024 to September 2026.
- **SAIC was dropped:** its terms match 2.1 million contract actions, four times the download limit, and three scope changes left about 18 usable quarters.
- **Acquisitions** (`scope_changes.csv`, fixed before modelling): 44 distorted company-quarters since 2016 are excluded, and the quarter after each window is not tested because its "last quarter" is distorted. Bought businesses that can be named (VES, Dynetics, LGS, Vertex and others) are counted for all years so a purchase does not look like growth. Two cannot be separated: Maximus's 2018 purchase of General Dynamics' call centres (eight quarters excluded) and the business Lockheed merged into Leidos.
- **Fiscal quarters** are matched by date (Maximus's year ends in September, Booz Allen's in March, CACI's in June).
- **First check bar,** set before any forecast: best correlation of four-quarter obligations growth with revenue growth, lags 0 to 4, of at least 0.30. Maximus, GEO and Leidos failed and are left out of the fitted model.
- **Versions tried:** 14 (two simple forecasts, A, B at five lags, C, D, E, E0 and two information-only fits).

## Limits

- Amounts are today's, not as first published; the Defense delay is measured on one day only.
- Prime contracts only: work done as a subcontractor, and state or local contracts, are invisible.
- Company guidance was not collected. Most of these companies guide annual revenue, which would be the forecast to beat.
- Maximus has only 26 tested quarters after two large acquisitions, and its segment was 37% of company revenue in the typical tested quarter (57% now).

## What this implies for Huntington Ingalls (not tested)

Its idea forecasts new contract awards from Defense announcements, with USAspending as a check. Three findings carry over. First, USAspending shows Defense actions about 117 days late, and the company reports 29 days after quarter end, so the database cannot lead: it is a check three months after the fact. Second, the announcements page refused a script, so the idea's main source needs hand collection or the SAM.gov award files. Third, obligations are yearly funding slices while "awards" are whole contract values including options, so the two will not reconcile quarter by quarter; this test found obligations too lumpy to track even revenue. Expect "not scriptable" or "no lead" unless the SAM.gov files work.

## Files

`get_data.py`, `build_panel.py`, `features.py`, `analyse.py` (`--no-holdout`), `companies.py`; `panel.csv`, `features.csv`, `monthly_obligations.csv`, `recipients.csv`, `lags.csv`, `scope_changes.csv`, `sees_company.csv`, `summary.csv`, `forecasts.csv`, `timeline.csv`, `verdicts.csv`.
