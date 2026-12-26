# Dom Development, TVS Motor and Hypoport: revenue from their own early volume notices (24 December 2026)

**Later note (26 December 2026): Dom Development is lowered to "build with caution"; TVS Motor stands.** Given the rise in flat prices, "same quarter a year ago" won 4 of the last 8 against our Dom formula, one too many. Without our price step the flat count does better (29 of 31, and 7 of the last 8), but that version was picked knowing its score. See the rechecks of [Dom](../recheck_passes/findings/dom_development.md) and [TVS](../recheck_passes/findings/tvs_motor.md).

**Question.** Shortly after each quarter, a Polish flat builder says how many flats it handed over, an Indian motorbike maker how many it sold, and a German mortgage platform how many loans ran through it. Do those counts give revenue before the results?

**Short answer: worth building for TVS Motor and Dom Development. Caution for Hypoport.**

| Company | Won outside 2020 to 2023 | Last 8 | Our miss | Hardest simple forecast's miss | Usual lead | Verdict |
|---|---|---|---|---|---|---|
| **TVS Motor** | **25 of 31 (81%)** | 8 of 8 | 1.7% | 6.4% | 27 days | **Worth building** |
| **Dom Development** | **28 of 31 (90%)** | 6 of 8 | 8.0% | 31.0% | 47 days | **Worth building** |
| **Hypoport** | 19 of 33 (58%) | 8 of 8 | 4.8% | 6.6% | 12 days | **Caution** |

- **TVS is the stronger pass.** The miss is small and steady, and it beats every simple forecast in all of the last 8 quarters.
- **Dom's big margin flatters it.** Flats are handed over in lumps, so simple forecasts are very poor. Our own miss is about 10% in the last 8 quarters.
- **Hypoport shows no edge before 2020** (10 of 24) **and wins all nine scored quarters since 2024.** That may be a real change or luck; nine quarters cannot tell.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any of the companies' figures were read, apart from the few listed there. Nothing is fitted.

- **Dom Development:** flats handed over x average revenue per flat of the last four quarters x the rise in Polish flat prices one to two years earlier, when the flats were sold.
- **TVS Motor:** last quarter's revenue x the change in vehicles sold. An electric scooter counts as 1.8 petrol two-wheelers and a three-wheeler as 2.2; exports move with the rupee.
- **Hypoport:** last quarter's revenue, with the part paid on mortgages (about three quarters of it) moved by the change in mortgage volume. The rest is held flat.

The forecast date is the day the notice comes out. A **win** means our miss was smaller than the hardest simple forecast's: "same quarter a year ago" for Dom, "a year ago times latest growth" for TVS, "same as last quarter" for Hypoport.

| Quarters | TVS won | Miss, ours / rival's | Dom won | Miss | Hypoport won | Miss |
|---|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **25 of 31** | **1.7% / 6.4%** | **28 of 31** | **8.0% / 31.0%** | **19 of 33** | **4.8% / 6.6%** |
| Before 2020 | 16 of 20 | 1.8% / 7.8% | 19 of 20 | 7.2% / 36.7% | 10 of 24 | 5.6% / 6.0% |
| 2024 on | 9 of 11 | 1.6% / 4.0% | 9 of 11 | 9.7% / 20.7% | 9 of 9 | 2.6% / 8.3% |
| Last 8 | 8 of 8 | 1.4% / 4.1% | 6 of 8 | 10.0% / 18.4% | 8 of 8 | 2.4% / 7.6% |

## How much is skill?

**Most of it is the count itself.** Revenue is booked when the flat or motorbike is delivered, so this is close to bookkeeping. The value is that the count is public weeks earlier.

- **TVS:** plain units at last quarter's revenue per unit would pass alone (22 of 31, 2.0%). The weights and the rupee cut the miss by only 0.3 points.
- **Dom:** the price term adds nothing. Without it: 29 of 31, 7.6%, and 6.4% in the last 8. Any live forecast should show both versions.
- **Dom, a warning:** "last year's quarter x growth in flats" uses the same count and did better than our form in the last 8 (5.4% against 10.0%). Over all 31 quarters ours is ahead, but narrowly (17 of 31).
- **Hypoport:** it called the direction right in 27 of 33 quarters, but often got the size wrong. Total volume does about as well as mortgage volume.

## How fragile are the passes?

| Test | Won | Miss, ours / rival's | Last 8 |
|---|---|---|---|
| TVS without months dated by assumption | 20 of 26 | 1.7% / 5.9% | 6 of 6 |
| TVS without months read by hand | 17 of 22 | 1.7% / 6.2% | 6 of 6 |
| TVS without either | 12 of 17 | 2.0% / 6.2% | 3 of 3 |
| TVS, tax quarters as first printed | 28 of 31 | 2.3% / 7.5% | 8 of 8 |
| Dom without 2017, when it bought another builder | 24 of 27 | 8.3% / 32.5% | 6 of 8 |
| Dom, prices lagged 4 to 8 quarters | 27 to 29 of 31 | 8.0% to 8.3% / 31.0% | 5 to 7 of 8 |

TVS could lose three more quarters and still pass. Dom could lose six overall, but only one in the last 8. Hypoport is five wins short of a pass, so it is not "close".

## Weak points

- **TVS forecasts run low:** 23 of 31 quarters, and 7 of the last 8, probably because dearer models sell better each year.
- **TVS, four quarters use figures printed a year later.** From July 2016 to June 2017 the releases included a sales tax (excise duty) that is not in the other quarters. We used the later net figures. The rule was written before scoring.
- **TVS, March 2019 units are unconfirmed.** They came from a web search summary of press copies, which we never opened, so our rule no longer lets them decide a quarter. Without the two quarters they touch (January to June 2019), TVS wins **23 of 29** (79%), miss 1.7% against 6.3%, last 8 all won. It still passes.
- **TVS, September 2014 units were corrected** on 25 December 2026: the table held figures printed a year later. This moves one side version in two quarters of 2015 and nothing in the main score ([out_tvs_corrected.txt](out_tvs_corrected.txt); the first run is unchanged in out_tvs_first.txt).
- **Dom, blocks sold to investors distort the average.** October to December 2024 was 26% too high after 300 flats went to one buyer. We count those 300 but leave out 97 similar flats in April to June 2025, because of how each notice was worded. The other way round it is still 28 of 31.
- **Dom, the inputs were saved to the public record after scoring, not before.** The formula and scorer were saved first. File times show the inputs were finished 15 seconds before the score, but the record cannot prove it.
- **Dom, the price source was changed before scoring:** Poland's central bank refused our script, so we used Eurostat's index.
- **Hypoport changed how it counts revenue in 2025.** Two quarters across the change are left out. With them in: 21 of 35, still caution.
- **Hypoport, late 2016 to 2018:** early notices gave only total volume, so total volume is used there. The rule was written before scoring.
- **Hypoport's 2026 lead of 25 days is overstated.** Its early notices now give gross profit about two weeks before revenue.

## Other early news looked for

- **Dom and TVS:** no early revenue figure or revenue target in any notice we hold.
- **Hypoport:** its expected-revenue notices count as the results date. Twice, in 2016, that was the same day as the volumes; both count as lost. Its yearly targets pin only three scored quarters, and missed by 12% on average.
- Press interviews and analysts' forecasts were not checked.

## Checks

An independent reviewer rebuilt every forecast with separate code and matched all of them ([review.md](review.md)). They found one input to correct: Hypoport restated a volume in July 2025. That moved its miss from 4.77% to 4.78%. One Dom report date was a day off, with no effect. First outputs are kept (`out_*_first.txt`). Two TVS figures the reviewer could not confirm were then confirmed in the company's own slides ([December 2022](https://web.quartr.com/m/sources/s49821886105), [June 2025](https://web.quartr.com/m/sources/s59568091661)). So were three Hypoport segment figures ([October to December 2025](https://web.quartr.com/m/sources/s50076199654), [January to March 2026](https://web.quartr.com/m/sources/s57171746820), [April to June 2026](https://web.quartr.com/m/sources/s79801868734)).

## Live forecasts

Forecasts of October to December 2026 will be saved before the results by `forecast_live.py`: TVS Motor on 8 January 2027, Dom Development on 13 January. Rehearsed on past quarters, the script gave the same forecasts as the study. Where a release could not be read safely it stopped instead of saving. Both are on the [scoreboard](../scoreboard/SCOREBOARD.md). Dom is shown three ways: our formula, the same without flat prices, and against last year's quarter moved by the growth in flats. Hypoport has no live forecast yet.

## Sources

- **Dom Development:** its [investor site](https://inwestor.domd.pl/) and Eurostat's house price index.
- **TVS Motor:** its [press releases](https://www.tvsmotor.com/) and ECB exchange rates.
- **Hypoport:** its [press releases and reports](https://www.hypoport.de/presse/).

## Source check, 25 December 2026

A second reader traced every scored figure back to a saved company document or to Quartr. All 59 Dom Development revenue figures and 55 flat counts, and all 56 TVS revenue figures, match. For TVS, 157 of 159 months of units match; the other two are described under Weak points. Both passes stand. One lapse was found: after Poland's central bank site answered with a bot page, our script asked it for another page and a file. The file was deleted unopened and never used.

**Exchange-rate source changed, 26 December 2026.** The European Central Bank's data server now asks AI agents to stay out, so the live forecast takes the same daily rates from the file on the bank's main site. All quarterly averages from 2025 on are identical, and both checks still show 0 differences.
