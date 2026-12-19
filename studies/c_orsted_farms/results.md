# Orsted: does a count of its own British wind farms forecast its UK offshore generation? (19 December 2026)

**Question.** Orsted reports how much power its offshore wind farms in the United Kingdom generated each quarter, about five weeks after the quarter ends. Elexon, which runs Britain's electricity settlement, publishes each wind farm's metered output every half hour (dataset B1610), free and without a key. Orsted owns part of each British farm. Adding up its farms' output, weighted by its share, should give its UK figure. This replaces the earlier Orsted test (`studies/c_orsted`), which used national totals and was not testable.

**Short answer: skip for the method fixed in advance; the corrected version is the best count so far and goes to a forward test.**
- The method fixed in advance weighted each farm by Orsted's *ownership* share. That was the right basis until late 2024, when it matched the UK figure within about 1% in almost every quarter.
- From December 2024 Orsted counts several farms at its *accounting* (consolidation) share instead, which is not its ownership share. The fixed method then ran about 22% low and lost.
- Weighted by the accounting share Orsted itself defines, the count missed by 0.8% on average and won every one of the last 8 quarters. That version was chosen after reading Orsted's definition, so the rules do not let it decide this verdict.

These are forecasts of a reported figure, not investment advice.

| Version | Quarters outside 2020 to 2023 won against the hardest simple forecast | Our average miss | Simple forecast's miss | Last 8 |
|---|---|---|---|---|
| Fixed method: Elexon count x Orsted's ownership share | 2 of 11 | 15.1% | 7.6% | 1 of 8 |
| Side form: the same x last quarter's ratio of reported to count | 8 of 11 | 3.1% | 7.6% | 7 of 8 |
| Side form, after reading Orsted's definition: Elexon count x Orsted's accounting share | 9 of 11 | 0.8% | 7.6% | 8 of 8 (7 of 7 unseen) |

The hardest simple forecast was 'average of the same quarter one and two years ago'. It could be fixed on only 7 quarters before the last 8, because it needs two years of history. All quarters 2019 to 2026: the fixed method won 11 of 21 (miss 8.8%), the accounting-share version 18 of 21 (1.3%).

**What went wrong with the fixed method.** Orsted counts generation "consolidated according to the same principles as the financial statements": joint operations at its share, subsidiaries at 100%. Up to 2024 that equalled its ownership share for every British farm, with one exception. Hornsea 2 was 100% Orsted's before its sale in September 2022, and the stake table already had that. Then:
- In December 2024 Orsted sold 12.45% of Hornsea 1, Hornsea 2, Walney Extension and Burbo Bank Extension to Brookfield, keeping 37.55%. Its reports still consolidate these farms at 50%.
- From the first quarter of 2025, Walney 1 and 2 and Gunfleet Sands 1 and 2, which are about 50% owned, are consolidated at 100%.

Both changes push the reported figure above an ownership-weighted count. Orsted's reports state them, but in the accounting notes, not in the generation table.

**What the count shows.**
- *Accuracy.* Weighted by Orsted's accounting share, every quarter from 2022 is within 2% except July to September 2022 (-7.3%). That was the quarter Hornsea 2's sale closed: the stake table switches it to 50% on 1 September, while the exact completion day in September is unverified. Hornsea 3 has not generated yet. Quarters before late 2021 are reported only to 0.1 TWh, which accounts for some of the misses there (April to June 2019 +8%, July to September 2020 -5%).
- *Lead.* Elexon's first settlement run for a day is published within about a week. Orsted reports about five weeks after the quarter, so the lead is about four weeks (assumed from Elexon's settlement timetable, not measured). Today's values are the final runs; the earlier runs may differ slightly.
- *Data.* Every unit has full half-hourly coverage in every quarter. The fixed rule drops a quarter if any operating unit is under 75% complete; none was.

**Next step.** `forecast_live.py 2026Q4` saves forecasts for October to December 2026 (accounting share, ratio form and the fixed form) before Orsted's annual report (about early February 2027); a scheduled run on 12 January 2027 saves them to `live_forecasts.csv`, to be scored when the report is out. Repeat for 2027. Hornsea 3 must be added from its first power, at 50% after the Apollo sale of December 2025.

**Data.**
- Elexon BMRS dataset B1610, through Elexon's Insights API, keyless. The owner allowed its use on 19 December 2026; its licence page could not be read behind a Cloudflare check. Contains BMRS data © Elexon Limited copyright and database right.
- Orsted's UK generation line and the stake history, from its interim and annual reports read through the owner's Quartr connection (approved for Orsted). Two independent extractions agreed on every UK figure. October to December 2019 is from the same-day results presentation. October to December 2020 has no UK figure anywhere. October to December 2021 was first printed a year later. Not independently reviewed, as the fixed method does not pass.

**Files.** `frozen_choices.json`, `units.py`, `get_b1610.py`, `farms.py` -> `farms_daily.csv`, `unit_halfhours.csv`, `stakes.csv` (each farm's ownership share and the share Orsted counts, with the report behind each), `reported.csv`, `score.py` -> `quarters.csv`, `scores.csv`, `score_first_run.txt`.
