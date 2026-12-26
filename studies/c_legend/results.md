# Legend Holdings: half-year group revenue from Lenovo's earlier reports (25 December 2026)

**Verdict: build with caution** (changed 26 December 2026). By [the owner's decision](../recheck_passes/RULES.md), a verdict judges the early data, not our exact formula: against the best forecast made without Lenovo's newest report, ours missed by 1.57% against 3.97% and was closer in 9 of 13 half-years; a pass needs 10. Use the plainer sum described below. See the [audit](../recheck_passes/findings/older_tests.md).

**Question.** Legend Holdings (3396 Hong Kong) consolidates Lenovo, which made up 89% to 95% of its revenue in the counted halves. Lenovo reports first, in US dollars. Does Lenovo's revenue, turned into yuan, plus the rest of the group, give Legend's revenue before Legend reports?

**Verdict on our exact formula: skip.** Lenovo's report does pin Legend's revenue to within about 1.6%. But our formula is no better than the plainest sum anyone can do with that report. Outside 2020 to 2023 it won **5 of 13** half-years against the hardest simple forecast, and its average miss was **1.57%** against **1.50%**. It did better in the last 8 halves (5 of 8, 1.17% against 2.14%), but the bar needs both.

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Outside 2020 to 2023** | **1.57%** | **1.50%** | **5 of 13** |
| 2015 to 2019 | 2.02% | 1.53% | 2 of 8 |
| 2024 on | 0.86% | 1.46% | 3 of 5 |
| **Last 8** (July 2022 to June 2026) | **1.17%** | **2.14%** | **5 of 8** |
| 2020 to 2023 (not counted) | 0.98% | 1.90% | 7 of 8 |
| Without January to June 2026, seen beforehand | 1.53% | 1.51% | 5 of 12 |

The rival is the one that is hardest on the counted halves. In the last 8 halves Lenovo's growth in yuan was harder (1.80%, we won 5 of 8), and in 2020 to 2023 too (1.37%, 4 of 8).

Forecasts of a reported figure, not investment advice. Independently reviewed: see `review.md`.

## The method

Fixed in `frozen_choices.json` and committed before any of Legend's results papers was downloaded. Nothing is fitted. The first score is in `out_first.txt`, unchanged.

**Forecast = Lenovo's two quarters in dollars x each quarter's average yuan rate x the newest ratio + the rest of the group in the same half a year ago**

- **Ratio:** Lenovo's line in Legend's newest paper divided by Lenovo's dollars turned into yuan. It is close to 1 (0.985 in early 2015, 1.007 in 2026).
- **July to December** = Legend's full year less the six months printed in August.

| Simple forecast (counted halves) | Miss | We won |
|---|---|---|
| **Lenovo in yuan x the group-to-Lenovo ratio of Legend's newest paper** | **1.50%** | **5 of 13** |
| A year ago x Lenovo's growth in yuan | 1.81% | 7 of 13 |
| A year ago x Lenovo's growth in dollars, no currency | 3.49% | 10 of 13 |
| A year ago x growth of the Lenovo quarter reported three months earlier | 3.97% | 9 of 13 |
| A year ago x latest growth | 6.84% | 13 of 13 |
| A year ago x change in the dollar rate | 11.01% | 12 of 13 |
| A year ago | 11.18% | 13 of 13 |
| Last half | 13.59% | 13 of 13 |

The first three use the same Lenovo report on the same day as we do.

**Side versions** (cannot change the verdict): rest of the group at last half's level 1.29%, 8 of 13, but 1.84% in the last 8; ratio of a year ago 1.79%, 4 of 13; no ratio 1.65%, 4 of 13. The first would meet the numbers for caution, but the rules fixed beforehand bar side versions from the verdict. One main form and three side forms were tried.

## What the formula adds beyond arithmetic: almost nothing

- **Lenovo's part is bookkeeping.** On its own it is forecast to within 0.57%.
- **Currency matters.** Leaving it out doubles the miss (3.49%).
- **The rest of the group causes most of the miss:** about 1.5% of group revenue, against 0.5% from Lenovo's part. "The same as a year ago" misses the rest by 22% on average, and we tested no signal for it.
- **We were too low in 10 of 13 halves.** The rest kept growing, so last year's level lagged. Choosing a growing rule now would be hindsight.

| Rest of the group, RMB bn | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| January to June | 7.0 | 9.7 | 7.8 | 12.7 | 15.3 | 16.6 | 17.8 | 19.7 | 23.9 | 25.4 | 24.4 | 28.0 |
| July to December | 9.6 | 14.7 with property, 6.7 without | 9.1 | 15.5 | 16.7 | 16.0 | 16.8 | 19.6 | 19.6 | 18.6 | 21.1 | |

2015 and January to June 2016 include the property business sold in 2016. A Luxembourg bank joined in July 2018 and a salmon farmer in July 2019. We adjusted for neither.

## Restatements and unusual halves

- **Legend restated a year-ago total only once,** when it sold its property business to Sunac (announced 18 September 2016). The Lenovo line was never restated.
- **July to December 2016 is excluded,** by a rule fixed beforehand: the income statement in the yearly paper leaves property out and the August paper includes it. Subtracting them anyway gives 6 of 14. Page 2 of the yearly paper also prints revenue with property (RMB 306,953m). On that footing we missed by 2.7% and the rival by 1.2%, and the record is 5 of 14, 1.65% against 1.48%.
- **January to June 2017 was our worst counted half (3.2% too low).** Our own fixed rule for the property sale cut the base too far. It used property's 2015 share of the rest (62%); the August 2016 paper already showed 46%. With that figure the record is 5 of 13, 1.49% against 1.50%. Without that cut the record is 6 of 13 and 1.41%, still a skip.
- **Leaving out any single half** gives 4 or 5 wins of 12. No half decides the verdict.
- **January to June 2015 is not forecast:** its year-ago figure was not in print.

## Lead: middle 14 days, shortest 10, longest 55

- Counted from the day after Lenovo's report: 10 to 14 days for first halves, 34 to 55 for second halves.
- **Proof:** the dates and times of both companies' notices on HKEXnews, for all 22 halves, in `timing.csv`. Legend also posts its own notice of Lenovo's results the same day, 1 to 34 minutes later.
- **Does Legend say it earlier?** Its 11 profit alerts since 2020 give profit, not revenue. One nine-month statement (18 November 2015) gave revenue; doubling its third quarter would have missed by 5.8%.

## Next result

**July to December 2026.** Lenovo is expected on 11 February 2027 (Quartr's calendar), Legend in late March 2027 (its usual time, no date seen). The forecast then is:

- July to September, already known: about RMB 205.2bn;
- plus RMB 6.7bn for each US$1bn of October-to-December revenue (rate to 22 December);
- plus RMB 21.1bn for the rest of the group. That part is more likely too low than too high.

## Main doubt

The gap between us and the rival is small (0.07 points). A forecast 1% higher would have scored 7 of 13 and 1.26%, enough for caution. The skip means "no gain over the plain sum", not "Lenovo's report is useless". Against the best simple forecast that does **not** use Lenovo's report of the half, we won 9 of 13 (1.57% against 3.97%).

## Sources and terms

- **Legend:** [HKEXnews](https://www.hkexnews.hk/), 23 results papers, the prospectus, 11 profit alerts and 7 deal notices by script. Its terms forbid scripts without permission. This rests on an owner-reported permission of 21 December 2026, which we have not seen. One link and page per value in `revenue.csv`.
- **Lenovo:** quarterly revenue from Quartr's figures table (owner's standing permission), one link per value in `lenovo.csv`. The quarters add up to the printed years within US$1m. Most January-to-March values appear to be the year less nine months, so this proves little for them. Only one paper was opened to check.
- **European Central Bank** daily rates (file saved 23 December 2026).
- **Levima and Joyvio** were left out. HKEXnews lists notices of their quarterly reports; we did not open them.

**Seen before the rules were fixed:** group and Lenovo revenue for January to June 2026, from the idea's entry (both confirmed in the paper), and all Lenovo figures. The tester is a language model and may remember some of Legend's older yearly totals; none was used.
