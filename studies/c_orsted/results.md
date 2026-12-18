# Orsted: does national offshore wind output forecast Orsted's offshore generation? (18 December 2026)

**Question.** Orsted, the Danish wind company, reports its offshore power generation (GWh) four to six weeks after each quarter. Energy-Charts and the British grid operator Elexon publish offshore wind output by country every 15 to 30 minutes, free and without a key. Does the countries' total forecast Orsted's figure?

**Short answer: skip.** These are forecasts of a reported figure, not investment advice.

| Signal | Quarters from 2024 won against the hardest simple forecast | Our average miss | Hardest simple forecast's miss | Last 8 |
|---|---|---|---|---|
| Denmark, Germany, Netherlands (clean data) | 1 of 11 | 14.4% | 5.5% | 0 of 8 |
| UK, Denmark, Germany, Netherlands (UK from Elexon, flawed) | 2 of 8 | 28.9% | 6.8% | 2 of 8 |

Method fixed before Orsted's figures were read (`frozen_choices.json`): Orsted's generation a year earlier x growth in offshore wind output x the recent drift between the two.

**Why it fails.** A country's offshore output grows as every company builds farms there, while Orsted's own output jumps when its farms open or when it sells stakes, and it also runs farms in Taiwan and the US. The two often moved in opposite directions: in 2025 the three countries' output fell 10% to 20% while Orsted's barely changed. Orsted's own seasonal pattern ('last four quarters x the usual share of this quarter') missed by only about 5%. A count of Orsted's own farms would be the right signal (Elexon publishes output for each British wind farm); this test did not build it.

**Data problems.**
- Energy-Charts stopped splitting UK wind into onshore and offshore from 2022. The UK part was taken instead from Elexon's half-hourly GB offshore wind (dataset AGWS), but that series has gaps and values that jump by a factor of ten between half-hours, and the download script missed one day in seven (its end date was exclusive). The UK version is shown but should not be relied on.
- Energy-Charts refused one request (Denmark 2021, 429 too many requests); it was not retried, so 2021 and 2022 have no signal.
- Orsted's figures before 2021 are given only to 0.1 TWh and were used only as bases. Figures from 2022 on were read from the quarterly overview of reports up to two years later; the totals add up and spot checks match the first announcements, but not every quarter was checked against its own report.
- Company figures were read through the owner's Quartr connection with the owner's approval of 18 December 2026, because Orsted's website refuses scripts. Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json` (with the recorded data change), `get_data.py` (Energy-Charts), `get_elexon.py` (Elexon), `reported.csv`, `score.py` -> `quarters.csv`, `scores.csv`.
