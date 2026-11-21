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

## What counts as an edge

A signal or model has an edge only if all of these hold:

1. It beats the harder simple forecast in at least 70% of at least 12 periods, with a smaller average miss, with and without 2020 to 2023.
2. It also beats the company's own guidance or interim update, where one exists.
3. It still wins on the eight-period holdout (at least 5 of 8, with a smaller average miss).
4. It is available before the company reports, by a measured number of days.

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
