# Deep-test protocol

Every idea in `ideas.csv` goes through the same five stages, in rank order, two ideas per batch. The purpose is to find out whether a free signal, alone or combined with others, has a real edge on the figure the company reports. The plan row for each idea is in `deep_test_plan.csv`.

This protocol builds on `COMPANY_TEST_BRIEF.md` (the solo test and its lessons). Read that first.

## The five stages

### Stage 0: Screen (before any work)

- Can each source be read by a script within its terms? If not, can the owner download it by hand?
- Does the company's reported figure have at least 12 periods of history?
- What does the company itself disclose early (guidance, interim updates, filings between results)?
- Outcome: go, go with manual downloads, or stop ("not scriptable" or "not testable").

### Stage 1: Solo test

The idea's own signal against the simple forecasts, as in `COMPANY_TEST_BRIEF.md`. Already done for the ideas marked as tested; reuse those results and data.

### Stage 2: Combination tests (at least three)

Each adds related signals to the solo signal. Choose them before looking at results, and write down why each should help. Pick at least three from these families:

1. **Split or re-weight the main signal** the way the company's business is split (by region, product, or home and export).
2. **Add a cost or price driver** on the other side of the figure (for a margin: the input cost; for sales: the price).
3. **Add a volume or activity driver** (inventories, utilisation, traffic, orders).
4. **Add the company's own earlier disclosure** (guidance midpoint, interim update, last period's surprise). This shows whether the free data adds anything on top of what the company already said.
5. **Add a peer's earlier report** (a rival that reports sooner).
6. **Add a timing variant** (a lag, or only the months public before the release).

Each combination is a simple linear model on at most three or four inputs, fitted on earlier periods only.

### Stage 3: Machine-learning stage

All candidate signals together, with these models, each fitted walk-forward (trained only on periods before the one being forecast):

- **Ridge and lasso regression** (linear models that shrink weak inputs towards zero; lasso also drops inputs).
- **A shallow decision tree** (depth 2 or 3) and a **random forest** (many small trees averaged).
- **Gradient boosting** (trees added one at a time, each correcting the last), with few, shallow trees.
- **A simple average of the best linear model and the best tree model.**

Rules that keep this honest with so few data points (most ideas have 30 to 50 quarters):

- At most about one input per eight training periods.
- Settings (such as the shrinkage strength) are chosen inside each training window only, never on the periods being forecast.
- The last eight periods are a **holdout**: every choice of signals, models and settings is frozen using earlier periods, and the holdout is scored once at the end.
- Report which inputs the models actually used (their importance), in plain words.

### Stage 4: Verdict and write-up

Compare, on the same periods: the simple forecasts, the company's guidance (if any), the solo signal, each combination, and each model. Report for each:

- periods won against the harder simple forecast, and the average miss;
- the same without 2020 to 2023, and by era;
- the holdout result;
- the lead in days.

Then one verdict, using the same words as the brief (worth building, build with caution, skip, no lead, not testable, promising but too few quarters to trust), plus:

- **the best forecaster found** and how much it improves on the solo signal;
- **a multiple-testing warning:** the total number of versions tried. A model that wins only narrowly out of dozens tried is treated as luck. The holdout result decides.

### Rules added after the pilot (PBF Energy)

- **Name the forecaster before the holdout, one per lead length.** A model that uses a rival's earlier report has a much shorter lead than one that does not. Before scoring the holdout, name one chosen forecaster with the full lead and, separately, one that may use peer or company disclosures. Only these count for the verdict; any other model that happens to pass is treated as luck.
- **Build with a `--no-holdout` switch,** and print a "frozen choices" block (target, inputs, model, settings) before the single run that scores the holdout.
- **Fix the tree settings** instead of searching them: decision tree depth 2; random forest of 200 trees, depth 3; gradient boosting of 50 trees, depth 2, learning rate 0.05. Search only the shrinkage strength of ridge and lasso.
- **Training length:** at least 12 periods for combinations of up to four inputs, and at least 16 for the machine-learning models.
- **"Without 2020 to 2023"** is judged over all tested periods outside those years, refitted without them; say how many there are.
- **Reuse the shared helper** `studies/deep_helpers.py` for the walk-forward loop, scoring and summary tables once it exists (the first batch creates it from the pilot's code).

### Rules added after batch 1 (Airbus, CEZ)

- **Always include a no-fit forecaster** in Stage 2 where one exists (for example the market figure times the company's last-period share, or last year's margin times signal-implied revenue). It uses no training periods and beat the fitted models twice.
- **With fewer than 12 tested periods before the holdout, the solo signal is the named full-lead forecaster by default,** and the machine-learning stage is reported for information only.
- **If refitting without 2020 to 2023 leaves fewer than 12 tested periods,** score the periods after 2023 with models fitted on everything earlier, and say so.
- **Company guidance inside a model:** when most of a model's weight is the company's own outlook, the deciding comparison is the refitted outlook alone against the outlook plus free data. If free data adds nothing, the free-signal verdict is skip or no lead, whatever the model scores.
- **The harder simple forecast is fixed at Stage 1** and used throughout.
- **Hand-collected inputs** (figures typed from PDFs or releases) go in named CSV files with a source per row, and are committed so the analysis can be rerun.

## What counts as an edge (revised 21 Nov 2026)

The question is whether the forecast is close to what the company actually reports, before it reports. Beating the company's own guidance is **not** required: companies miss their guidance, and how far results land from guidance is itself what moves the share price.

A signal or model has an edge if all of these hold:

1. It beats the harder simple forecast in at least 70% of at least 12 periods, with a smaller average miss, with and without 2020 to 2023.
2. It still wins on the eight-period holdout (at least 5 of 8, with a smaller average miss).
3. It is available before the company reports, by a measured number of days.

"No lead" now applies only when the company publishes the **actual figure** (or enough to work it out exactly) before the signal is complete. Guidance does not count as giving the figure away.

Where the company guides, report two extra things, for information:

- **Guidance surprise:** did the forecast call the right side of the guidance midpoint (actual above or below it), and how often? This is the most useful output for a guided company.
- **Guidance as an input:** guidance may be used as one input to a model. Say how much of the model's weight it carries, and report the free signals' result on their own as well.

## Version 2 changes (after a review of the first three deep tests)

The first three deep tests (PBF Energy, Airbus, CEZ) used only well-known public data: commodity prices, official statistics, exchange rates, a rival's results. None used the alternative sources in `open-signal-sources.csv` (satellite, ship tracking, flight tracking, emissions, web and app data, job postings, store scrapers). Extra inputs of the same conventional kind added nothing. Version 2 changes what goes in and how the models get enough data to learn from.

### 1. Alternative data is required in Stage 2

- At Stage 0, scan `open-signal-sources.csv` for every source that could physically observe the company's activity (its plants, ships, aircraft, stores, websites, apps, hiring), not only sources in the idea's own category.
- Stage 2 must include **at least two inputs from alternative-data categories, from two different categories,** on top of any conventional inputs. Examples:
  - a refinery: tanker calls at its docks (IMF PortWatch, ship tracking), heat and flaring seen from satellites (NASA FIRMS), air pollution over the site (Sentinel-5P), official emissions filings;
  - an aircraft maker: test and delivery flights from its factories (OpenSky, ADS-B Exchange);
  - a retailer or restaurant chain: store-finder counts (All The Places), app-store rank, web traffic rank (Tranco), job postings (Indeed Hiring Lab), review counts;
  - a utility: plant-level output, cooling-water river levels, emissions.
- For each alternative input, record: the physical link to the figure, how much history exists, when each reading became public, and its terms of use.
- If a promising alternative source has no history (app ranks, web ranks, store finders before 2021), say so and add it to the collector list (see 4).

### 2. Pool similar companies so the models have enough data

One company gives 30 to 50 quarters, too few for tree models or for more than a handful of inputs. Where several listed companies report the same kind of figure and the same signals exist for each, fit **one model across all of them** (a panel), with the company as an input:

- refiners (PBF, Valero, Marathon Petroleum, Phillips 66, HF Sinclair, Delek, CVR): margin per barrel;
- Macau operators (Sands China, Galaxy, Melco, Wynn Macau, MGM China, SJM): revenue;
- store and restaurant chains: net openings, and then sales;
- homebuilders, airlines, staffing firms, utilities, and so on.

A panel of 7 companies and 40 quarters gives about 280 observations instead of 40. The walk-forward and holdout rules stay the same, applied by date, so no company's future leaks into another's past. Each idea's verdict is still read off for its own company.

### 3. Prefer monthly figures where the company reports them

83 ideas involve companies that publish something monthly (traffic, sales, deliveries, orders). A monthly target gives three times the data and a faster check. Use it when it exists, and forecast the quarter from the monthly model.

### 4. Start collecting signals that have no history

Several of the most direct alternative signals cannot be backtested because nobody kept the history: app-store ranks, website ranks, job-posting counts by company, store-finder snapshots, prices on company websites. A small scheduled collector that saves these weekly builds a history that cannot be downloaded anywhere. Every deep test adds its no-history sources to `studies/collector_list.csv`.

### 5. Work by signal family, not strictly by rank

Ideas that share data are tested together (the three Macau operators, the refiners, the Comex Stat exporters, the store-count chains). This is what makes pooling possible and avoids downloading and parsing the same sources repeatedly. Within the plan, the next family is the one containing the highest-ranked untested idea.

### 6. Cheaper, simpler machinery

- A shared helper, `studies/deep_helpers.py`, holds the walk-forward loop, scoring, holdout switch and summary tables. Built once, with the next test.
- With fewer than about 60 observations (no panel), run only ridge, lasso and the no-fit forecaster; tree models were the worst in all three tests. Run trees, forests and boosting only on panels.
- One figure per idea unless a second (such as profit) is clearly what investors watch; second figures roughly tripled the cost in batch 1.

### 7. Score what matters for a trade

Besides the average miss, report for every forecaster:

- **direction:** how often it called the right side of the simple forecast and, where there is guidance, of the guidance midpoint;
- **big moves:** its record in the quarters where the figure moved most (the top third by size of change), since that is where a forecast pays;
- **timeline:** the forecast as it stood at 30, 14 and 3 days before the release, where inputs arrive in stages.

### Rules added after the refiners test (first under version 2)

- **Match the alternative data to the kind of figure.** Ship calls, satellite heat, flights, store counts and footfall measure **activity**, so test them against volume figures (throughput, units, deliveries, visits, openings). For price or margin figures, look for alternative **price** data (posted prices, scraped prices, credit costs, regional discounts).
- **"Does it see the company" check first.** Before any forecasting, test each alternative input against the company's reported volume. If it does not track volume, drop it.
- **In a panel, "one input per eight training periods" counts rows** across companies.
- **Add a 60-day point to the forecast timeline,** and report the earliest point at which the forecast is as good as the final one.
- **A named forecaster judged on several companies:** when it clears every bar for only a few of them, say how many would be expected by chance, and give the family verdict as well as each company's.
- **Budget a shared release parser per family;** reading each company's releases is the largest cost.

### Rules added after the store-chains test (second under version 2)

- **Use the nearest volume figure, not total revenue.** For footfall, web and store signals, the target is comparable sales, transactions or visits where the company reports them. Total revenue growth mixes new stores, prices and acquisitions.
- **Sector-level alternative data does not count as "seeing the company".** Only company-level inputs count towards the two required alternative categories; sector series (such as job postings for all of retail) are treated as conventional.
- **Rank forecasters before the holdout on both views:** all quarters, and outside 2020 to 2023, averaged. The 2020 to 2023 misses are several times larger and otherwise decide the choice alone.
- **Keep a scope-changes file,** fixed before modelling, listing quarters distorted by acquisitions, disposals or accounting changes; exclude them.
- **For US companies, take figures from SEC XBRL company facts** (with the year-ago figure from the same filing) and release dates from the 8-K filing date. No release parsing is needed.
- **The per-company verdict list is outside the write-up's word limit.**

### Rules added after the Macau test (third under version 2)

- **When a solo signal already passes, it is the forecast to beat.** Report every addition against it, and give a "verdict against solo" as well as the verdict against the simple forecast.
- **For share-type figures, model the share movement,** not the growth rate, which can reach thousands of percent after a shutdown.
- **Name a fitted challenger over the no-fit forecaster only if it wins on both views by a margin set beforehand** (at least 5% of the miss). Otherwise the no-fit forecaster is the named one.
- **Re-check the harder simple forecast on the recent quarters.** It is fixed at Stage 1, but report the other one on the holdout too; the harder one can change once an unusual period ends.
- **A forecaster whose record flips at the holdout** (worst before, best on it) is not counted, and is listed for re-scoring after four more periods.
- **Save the publication dates of official tables** when they are not recorded by the source.

### Rules added after the Korean exporters test (fourth under version 2)

- **Check at Stage 0 that the reported history can be read by a script,** not only the signal. If filings need a registered key, list the key and stop before collecting signals.
- **Where a key-free series mirrors a keyed one,** validate it on the overlap and use it; say so.
- **State the lead twice:** with data a script can get, and with data the owner could download by hand.
- **For ratio signals, report how the ratio drifts** over the whole period, and test one drift-adjusted version of the solo signal.
- **An input that fails the "sees the company" check is dropped from every model,** including the pooled ones.

### Rules added after the Brazilian exporters test (fifth under version 2)

- **Judge ratio steadiness against the size of the growth being forecast.** A ratio that is right on average can still swing 11% a quarter (Klabin).
- **When the ratio moves more than about 5% a quarter, name a smoothed ratio** (the four-quarter average) as the no-fit forecaster in advance.
- **Customs counts departure; companies book delivery.** Before retesting an export-count idea for a quarterly figure, look for in-transit or arrival data, or test the half-year or yearly figure.
- **Check "sees the company" correlations for a term shared by both sides,** which makes them look better than they are.

### Rules added after the European exporters test (sixth under version 2)

- **Query one recent month of the customs line first** to see whether the country marks it confidential.
- **A company counts as testable only after its reported history parses for at least 12 recent quarters.** Cap the parsing effort per company; past the cap, record "not testable by script" and list what the owner would need to collect by hand.
- **When fewer than two of the quarter's three months are public at release,** name "growth of the latest three public months" as the no-fit forecaster in advance.
- **Where revenue is booked on customer acceptance or delivery, not shipment,** test the half-year or yearly figure as well.
- **Where a trading update gives the figure early, collect its dates first;** they set the lead.

### Owner's rules, 16 December 2026

- **Missing the last days of a period does not discount a source.** If the signal covers most of a month or quarter but its last one to three days are not public before the release, test the forecast on the days that are. A short or uncertain gap at the end is not by itself a reason for "no lead", "caution" or "skip".
- **How to apply it:** make the forecast from the days public at fixed points before the release (for example with the last 1, 3, 5 and 10 days of the period left out), comparing the same days a year earlier, and report the record at each point. A result that holds with the last three or more days left out has a real lead even if the file is sometimes a few days late.
- **Investegate bans scripts and building datasets without its operator's permission** (new terms, seen 26 December 2026). The owner reports that permission for Jet2's and Wizz Air's old notices only (26 December 2026). Keep pages local; use figures and dates only.

### Rules added after the Eurocontrol re-test (16 December 2026)

- **Before writing that a source's history is lost, look for the publisher's yearly files.** Follow the links on its own pages for past years and try the same file name under each year. The same goes for sibling files: the daily airport file sat next to the daily airline file.
- **Use the first-announced figure, and check it against the headline of the day.** A company's table of past figures is revised; Ryanair's differed from its own first announcements in five months.
- **Derive missing quarters from year totals** before calling a history too short.
- **Read file labels as text.** A year used as a label was read as a number and silently dropped a year of data. Count the rows behind every comparison period.
- **If a rule is added after the first run, report every result with and without it.**

### Owner's rules, 22 November 2026

- **Part of the period is enough.** A signal does not need the whole quarter before the company reports. If the first one or two months (or the first weeks) are public before the release, forecast the full figure from them. Late arrival of the last month is not a reason to fail or drop an idea; only "the company publishes the actual figure before any useful part of the signal exists" is.
- **A segment of 15% of revenue or more is enough.** A signal may cover only one segment, product or region of the company. If that segment is at least 15% of revenue, the idea is fine; the figure forecast is the segment's own reported figure. Below 15%, drop it unless the segment drives the company's profit swings.
- **Screen before deep-testing.** Every untested idea goes through the cheap screen in `studies/SCREEN.md` first; deep tests are run only on ideas that pass, in the order the screen gives.

### Rules added after the car registrations test

- **Check the company's pattern inside the period.** A part-period count is a fair sample only if the company sells evenly through the period. Where most deliveries land in the last month (Tesla), part-period data fails; say so at Stage 0.
- **Choose the harder simple forecast per company** in a family whose companies differ.
- **Take a source's publication date from inside the file,** not from the web post that links to it.
- **Budget wall-clock time separately for sources with a crawl delay.**
- **One downloader at a time for a source with a crawl delay.** Start the download once, and confirm from the process list that no earlier copy is still running before starting another; a stop command or a timeout does not prove it ended. In the car registrations test several copies ran at once and the German statistics site received about twice the request rate its robots file asks for, for about 40 minutes.

### Rules added after the federal contracts and airports tests

- **Orders, commitments and awards are not sales.** Treat them as a multi-year trend unless the one-year ratio to revenue moves less than the growth being forecast. In the screen they fail the booking check.
- **For any fitted named forecaster, always score the same model without the free data.** The difference is what the data adds.
- **Measure a source's publication lag and cadence on the day of the test,** from its newest visible record, before designing around it. A file of daily values may still be published monthly.
- **For a seasonal ratio, the no-fit default is the ratio from the same period a year earlier** (with its recent year-on-year trend), not last period's ratio.
- **For figures hit by a shutdown, rank forecasters on "outside 2020 to 2023" and "2024 on",** not on all periods.
- **Check row counts before designing around a download,** and build simple forecasts from undistorted periods only.
- **Check a statistics office's newest months against the company's own releases** before using it for reported history; they can run low until revised.

### Rules added after the Boeing, Rio Tinto and Cheniere tests and their independent review

- **Compare forecasters on the same periods.** A version that can be scored on more periods is not better for that reason; report every comparison like for like.
- **Where growth comes from known capacity changes** (new plants, new units, acquisitions), add a simple forecast that knows them: last year's figure plus the known addition. The free data has to beat that, not only "same as last year".
- **Check the sign of recent misses.** If the last several misses are all on one side, say so: it points to a drifting ratio or an undercount in recent data, and the average miss understates the live risk.
- **Check for company pre-announcements of the figure** (filings between the signal's date and the results), especially in disrupted periods; they set the true minimum lead.
- **Read counts from the earliest document that gave them,** or spot-check that the later document did not restate them.
- **State the fair holdout result against the harder simple forecast on the holdout itself,** and give a range for the expected miss from nearby versions, not the single best figure.
- **A no-fit challenger replaces the no-fit default only with at least 12 scored periods on both views.**
- **A result recorded as "worth building" gets an independent review** before it is recorded: one reviewer for use of future data, one for source figures, one for the verdict against these rules.
- **Look for a regulator's list of the thing itself** (cargoes, deliveries, registrations) before turning to tracking data.

### Rules added after the independent review of all passes (22 November 2026)

See `REVIEW_OF_PASSES.md`: 11 of 17 passes were downgraded.

- **The simple forecasts always include "same as last period" (the level)** as well as "same growth as last period" and "same as a year ago", and for counts of openings "the average of the last four periods". The harder one on the scored periods decides.
- **A filter that decides which periods are tested may use only what was known before that period's figure was reported.** Dropping a period because the signal turned out to disagree with the reported figure is hindsight. Report results on all periods as well.
- **Look for the company's own earlier disclosure in every channel:** press releases for openings, monthly sales or traffic notices, plant bulletins, trade newspapers. If the company gives the figure, or most of it, before the signal is complete, say so; it sets the lead or removes it.
- **Check a scraped source for breaks at its latest date** before recording a result, and say in the result if it is broken now.
- **Count 12 periods outside 2020 to 2023 strictly.** Eleven is "too few".
- **A holdout scored a second time after data was added is not a holdout.** Say so and wait for new periods.

### Rules added after the Steam player counts test and its review

- **For a seasonal figure, the simple forecasts also include the average of the same period in the last two years.** It beat the named forecaster for two companies where "same quarter a year ago" did not.
- **A figure used as last period's input must have been public on the forecast date.** Comparatives first printed in a later report do not count, and a forecast that needs last quarter's figure has its lead measured from the later of the signal date and that figure's release.
- **Report the record before the holdout and outside 2020 to 2023 on its own.** If the forecaster lost there and won on the holdout, the "outside 2020 to 2023" result is the holdout counted twice: record caution and re-score after four more periods. Treat one giant launch quarter like a crisis year.
- **When there are too few periods to choose a no-fit form, default by the kind of business, not to "last period's ratio",** and record "too few quarters", not "skip", if other forms are ahead.
- **Peak counts jump on giveaways and free upgrades.** Give any live forecast as a range across the nearby versions (peak and average), and check the newest months for one-month spikes.
- **Never print or open rows from the holdout before the choices are frozen.** Build checks must mask them.
- **A scout may not make requests to a host whose terms are in question.** It reads the terms and robots file only, and the owner rules before any data request.

### Rules added after the Steam review counts test

- **A holdout already scored for one signal of a family cannot confirm another signal of the same family.** A result that meets the bars on it is held at caution until four fresh periods are scored.
- **Say how many periods the pass hangs on.** If one flipped period fails a bar, or the wins include launch periods the forecast itself missed by half, say so and hold at caution.
- **Read every field of a downloaded file before designing around it.** Steam's review file marks periods of off-topic reviews; the test missed that field and its own spike rule missed a sevenfold rise in negative reviews.
- **A count read today is not the count visible then.** Where a source can change old values (deleted reviews, changed votes), start saving snapshots, and test how much noise the result survives.
- **After an interrupted download, check coverage against the list of items before any analysis.**

### Rules added after the airlines test

- **Measure the lead; do not compute it.** A lead needs the observed time the signal file was written against the time of the company's release, on weekdays, weekends and holidays. Where it rests on an assumption (for example "the file is updated every morning"), call the lead assumed, and then either show that the result still holds with the last days left out (see the owner's rules of 16 December 2026) or save the file daily for two months to measure it.
- **Score the company's own guidance or published schedule as one of the simple forecasts** wherever it gives a number for the figure. An airline's seats mostly follow a plan it has already announced.
- **A verdict judges the early data, not our exact formula** (the owner's decision, 26 December 2026). It compares the fixed main formula with the hardest forecast that does not use the signal. Give those forecasts every free step first: published prices and rates, working days, the usual season, and the company's own guidance. If a review finds one that was left out and it changes the grade, the verdict changes, and the write-up says it was found after the scores.
- **Print a second grade: does our formula beat its own shorter forms?** Before the rules are frozen, write out the formula with each step taken out, one at a time. Losing to one of these does not lower the verdict, but the write-up says so near the top, and the live forecast uses the simplest version that works. Better still, start from the plainest use of the signal and add a step only if it earns its place.
- **The holdout headline is against the simple forecast fixed before the holdout,** for each company on its own. Wins against a different simple forecast, or against one chosen for a whole pool, are reported as extra.
- **No agent, tester included, makes data requests to a host whose terms are in question before the owner has ruled.** Stop, record the wording, and mark the company "not testable until ruled".
- **Use the company's figure as first released,** not today's table, and date a comparative to the document it was read from.
- **Before recording that data is missing, search every file on disk.** A second copy of a statement held the months the test called missing.
- **Keep the first holdout output and do not edit the analysis script after freezing.** If a re-run is needed, save both outputs so a reviewer can compare them.
- **At stage 0, list every file the publisher offers, not only the one named in the source list.** Eurocontrol's daily files were missed by the airports test.
- **Test how much noise in the signal the result survives** for any result that meets the bars.

## Outputs per idea

In `studies/c_<company>/`:

- `deep_results.md`: the write-up, in plain language, under about 1,200 words.
- `deep_analyse.py` (rerunnable) and `deep_summary.csv` (one row per forecaster and era).
- `features.csv`: every input by period, with the date each became public.

## Recording time and usage

For each idea, `DEEP_TEST_LOG.md` records the wall-clock time, the agent's token use, the number of versions tried, and what the test taught. This is how the cost of the full plan is estimated.

## Order and batches

- Ideas are taken in rank order from `deep_test_plan.csv`, two per batch.
- Ideas whose sources cannot be scripted are not skipped silently: their plan row says what the owner would need to download by hand.
- Ideas that already failed their solo test are still deep-tested, but after the untested, passed and caution ideas of the same rank band. A failed solo signal can still be useful inside a combination.

### Rules added after the checkpoint audit (18 December 2026)
Six independent auditors re-checked the tests of 17 and 18 December. They found no use of future data and no misread company figure that changed a result, but four rules were being applied by habit rather than written down:
- **Caution versus skip.** A form under the 70% bar is recorded as "build with caution" only if, outside 2020 to 2023, its average miss is at least 10% smaller than the hardest simple forecast's and it wins at least half the periods. Otherwise it is "skip". (This matches the earlier skips of Vale, D.R. Horton, Landstar and Norwegian.)
- **The newest published figure is always a simple forecast.** For a yearly figure, that includes the same year's first-half figure if it was published before the release; for any figure, the latest figure of any period length out before the release.
- **If the signal fixed in advance cannot be built cleanly, the verdict is "not testable",** even if a substitute signal chosen afterwards points one way. Report the substitute as a side check. Likewise, a company with no form fixed before scoring is "not testable" for that test.
- **"Outside 2020 to 2023" is cut by the calendar date of the period's end.** Fiscal-year labels must be translated first.
- For the record before the holdout, fix the hardest simple forecast on the periods before it, and report the hindsight pick beside it. Compare average misses on the periods where every compared forecast exists. (Rescoring every December study both ways changed no verdict.)
- Drop or scale up any period whose signal readings are under 75% complete.
