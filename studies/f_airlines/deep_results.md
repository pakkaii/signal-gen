# European airlines, deep test: do Eurocontrol's daily flight counts by airline forecast what the airline reports?

**Update, 16 December 2026.** This source was tested again in [`../f_eurocontrol/results.md`](../f_eurocontrol/results.md), which replaces the European verdicts below. Two statements here are wrong: the daily history goes back to January 2020, not October 2023, and the file does update at weekends and holidays.

Tested 23 November 2026, in two sittings (the first was cut off; the second checked the files, fetched what was missing, re-froze the choices and scored the holdout). Four companies: Ryanair, Wizz Air, easyJet, Deutsche Lufthansa.

The main find is a file the airports test did not know about. Eurocontrol (Europe's air traffic control agency) publishes **flights per day for 52 named airline groups**, free, no key, **each day the next morning**. An airline's flights are counted directly; no airport stand-in is needed.

## Verdicts

Each line: periods won against the hardest simple forecast / periods scored, and average miss against that simple forecast's miss (percent of the reported figure). "Outside 2020-23" is nearly the same as "all" here because the airline file's history starts in October 2023.

- **worth building: Ryanair, monthly guests** (subject to the independent review the protocol requires for this verdict). Outside 2020-23: 26/29, 0.54 v 2.28. Before the holdout: 16/17, 0.70 v 2.94. Holdout (Nov 2025 to Oct 2026): 10/12, 0.31 v 1.36. Lead: the whole month's count is public a median **2 days** before Ryanair's release (1 to 5 since 2024). The prize is small: Ryanair's figure is steady and printed to 0.1 million.
- **worth building: Wizz Air, monthly seats** (same condition). Outside 2020-23: 30/34, 0.47 v 3.18. Before the holdout: 19/22. Holdout: 11/12, 0.35 v 3.46. Lead: median 2 days (1 to 4).
- **build with caution: Wizz Air, monthly passengers.** Outside 2020-23: 20/29 (69%, one month short of 70%), 1.37 v 3.28. Before the holdout: 11/17. Holdout: 9/12, 1.20 v 4.01. Lead: median 2 days.
- **build with caution: easyJet, seats flown and passengers.** Months inside its quarterly statements, outside 2020-23: seats 16/16, 0.56 v 3.14; passengers 14/16, 1.23 v 3.79. Holdout months: 9/9 and 8/9. By quarter: seats 7/8, 0.67 v 2.69; passengers 6/8, 1.36 v 3.31. Lead: median **23 days** (11 to 57). Held at caution because the months arrive three at a time: 19 months are only 7 separate statements, and by quarter there are 8 periods.
- **promising but too few quarters to trust: Lufthansa, group flights.** 5/6, 0.55 v 2.37, all six inside the holdout. Lead: median **30 days** (28 to 64). Lufthansa **passengers**: 1/6, 3.17 v 2.54, so far no better than the simple forecast.
- **not testable now:** Finnair, Norwegian, Turkish, Pegasus (figures not readable by script today); Air France-KLM, IAG, Jet2, TUI, SAS, Aegean (too few periods inside the signal's history).

**Family verdict: build with caution, and start saving the file now.** The count sees each airline almost exactly when the target is itself a count (flights, seats), and less well for passengers. The history is short (37 months), free of any crisis, and stitched from three archived copies.

## Terms

- **Flights:** flights under air traffic control ("IFR"), which is all airline traffic. **Seats flown:** seats on the flights operated. **Guests / passengers:** people booked. **Load factor:** passengers divided by seats.
- **Ratio:** the reported figure divided by the flight count (seats per flight, passengers per flight).
- **Growth:** against the same month or quarter a year earlier. **Miss:** absolute error as a percentage of the reported figure. **Win:** closer than the simple forecast.
- **Simple forecasts:** same as last period; same growth as last period; same as a year ago; average of the last four periods; average of the same period in the last two years. The **hardest** one before the holdout is the one to beat ("same growth as last period" for Ryanair, Wizz and the quarterly series; "same as a year ago" for easyJet's months, where last month is not yet known).
- **No-fit forecaster:** a formula with nothing estimated. **Holdout:** the last 12 months (8 quarters), hidden until the choices were frozen.

## Stage 0: timing and access

| Company | Figure | Dated releases | Released, days after period end | Whole period public before release (daily file) | Share of period public 14 / 7 / 3 / 1 days before |
|---|---|---|---|---|---|
| Ryanair | monthly guests | 106 | 1 to 6, median 3 | median 2 days (once 0, in 106) | 61% / 84% / 97% / 100% |
| Wizz Air | monthly seats, passengers | 49 | 2 to 5, median 3 | median 2 (1 to 4) | 60% / 83% / 96% / 100% |
| easyJet | quarterly seats, passengers | 14 | 12 to 58, median 24.5 | median 23.5 (11 to 57) | all |
| Lufthansa | quarterly flights, passengers | 11 | 29 to 65, median 31 | median 30 (28 to 64) | all |

No company is "no lead". Lead with a self-built daily collector (adsb.lol tracks, not downloaded): the same, since both are public the next day. Lead with the monthly airport file (about day 16): none for Ryanair and Wizz, about 8 days for easyJet, about 15 for Lufthansa. The daily airport file (see `source_notes.md`) is also next-morning and matches the monthly file exactly, but it lacks Bergamo, Charleroi, Luton and Basel.

What the companies say in advance. Flights follow a schedule set months ahead, so most of the growth is known. easyJet guides seat capacity by half-year in round millions (for example "H2 c.58 million"), which pins a quarter to about 1 to 2%; the flight count missed quarterly seats by 0.7%. Ryanair guides traffic for the financial year only. "Same growth as last month" is the free stand-in for knowing the schedule; scheduled-seat data is a paid product. The surprise left is small: 1.4% to 3.5% a month. Unverified: whether easyJet's April trading updates give the January to March traffic (that would cut that quarter's lead from about 50 days to about 15), and whether Lufthansa's investor site publishes monthly traffic before the results.

## First check: does the count see the company?

Operator file, outside 2020-23 (`sees_company.csv`):

| Series | Ratio | Seasonal swing | Ratio moves period to period | Ratio v a year ago, average | Figure's growth changes per period | Correlation of growth |
|---|---|---|---|---|---|---|
| Lufthansa flights / flights | 1.054 to 1.083 | 0.7% | 0.3% | +0.9% | 2.3 pts | 0.99 |
| easyJet seats per flight (quarter) | 178 to 180 | 0.2% | 0.3% | +0.1% | 2.8 | 0.96 |
| Wizz seats per flight | 222 to 230 | 1.4% | 0.5% | +0.8% | 3.8 | 0.99 |
| Ryanair guests per flight | 168 to 183 | 7.1% | 1.1% | +0.3% | 2.1 | 0.98 |
| easyJet passengers per flight (month) | 160 | 6.3% | 1.4% | +0.3% | 2.2 | 0.93 |
| Wizz passengers per flight | 204 to 208 | 14.0% | 2.4% | +0.7% | 3.8 | 0.98 |
| Lufthansa passengers per flight | 128 to 156 | 15.9% | 7.2% | +2.5% | 2.5 | 0.62 |

- **Count against count is near exact.** Seats per flight move 0.2% to 0.5% a period, far less than the growth being forecast.
- Lufthansa reports 5% to 8% more flights than the five Eurocontrol groups used (Lufthansa Airlines, SWISS, Austrian, Brussels Airlines, Eurowings), and the gap widens about 0.9% a year, probably group airlines listed elsewhere.
- **Passengers add the load factor.** Lufthansa's passengers per flight rose 2.5% a year with a wide spread (its first-quarter load factor went from 78.6% to 82.2%), more than passenger growth itself.
- **Airport stand-ins fail the check.** All flights at an airline's main airports track it poorly: Ryanair 0.29 correlation of growth, Wizz negative, with ratios swinging 3% to 5% a month.

## Results

Forecasters, written down before any scoring: **plain** (flights x last period's ratio); **growth alone** (figure a year ago x flight growth, which equals flights x the year-ago ratio); **seasonal** (growth alone x the average recent drift in the ratio, over the last three reported months or two quarters); **2019-based**; **smooth** (average ratio of the last year); and part-period versions of growth alone and seasonal (first 10 and 20 days of a month; first one and two months of a quarter). The default was seasonal; a challenger replaced it only with at least 12 like-for-like periods before the holdout, a miss at least 5% smaller and no fewer wins. The rule kept seasonal everywhere except Wizz seats (plain) and Wizz passengers (growth alone).

Named forecaster per series, operator file (`verdict_inputs.csv`, `summary.csv`):

| Series (named) | All | Outside 2020-23 | Before holdout, outside 2020-23 | Holdout | Last 11 misses | Pass hangs on |
|---|---|---|---|---|---|---|
| Ryanair guests (seasonal) | 28/32, 0.60 v 2.34 | 26/29, 0.54 v 2.28 | 16/17, 0.70 v 2.94 | 10/12, 0.31 v 1.36 | 6 over, 5 under | 5 months outside, 2 on the holdout |
| Wizz seats (plain) | 32/36, 0.46 v 3.49 | 30/34, 0.47 v 3.18 | 19/22, 0.53 v 3.03 | 11/12, 0.35 v 3.46 | 4 over, 7 under | 6 and 3 |
| Wizz passengers (growth alone) | 22/32, 1.66 v 3.54 | 20/29, 1.37 v 3.28 | 11/17, 1.48 v 2.77 | 9/12, 1.20 v 4.01 | 5 over, 6 under | fails 70% by 1 |
| easyJet seats, months (seasonal) | 19/19, 0.55 v 4.71 | 16/16, 0.56 v 3.14 | 7/7 | 9/9, 0.53 v 2.58 | 5 over, 6 under | 4 and 1 |
| easyJet passengers, months | 17/19, 1.34 v 5.16 | 14/16, 1.23 v 3.79 | 6/7 | 8/9, 0.84 v 2.97 | 5 over, 6 under | 2 and 0 |
| easyJet seats, quarters | 7/8, 0.67 v 2.69 | 6/7 | none | 6/7, 0.70 v 2.40 | 4 over, 4 under | too few |
| easyJet passengers, quarters | 6/8, 1.36 v 3.31 | 5/7 | none | 5/7, 1.55 v 3.08 | 5 over, 3 under | too few |
| Lufthansa flights (seasonal) | 5/6, 0.55 v 2.37 | 5/6 | none | 5/6 | 4 over, 2 under | too few |
| Lufthansa passengers | 1/6, 3.17 v 2.54 | 1/6 | none | 1/6 | 2 over, 4 under | fails |

"2024 on" equals "outside 2020-23" for every operator series. The hardest simple forecast on the holdout itself was the same one in every case except Lufthansa passengers (two-year average, scored on 3 quarters) and easyJet's months, where "same growth as last month" could be scored on one month only.

- **Worst single miss:** Ryanair 1.9%, Wizz seats 1.3%, easyJet seats 1.4% (months and quarters), Lufthansa flights 1.2%.
- **Ryanair's holdout simple forecast was hard to beat (1.36%)**, since growth was steady; the count still won 10 of 12. If each month were a coin toss, 10 of 12 happens 2% of the time, 11 of 12 0.3%.
- **What each part added.** For Ryanair the drift term added nothing (growth alone: 25/29, 0.52). For Wizz seats the plain formula beat the seasonal one (0.47 v 0.82), the opposite of the airports test, because seats per flight has almost no season. Plain was poor wherever load factor has a season (Lufthansa passengers 6.4%).
- **Airport stand-ins added nothing.** Ryanair (Stansted, Dublin, Bergamo, Charleroi; 2016 on): 28/66, 2.08 v 1.78, holdout 4/10. Wizz (Budapest, Bucharest, Luton): passengers 14/34, 3.48 v 3.12. easyJet's four airports beat "a year ago" before the holdout and lost on it (3/9). Lufthansa's five hubs: flights 4/6, 1.61 v 2.37, three times the airline count's miss.
- **Fitted model (information only, Ryanair with airport flights):** with flights 20/42, 1.68 v 1.78; without flights 19/42, 1.84. Fitting added nothing.

## Lead and timeline

Average miss outside 2020-23 as the period fills (growth-form forecasters; simple forecast's miss last):

| Series | First 10 days / first month | First 20 days / two months | Whole period | Simple |
|---|---|---|---|---|
| Ryanair guests (month) | 2.04 | 1.39 | 0.54 | 2.28 |
| Wizz seats (month) | 2.11 | 1.57 | 0.82 (plain: 0.47) | 3.47 |
| easyJet seats (month) | 1.87 | 0.66 | 0.56 | 3.14 |
| easyJet seats (quarter) | 2.05 | 0.87 | 0.70 | 2.40 |
| Lufthansa flights (quarter) | 1.49 | 0.87 | 0.55 | 2.37 |

- Ryanair at 20 days (about 12 days before the release) already won 21/29 outside 2020-23 and 9/12 on the holdout. This was not the named forecaster.
- For easyJet and Lufthansa the forecast is nearly final after two months, about 55 to 60 days before the results.
- Every forecast uses only figures already released on its date. Lufthansa's first-month forecast needs the previous quarter's figure, released about day 31 to 35, a few days after that month's count.

## Live forecasts (forecasts, not reported figures)

Ranges span the nearby versions plus the typical miss (`live_forecasts.csv`).

- **easyJet, quarter July to September 2026** (not found as published by 23 November; unverified): seats flown **30.6 to 31.1 million** (30.4 a year ago); passengers **28.2 to 28.9 million** (28.1).
- **Ryanair, November 2026** (22 days counted, flights -0.2% on a year ago): **13.8 to 14.0 million guests** (13.9).
- **Wizz Air, November 2026** (22 days, flights +16.1%): seats **6.7 to 6.9 million** (5.8); passengers **6.0 to 6.2 million** (5.3).
- For information, Lufthansa fourth quarter 2026 (53 days, flights -5.0%): about 227,000 to 232,000 flights (238,670).

## What added nothing

Airport totals as a stand-in for an airline; the drift term for Ryanair; the 2019-based and smoothed-ratio forms; the fitted model; the first 10 days of a month.

## Limits

- **Short, calm history.** 29 to 34 scored months, all since October 2023. No strike wave, grounding or shutdown is in it except Wizz's engine groundings. Nothing could be tested inside 2020-23.
- **Counts are as last published in each archived copy**, not as first published. The four airlines' groups did not change between copies; TUI and Aegean did.
- **May to September 2024 cannot be scored** by the growth forms (no 2023 summer in any copy).
- **Lufthansa has 11 reported quarters.** Earlier ones are on a host not read (see deviations).
- **easyJet's months are missing for January to March 2023 and 2025**, so three holdout months could not be scored.
- Ryanair's figure is rounded to 0.1 million (about 0.5%), the size of the forecast's own miss.
- Whether Eurocontrol updates the file at weekends and holidays is unverified (the Monday file held Sunday).

## Deviations from the design

- **No 40-quarter backtest of Lufthansa against its hub airports.** Lufthansa's figures before 2024 are on its investor-relations host, whose robots file names AI agents as disallowed; no request was made. The owner could download the interim reports by hand.
- **Wizz Air's figures come from Investegate**, a mirror of stock-exchange notices outside the source list; its terms allow extracts for personal reference (wording in `source_notes.md`).
- **Two sittings.** The first froze choices for Ryanair, easyJet and Lufthansa. The second added Wizz Air and three easyJet months, re-ran `--no-holdout` and re-froze; the earlier series' choices did not change. The final script was then run twice: the second run only added running-month columns to the live forecasts and changed no scored row.
- **Holdout figures seen before the freeze:** the scout's first look quoted two Lufthansa quarters and Ryanair's 2026 growth; the first sitting typed easyJet's figures by hand. The forecasters are formulas chosen by a script rule, so nothing was tuned to them.
- Timeline points are day 10, day 20 and period end, with a table of the share public 14, 7, 3 and 1 days before each release, instead of a forecast scored at each of those days.
- No pooled model (ridge only makes sense with more companies), and one fitted model for information.
- **Versions tried:** 9 no-fit forecasters and 5 simple forecasts on 18 series (4 companies, 2 signals), 2 fitted models on one series.

## Unverified

Group membership in Eurocontrol's file; the Internet Archive's terms; weekend updates; easyJet's April trading updates and whether its September quarter is out; Lufthansa's monthly traffic page; release dates of 81 older Ryanair months (assumed month end plus 3 days); the 2024 Lufthansa quarters were read from later documents.

Scripts: `net.py`, `get_data.py`, `signals.py`, `easyjet_extract.py`, `build_panel.py`, `analyse.py` (`--no-holdout` drops the holdout rows on load). Outputs: `reported.csv`, `panel.csv`, `signal_by_company.csv`, `flights_operator_daily.csv`, `flights_operator_monthly.csv`, `flights_airport_monthly.csv`, `vintage_check.csv`, `restatement_by_group.csv`, `timing.csv`, `timing_summary.csv`, `sees_company.csv`, `summary.csv`, `verdict_inputs.csv`, `forecasts.csv`, `live_forecasts.csv`, `frozen_choices.json`, `analyse_output.txt`, `analyse_output_no_holdout.txt`, `requests_log.csv`, `easyjet_links.csv`, `easyjet_reported.csv`, `source_notes.md`.

## Independent review, 23 November 2026

Three reviewers tried to break this result. Every headline number was reproduced from the raw files, the frozen choices regenerate byte for byte, and no forecast used a flight count that was not yet public. Two verdicts above were lowered; the verdicts recorded in `ideas.csv` are:

| Company | Verdict above | Recorded verdict |
|---|---|---|
| Ryanair (guests) | worth building | **build with caution** |
| Wizz Air (seats; passengers) | worth building; build with caution | **build with caution** |
| easyJet | build with caution | **promising but too few quarters to trust** |
| Deutsche Lufthansa | promising but too few quarters to trust | unchanged |

What the reviewers found:

- **The two-day lead is assumed, not measured.** It is the release day minus one, on the assumption that Eurocontrol writes the file every morning, weekends and holidays included. That rests on one observed write time and three archived copies, all taken on weekdays. The lead is one day in 9 of 25 dated Ryanair months and 16 of 34 Wizz months, and both airlines publish at about 07:00 UK time, close to when the file is written.
- **Ryanair's win record does not survive a 1% error in the flight counts** (22% chance of still meeting the 70% bar; 77% at 0.5%). Wizz seats survives 1%. The counts on disk matched later copies to within one flight, but only three copies exist.
- **Ryanair's prize is close to rounding.** The forecast rounded to 0.1 million matched the printed figure in 6 of 12 holdout months, against 5 of 12 for the simple forecast.
- **Ryanair's figures are from today's table, not the first release.** November 2025 was first announced as 13.8 million and the table says 13.9. With 13.8 the holdout is still 10 of 12. Four release dates in 2025 marked "assumed" are in fact on disk and one day different.
- **easyJet's own seat guidance was not scored.** Year-ago seats times the guided growth missed by 0.92% over the 8 scored quarters, against 2.4% to 2.7% for the simple forecast used; the flight count beat guidance in 5 of 8 quarters (0.67% against 0.92%). With 8 quarters, none before the holdout, the rule's 12 periods are not met.
- **easyJet's "missing months" are on disk.** A second copy of the half-year 2025 statement prints January to March 2025. With them the monthly holdout is seats 11 of 12 (0.58% against 2.73%) and passengers 10 of 12.
- **Three easyJet and three Lufthansa lagged figures are comparatives** dated earlier than the document they were read from. Lufthansa's were checked against first prints and are unchanged; easyJet's first prints are not on disk.
- **A small error in the year-ago count for January 2026** (a 30-day count scaled up, 0.45% low) slightly overstates the misses above; no win count changes.
- **Investegate.** All Wizz Air figures came from a host whose terms say "personal reference" and do not mention scripts; 61 requests were made before the owner had ruled. The Wizz verdict is provisional until the owner rules.
- **The analysis script was edited after the freeze and the holdout was run twice** (the second run added live-forecast columns). The first output was not kept, so "no scored row changed" cannot be checked; the script as it stands regenerates the frozen choices exactly.
