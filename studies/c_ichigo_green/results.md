# Ichigo Green: does sunshine forecast monthly solar output?

*Tested and independently reviewed 26 December 2026. The reviewer agrees with the verdict (`review.md`).*

## Verdict

**Build with caution.** Sunshine more than halves the miss: 2.9% on average, against 6.4% for the hardest forecast that ignores it. Ours was closer in 37 of 53 months and 4 of the last 8. "Worth building" needs 38 and 5, so it falls short by one win on each count.

**It is worth little to an investor.** The figure is only 2 to 8 days early. The fund's income is protected by a rent guarantee. In its notice for November 2026 the fund says output lost at its largest plant has only a slight effect on results, for that reason.

## What was tested

Ichigo Green Infrastructure (Tokyo, 9282) owns 15 solar plants, 29.43 megawatts in all. Each month it prints the power they made, and beside it a plan fixed in advance.

- **Figure:** total output for the month, as first printed. 120 notices, December 2016 to November 2026.
- **Signal:** hours of sunshine at the nearest weather office to each plant.
- **Months:** 101 scored from July 2018. **53 count**; those in 2020 to 2023 do not.

**Formula, fixed before scoring:** plan for the month × the last 12 months' output against plan × a sunshine step. The step compares sunshine with its ten-year normal, weighted by plant size. Its strength is learned only from earlier months: lately, 10% more sun gave about 5% more power.

## Results

Average miss, as a percentage of reported output:

| Forecast | 53 counted | Last 8 | All 101 | Our wins (53 / last 8 / all) |
|---|---|---|---|---|
| **Our formula** | **2.9** | **2.7** | **3.3** | |
| Half plan × last 24 months' ratio, half 3-year average (hardest) | 6.4 | 6.1 | 5.6 | 37 / 4 / 65 |
| Plan × last 12 months' ratio | 6.8 | 7.0 | 5.8 | 39 / 6 / 70 |
| The fund's own plan | 6.8 | 6.6 | 5.7 | 39 / 6 / 70 |
| Same month, 3-year average | 7.1 | 7.4 | 6.5 | 41 / 5 / 73 |
| Same month, 4-year average | 7.5 | 7.9 | 6.5 | 44 / 6 / 76 |
| Same month last year | 7.9 | 8.7 | 7.1 | 48 / 7 / 80 |

All 43 rivals are in `out_first.txt`. No rival had a smaller miss than ours in any of the three columns.

**Second grade: do our extra steps earn their place? No (skip).** A simpler sunshine forecast does as well: last year's same month, corrected for sunshine then and now (2.8%; ours is closer in 26 of 53). It would also be graded caution. A live forecast can use it.

## Where it wins and loses

| Counted months, by size of the rival's miss | Our wins | Our miss | Rival's miss |
|---|---|---|---|
| Biggest third | 17 of 17 | 3.4 | 12.6 |
| Middle | 15 of 17 | 2.5 | 5.6 |
| Smallest third | 5 of 19 | 2.7 | 1.6 |

When the simple forecast is already close, sunshine adds nothing. When it is badly wrong, sunshine was better every time. Which kind of month it is only shows afterwards.

- **Removing any one month, or flipping one win: still caution.**
- 2018 and 2019: 13 of 18. From 2024: 24 of 35.
- Without July 2018, whose direction the tester had seen: 37 of 52.
- **Winter is weakest.** December to February we were 2.5% too high on average. Snow on the seven Hokkaido plants is a likely reason, not tested.
- Joining any two rivals (looked at afterwards) gives 6.3% at best. It does not lower the verdict.

**Main doubts**
1. **Lead.** The forecast needs the month's last day, so it is made on the 1st. The notice came 2 days later in 18 counted months, 3 to 4 days later in 24, and 5 to 8 in 11. *(Added in review: with the last 1, 2 or 3 days set to normal at every station, simulated misses are about 3.0, 3.1 and 3.3%, and the verdict stays caution or better in every run. That would make the forecast up to 3 days earlier. Real daily sunshine was not on disk, so this is a simulation.)*
2. The weather office may correct sunshine later. We used today's values.
   The fund's files may also have been replaced: 53 of 119 carry a server date later than the notice, 44 of them the same day in October 2020. No month was printed differently in a later notice of the same fund year. *(Added in review.)*
3. The dates on which past sunshine values appeared follow the office's normal next-day timetable. We did not see dated proof for each month.

## What it is worth

- Power prices are fixed, so output drives the plants' sales. But if rent falls below a floor, the operator tops it up.
- By fund year, output moved only 0.2% to 3.1%. Good and bad months cancel out.
- Results come twice a year, after the monthly notices have already given the output. The forecast adds nothing there.
- *(Added in review.)* In an average month, the better forecast is closer by about 0.3% of one year's output.
- The fund's site shows each plant's output for the day. Someone saving it daily would need no forecast.

## Known troubles, named before scoring

- **Nago** (29% of size): failing panels. Its own output has slid from 105% of plan in 2018 to 77% in the year to June 2026; for all 15 plants together, from 103% to 96%. *(Corrected in review: the first version gave the all-plant figures as if they were Nago's.)* The 12-month ratio follows it with a delay.
- **Switch-offs by grid companies:** Miyakonojo in Kyushu since 2018, now all regions. In May 2026 Miyakonojo had 16 such days. They are printed only afterwards.
- **Kiryu:** cable theft, February 2024, called very slight. Without February to June 2024: 34 of 48.

## Next live forecast

**December 2026**, notice expected about 6 to 8 January 2027. Provisional: **1.67 million kWh**, against 1.84 for the hardest rival and 1.83 for the fund's new plan. It uses sunshine to about 25 December and assumes normal days after that; two stations were incomplete and set to normal. December has been dull from Kiryu to Miyakonojo. Redo it on 1 January. The winter lean suggests it may be slightly high.

## Method notes

- **Stations:** 12 offices that still have a real sunshine meter, so the switch to satellite estimates at small stations in March 2021 does not matter. Engaru uses Monbetsu, Nakashibetsu uses Nemuro, Toyokoro uses Obihiro, Abira uses Tomakomai, Iyo uses Matsuyama, Toyokawa uses Irago and Kiryu uses Maebashi. Yamaguchi's normal starts in November 2012, after its station moved.
- **New plan:** in July 2026 the fund reset its plan to its last three years' average. We carry the old plan on so that ratios compare.
- **Order** (UTC): rules 14:57 (`4a035d3`); inputs 14:59 (`242ef27`); first score 15:01 (`366eb65`). Only about two minutes lay between steps.
- Versions using sunshine: 11, all fixed beforehand. `checks.py` came after the score.

**Slips**
- The first run crashed before giving any score, so commit `56e9221` holds an empty file. The mend touched one side version only (`frozen_amendment.json`).
- The fund's plan table went into the first local commit, though its site allows private copies only. Settled on 27 December 2026: they were taken out of this folder and of its earlier commits before publishing. The full files stay on our computer.

## Sources and terms

- **Sunshine:** Japan Meteorological Agency website, monthly tables by station (`www.data.jma.go.jp/stats/etrn/`), processed by us. Its terms (Public Data License 1.0) allow use with credit. There is no robots file.
- **Output and plans:** the fund's monthly notices, linked in `notices.csv`. There is no robots file. Its terms allow copying only for private use ("私的使用"); the owner ruled this is private use. Tables stay local; `inputs_sha256.txt` holds their fingerprints.
- *(Added in review.)* Still in the committed files: the 15 panel sizes, typed into `score.py`, as printed on the fund's public pages. Two monthly figures in `out_checks.txt` were taken out before publishing.
- Nothing refused us. Quartr was not used.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
