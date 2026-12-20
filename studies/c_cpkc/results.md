# Canadian Pacific Kansas City: do its own weekly ton-miles forecast quarterly revenue? (19 December 2026)

**Question.** CPKC is the railway formed in April 2023 when Canadian Pacific (CP) took over Kansas City Southern (KCS). It reports revenue about three to four weeks after each quarter. Every Monday its investor site posts the previous week's **revenue ton-miles (RTM)**: tons of freight carried for pay times the miles carried. Revenue should be roughly ton-miles times revenue per ton-mile. The idea scout added two adjustments:
- a **fuel term**, because railways pass diesel costs to customers through a fuel surcharge with a delay;
- an **exchange-rate term**, because about half of revenue is earned in US dollars but reported in Canadian dollars.

**The fixed method** (frozen before any new data was collected):
- forecast = this quarter's ton-miles × last quarter's revenue per ton-mile;
- × a fuel term: 1 + 0.10 × ((diesel now − 2.00) / (diesel last quarter − 2.00) − 1), using US diesel prices two months earlier;
- × an exchange-rate term: 1 + 0.5 × (change in the quarter's average Canadian dollars per US dollar).

**Short answer: build with caution.**
- The test that counts is the unseen one: CP alone, before the merger, 2016 to 2019.
- There the method beat the best simple forecast in **10 of 15 quarters (67%)**, just under the 70% bar.
- Its average miss was **17% smaller** (4.74% against 5.72%).
- After the merger it does very well (9 of 11, 1.53% against 4.57%), but the idea scout had already seen those quarters when choosing the method.

These are forecasts of a reported figure, not investment advice.

| Fixed method against 'same as last quarter' | Quarters won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| **Unseen: CP alone, 2016Q2 to 2019Q4** | **10 of 15** | **4.74%** | **5.72%** |
| Unseen: CP alone, 2020 to 2022 | 9 of 12 | 2.35% | 6.90% |
| Seen: CPKC 2024Q1 to 2026Q3 | 9 of 11 | 1.53% | 4.57% |
| Last 8 quarters (2024Q4 to 2026Q3, all seen) | 6 of 8 | 1.75% | 4.90% |

'Same as last quarter' was the hardest of five simple forecasts, fixed on the 15 pre-merger quarters (its miss 5.72%; the average of the last four quarters was close at 5.79%).

## Why only caution

- **One win short.** 70% of 15 quarters is 11 wins, and the method has 10.
  - In the third quarter of 2018 the method was closer than 'same as last quarter' (0.4% against 7.8%), but CP had announced "approximately $1.9 billion" of revenue at its investor day on 4 October 2018, before the quarter's last weekly figure was posted.
  - That figure missed by only 0.1%, so the quarter is a loss whichever way it is counted: the method had no lead, and the newest published figure beat it.
- **The fuel term broke once.** In the third quarter of 2016, diesel was just above the fixed $2.00 in the term ($2.08 the quarter before, $2.38 then).
  - The ratio (2.38 − 2.00) / (2.08 − 2.00) is almost 5, so the fuel term added 38%.
  - The forecast was 37% too high.
  - That one quarter lifts the method's average miss from about 2.4% to 4.7%.
  - The $2.00 was chosen by the scout on 2024 to 2026 prices of $3.50 to $5.20, where the problem cannot show.
- **The plain ratio did better on the unseen quarters, but cannot decide.** The side form without the fuel term won 10 of 15 (1.60%). Ton-miles × last quarter's revenue per ton-mile alone won 12 of 15 (1.91%). Side forms were not fixed as the method, and the rules say they cannot decide the verdict.
- **Fragile to noise.** With 2% random noise added to every weekly figure, the unseen wins fall to a median of 9 of 15. The miss stays at least 10% smaller in 96% of trials.
- **The post-merger record is all seen.** The scout chose the method after looking at 2024 to 2026, so it cannot confirm anything by itself.

## Lead

- The weekly figure is posted on the Monday after the week ends (Saturday).
  - CP's 2017 page said "every Monday by 2pm Eastern".
  - The newest file was measured: posted Monday 14 December 2026 at 14:37 UTC for the week ending 12 December.
  - Past posting times are not recorded, so the forecast date is set, as an assumption, at the Tuesday after the week that holds the quarter end.
- Results then come 7 to 28 days later: a median of 15 days before the merger, 22 days after.
- The one exception is the third quarter of 2018 (pre-announced; see above). No other quarter had an earlier results filing.

## Checks (checks_output.txt)

| Check | Unseen 2016-2019 | Last 8 |
|---|---|---|
| As fixed | 10 of 15, 4.74% | 6 of 8 |
| Quarter's last week left out (rest scaled up) | 9 of 15, 5.20% | 6 of 8 |
| Exchange-rate share 0.4 / 0.6 instead of 0.5 | 10 / 9 of 15 | 6 / 6 of 8 |
| Quarters with missing days scaled up | 10 of 15, 4.87% | 6 of 8 |
| Noise 2% / 5% / 10% on every weekly figure | median 9 / 9 / 8 of 15 | at least 5 in 100% / 90% / 64% |

- **Narrow on timing.** With the quarter's last week left out, the miss is only 9% smaller (5.20% against 5.72%), just under the 10% that caution needs. The reviewer found it holds with 3, 5 and 7 days left out (miss 14%, 12% and 10% smaller) and fails at 10 days. If the weekly file came a week later than assumed, the method wins 9 of 15, still caution.
- **Near-tie in the hardest simple forecast.** 'Same as last quarter' (5.72%) only just beat the average of the last four quarters (5.79%) on the 15 quarters. Against that average the method would win 11 of 15.
- **Sign of misses:** the last 8 misses lean low (5 of 8 under).
- **A note on checks_output.txt section 10.** It says 11 of 15 "if 2018Q3 is counted". That is wrong: CP's pre-announced figure beat the method that quarter, so 10 of 15 stands.
- **Merger handling:** the quarter after the merger (2023Q2) was part-consolidated and is not used. Post-merger scoring starts at 2023Q4, and simple forecasts after the merger use only post-merger figures.

## Data

- **Weekly ton-miles, CP alone 2017 to 2022:** the investor site's own feed (investor.cpkcr.com, 'Weekly Metrics - Miles') keeps every weekly value as posted.
  - It agrees with CP's own weekly file of March 2023 (a Wayback Machine copy) in every week but one, which differs by 3 million.
  - Early 2017 values also match those on the archived 2017 page.
  - The feed's 2023 values were later restated to the combined company, so they are not used for CP.
- **2016:** read from an archived copy of CP's key-metrics page (26 February 2017), whose chart held the 52 weekly 2016 values. It is the earliest copy found, captured after the 2016 results.
  - The weeks are dated 9 January to 31 December 2016. CP's own quarterly ton-mile totals in its results releases confirm the dating: the weekly sums are within 0.4% to 1.0% of them, and shifting by a week makes the fit worse.
  - One week was later revised (2,674 to 2,655, in the January 2018 copy), as was one 2017 week (2,629 to 2,651).
  - 2015 is not available, so scoring starts at 2016Q2.
- **After the merger:** CPKC's weekly volumes workbook (combined basis, saved 18 December 2026).
- **Revenue:** total revenues as first filed with the SEC (XBRL, CIK 16875); fourth quarters are the year less the first three quarters. Results release dates come from the 8-K filings.
- **Other inputs:** EIA monthly US diesel retail price; Federal Reserve H.10 daily Canadian dollars per US dollar.
- **Requests:** every request is in requests_log.csv. investor.cpkcr.com and the q4cdn file host got 10 seconds between requests. The owner allowed s21.q4cdn.com for CPKC's files on 19 December 2026.

**Review.** Not a pass, so no three-lens review. Two independent reviewers checked the work from the files on disk.
- *Source figures:* every revenue figure for 2015Q4 to 2026Q3 matches XBRL and five of the company's own releases.
- *Weekly figures:* the weekly ton-miles add up to within about 1% of the quarterly totals in the releases, before and after the merger (slightly above them, which the ratio cancels).
- *Q3 2018:* it is a loss either way (see above).

## Second form: additive fuel term (20 December 2026)

**Why.** The first form's fuel term divides by (last quarter's diesel − $2.00). When last quarter's diesel is close to $2, that number is tiny, so a small rise in diesel looks huge. In Q3 2016, diesel went from $2.08 to $2.38 and the term added 37.6% to revenue. The owner asked for a sturdier version. It is fixed in `frozen_choices_addendum.json`, committed (a22b72b, 16:02:01) before it was scored on any quarter. The file's own "written" field says 16:05; that is wrong by about three minutes, and the commit time is the true one.

**The second form (form_add).** Everything is the same as the first form except the fuel term:
- **fuel term = 1 + 0.05 × (diesel now − diesel last quarter)**, in US dollars per gallon.
- It moves revenue by a fixed 5% per dollar of diesel change, so it cannot blow up or flip sign.
- **Where 0.05 comes from:** the first form's own assumptions (a fuel surcharge of about 10% of revenue, above a $2.00 base), taken at $4.00 diesel: 0.10 / (4.00 − 2.00). It was not fitted; the seen quarters would have favoured 0.03 to 0.04. The $4.00 anchor is a new choice, not part of frozen_choices.json, and the 10% share is unverified.

**These past scores are hindsight.** The new term was designed after seeing the first form fail in 2016. So the scores below are a side form only. They cannot change the verdict, which stays **build with caution** on the first form. The second form's real test is the forward test.

| Against 'same as last quarter' | First form | Second form (additive) | No fuel term | Plain ton-mile ratio |
|---|---|---|---|---|
| Unseen: CP alone 2016Q2-2019Q4 | 10 of 15, 4.74% | **11 of 15, 1.60%** | 10 of 15, 1.60% | 12 of 15, 1.91% |
| Unseen: CP alone 2020-22 | 9 of 12, 2.35% | 10 of 12, 2.49% | 10 of 12, 3.25% | 9 of 12, 3.23% |
| Seen: CPKC 2024Q1-2026Q3 | 9 of 11, 1.53% | 8 of 11, 1.71% | 9 of 11, 1.99% | 9 of 11, 2.66% |
| Last 8 (all seen) | 6 of 8, 1.75% | 5 of 8, 1.95% | 6 of 8, 2.48% | 6 of 8, 3.22% |

'Same as last quarter' missed by 5.72%, 6.90%, 4.57% and 4.90% in these four rows. Against the near-tie, the average of the last four quarters, the second form wins 13 of 15 on the unseen quarters.

**What this shows.**
- **The blow-up was the main problem.** On 2016-2019 the second form misses 1.60% against the first form's 4.74%. Even without Q3 2016, the first form misses 2.40% against 1.62%: its fuel term is too steep whenever diesel is near $2.
- **On 2016-2019 the fuel term adds almost nothing.** The second form's miss equals the no-fuel form's (1.60% against 1.60%). Its one extra win over the no-fuel form is Q1 2017, won by only 0.29 points (1.83% against 2.12%).
- **It helps when diesel moves a lot.** In 2020-22 (the pandemic fall, then the 2022 jump), the fuel term cuts the miss from 3.25% to 2.49%. In Q2 2026, diesel rose by about $1.06 and the plain ratio missed by −6.7%; the second form missed by −1.4% and the first form by −0.3%.
- **Numerically, 11 of 15 (73%) on unseen quarters meets the 70% bar.** It does not count as a pass, for three reasons: the form was chosen in hindsight; the 11th win is one narrow quarter; and side forms cannot decide.
- **The constant is not critical.** Any c from 0.025 to 0.12 gives 11 of 15 on the unseen quarters; 0 to 0.02 gives 10 of 15 (`sweep_additive_output.txt`).

**Forward test.** `forecast_live.py` now writes both forms (columns `form` and `form_add`) for every new quarter, from Q4 2026. The first form stays the method of record. The second form needs its own forward record before it can earn a verdict.

**Review.** Two independent reviewers recomputed every number from `quarters.csv` with their own scripts and checked the file times against the commit. They found the freeze came before scoring, no use of future data, and the live script computing form_add exactly as frozen. Its 2026Q3 dry run gives 4285.1, the same as the scored value, and the first form is unchanged at 4258.7. Their points (the unsaved sweep, the 2017Q1 margin, the wrong "written" time, the $4.00 anchor) are in this section.

## Next step

- **Forward test.** The daily saver (studies/daily_sources, sources cpkc_miles and cpkc_volumes) now saves the weekly ton-miles feed and each new weekly workbook, so first prints are kept.
  - `forecast_live.py 2026Q4 --fetch` writes the October to December 2026 forecast once the week ending 2 January 2027 is posted (Monday 4 January).
  - CPKC reports in late January 2027.
- **Fuel term:** the owner chose to forward-test an additive fuel term beside the first form (see the section above).

**Files.**
- `frozen_choices.json`, `net.py`
- `revenue.py` → `revenue.csv`
- `score.py` → `weekly.csv`, `quarters.csv`, `scores.csv`, `score_first_run.txt` (the script stopped with an error after writing its outputs, while printing a last table; the table is in the checks)
- `checks.py` → `checks_output.txt`
- `forecast_live.py` (writes both forms)
- `frozen_choices_addendum.json`, `score_additive.py` → `quarters_additive.csv`, `scores_additive.csv`, `score_additive_output.txt`; `sweep_additive.py` → `sweep_additive_output.txt`
