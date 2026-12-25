# Weichai Power: forklift and warehouse revenue from KION's earlier report (25 December 2026)

**Question.** Weichai Power (2338 Hong Kong, 000338 Shenzhen) makes truck engines and trucks. It also controls KION Group of Frankfurt, a maker of forklifts and warehouse systems. KION reports in euros about four weeks earlier. Does that give Weichai's "intelligent logistics" revenue (36% to 50% of the group in the counted halves) before Weichai reports?

**Verdict: build with caution.** It meets every number of the bar, but with no win to spare. Outside 2020 to 2023 the forecast won **11 of 15** half-years (73%; 11 were needed) and **5 of the last 8** (5 were needed). Its average miss was **1.1%**, against **1.9%** for the hardest simple forecast. The scorer therefore prints "worth building". The project rule is to hold at caution when one half-year going the other way would fail the bar, and here it would. Independently reviewed: see `review.md`.

**This is largely bookkeeping.** The segment is KION's income statement turned into yuan. Taking KION's euros times the average rate, with no other step, misses by 1.0%. A pass mostly shows that the accounting holds. Anyone can do this sum, and analysts very likely do. We have no record of their forecasts.

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Outside 2020 to 2023** | **1.11%** | **1.87%** | **11 of 15** |
| 2015 to 2019 | 1.35% | 1.87% | 7 of 10 |
| 2024 on | 0.62% | 1.88% | 4 of 5 |
| **Last 8** (July 2022 to June 2026) | **0.58%** | **1.44%** | **5 of 8** |
| 2020 to 2023 (not counted) | 0.41% | 3.25% | 6 of 8 |
| Without the three halves around KION's Dematic purchase | 1.29% | 1.74% | 8 of 12 |
| Without the two halves partly seen beforehand | 1.19% | 1.67% | 9 of 13 |

The last two rows are 67% and 69%, just under the 70% bar. Without those halves the result would still be caution.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` and committed at 12:36 UTC, before Weichai's segment and group figures were read. Inputs were committed at 12:40 and the first score after that (`out_first.txt`, unchanged). Nothing is fitted.

**Forecast = KION's revenue in euros x average euro/yuan rate x the ratio in Weichai's last results**

- For July to December: the full year done this way, less the six months already printed.
- The ratio is Weichai's segment divided by KION's revenue in yuan. It is close to 1.
- Rates are the European Central Bank's, averaged over all days of the period.

**The simple forecasts** (counted halves):

| Simple forecast | Miss | We won |
|---|---|---|
| **A year ago x KION's growth in the quarter it reported three months earlier x change in the euro rate** | **1.87%** | **11 of 15** |
| Company guidance (KION's yearly range; Weichai's own budget for 2015) | 3.01% | 11 of 15 |
| A year ago x change in the euro rate | 4.68% | 13 of 15 |
| A year ago x KION's earlier growth, no currency | 5.22% | 13 of 15 |
| Last half-year | 5.53% | 13 of 15 |
| A year ago x latest growth | 6.54% | 14 of 15 |
| A year ago | 7.47% | 14 of 15 |

The hardest one is itself built on KION. KION's full figure therefore adds about 0.8 points to what its first or third quarter already told us. Since 2024 the closest rival is KION's guidance: 0.98% against our 0.62%, and we won 3 of 5.

**Side versions** (cannot change the verdict): half-year rate and half-year ratio 1.27%, 10 of 15; ratio of a year ago 1.68%, 11 of 15; no ratio at all 1.01%, 11 of 15. So one main form and three side forms were tried.

## Group revenue (for information): skip

KION's part plus the rest of the group, moved by its growth in the latest quarterly report: 5.4% miss, against 5.3% for "latest quarter x 2". Won 8 of 14, and 2 of the last 8. The Chinese engine and truck business decides the group figure, and KION says nothing about it. Only the segment is worth forecasting this way.

## One unusual half-year

**July to December 2018: we were 6.7% too high.** Weichai took on a new revenue rule in 2018, and its yearly results say this cut group revenue by RMB 1,935m, through "indirect lease contracts", construction contracts and similar items. The list also names transport services and payments to customers. The six-month figure was never restated, so the whole gap for the year (RMB 2,030m, 3.4%) landed in the second half. That is slightly more than the rule change took from the whole group. The ratio fell from 1.00 to 0.94, then returned to 0.98 to 0.99. That the rule change explains the whole gap is our reading, not Weichai's statement.

- Without that half: 0.71% against 1.84%, 11 of 14.
- Leaving out any single half keeps our miss at 39% to 68% of the rival's. Leaving out one of our wins gives 10 of 14 (71%).

## Main doubts

- **Small errors decide it.** With 0.5% of random error added to our forecast, it still passes in 61% of tries; with 1%, in 16%. A forecast 0.5% too low, or 1% too high, wins 10 of 15 and falls back to caution on the numbers alone.
- **Three of the 11 wins** were by less than 1.1 points (July to December 2025 by 0.2).
- **The next accounting change** would hit the same way, and we would see it only afterwards.
- **A second table in the same papers** shows about RMB 516m less for the first halves of 2016 and 2017. We used the segment table, as fixed beforehand. With the other figures: 1.87% against 1.94%, 9 of 15, which would be a skip. The segment table is the right one: Weichai's text in both papers gives the same figure (RMB 18,672m and 28,574m), and it fits KION's revenue.
- **The first half of 2015** had an early ratio from KION's first months inside the group (1.03), and we lost it.

## Lead: middle 28 days, shortest 13, longest 35

- **Weichai's side:** date and time of each results paper on HKEXnews.
- **KION's side:** for all 15 counted halves the date is printed on KION's own slides. The links for January to June 2025 and July to December 2018 lead to the slides; the others lead to the report of the same day. All halves are in `timing.csv`.
- **Does Weichai say it earlier?** Not that we found. Its quarterly reports have no segment figures. Its 18 English profit alerts since July 2014 give no revenue. The Chinese versions were not opened.
- **First and third quarters are not forecast:** both companies report within about a day.

## The figure

- **Sales to outside customers of the logistics segment,** as first printed. The name changed twice, but the description stayed: forklift trucks, warehouse technology and, from 2016, supply chain systems (Dematic, bought by KION itself).
- **The segment tables were rearranged in late 2019.** The logistics line did not change: the first half of 2019 is the same to the cent in both versions.
- **KION joined in June 2014,** so the first forecast is January to June 2015.
- **KION's own rule change:** it restated 2017 by about 0.7% in 2018. We used first prints and corrected nothing.
- **Dematic:** the simple forecasts were given Dematic's printed yearly sales (US$1,796m) for the months missing from their base.

## Next result

**July to December 2026.** KION is expected on 4 March 2027 (Quartr's calendar), Weichai in late March 2027 (its usual time, no date seen). A live forecast needs KION's full-year revenue, the ECB rates to 31 December, the ratio 1.0032 and the first half already printed (RMB 45,684m).

**Before KION reports,** its guidance of EUR 11.45bn to 11.75bn gives about RMB 43.8bn to 46.2bn, middle 45.0bn, against 47.9bn a year ago. This uses rates to 22 December.

## Sources and terms

- **Weichai:** [HKEXnews](https://www.hkexnews.hk/), 75 papers by script. Its terms forbid scripts without permission. This rests on an owner-reported permission of 21 December 2026, which we have not seen. One link per value in `segment.csv` and `group.csv`.
- **KION:** revenue, dates and guidance read through Quartr under the owner's standing permission, one link per value in `kion.csv` and `guidance.csv`. KION's own site was not opened. KION published all of this itself. Quarterly revenue comes from Quartr's figures table; the ones we opened, and the yearly totals on the slides, agree with it.
- **2014 figures for KION** are the year-ago columns of its 2015 reports.
- **European Central Bank** daily rates (file saved 23 December 2026).

**Seen before the rules were fixed:** the segment and group figures for the first half of 2025, group revenue for the first half of 2026, and all KION figures. The structure of Weichai's papers was read with every digit hidden. Readable copies were on the same disk by then but were not opened.

**Rule slip:** two early Quartr calls, for two different documents, were sent together instead of one at a time. Nothing was refused.
