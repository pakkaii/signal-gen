# Steam player counts: deep test of six game companies (22 November 2026)

## Verdict for the family

**build with caution**, and only for publishers of paid PC games that sell mostly on Steam (Paradox, CD Projekt, more weakly 11 bit). **skip** for the three whose money comes from in-game spending, consoles or deals (Pearl Abyss, Krafton, Ubisoft). No company cleared every bar, so nothing is recorded as "worth building".

The main lesson: the number of people playing is **activity**, and for a paid game revenue is **new sales**. Plain player counts do little. What carries the signal is the **surge**: how far a month's players stand above the game's previous three months, which marks launches, add-ons and sale events.

## What was tested

- **Figures** (one main figure per company): Paradox total revenue; 11 bit revenue; CD Projekt "sales of products" of the games studio; Pearl Abyss Black Desert revenue; Krafton PC revenue; Ubisoft PC net bookings (net bookings = what customers were billed; PC share times total, so partly derived).
- **Signals** (all free, no sign-up): steamcharts.com monthly **average** and **peak** concurrent players (people in the game at the same moment) for 91 games, summed per company; **surge** built from them; Wikipedia page views of the main games (attention); exchange rates (players pay mostly in dollars). Two alternative-data kinds at company level: player counts and web attention.
- **Not used:** Valve's review histogram and store details. robots.txt allows them, but the Steam Subscriber Agreement's wording on scripts is ambiguous and the owner has not ruled, so they were not scripted. Review counts are the only free sales-type proxy; this is the main gap. No Twitch, price or discount history is lawfully free.
- **Simple forecasts, all five scored:** same as last quarter, same year-on-year growth as last quarter, same as a year ago, four-quarter average, and a release-aware one (typical past step for quarters with a launch). The **hardest on the rows being scored** decides each comparison.
- **Forecasters:** 6 no-fit (figure per player from last quarter, from a year ago, or the four-quarter average, times this quarter's players; on average or peak players), 15 fitted combinations (least squares on one or two inputs, including the same models without Steam data), 12 pooled machine-learning models across the six companies (ridge, lasso, tree, forest, boosting, an average; each with and without Steam inputs). 33 versions, 48 with refits. Walk-forward throughout; the last eight quarters of each company were hidden, the named forecasters written to `frozen_choices.json`, then the holdout scored once.

## Does the signal see the company? (before the holdout)

Correlation of quarterly changes in the figure with changes in each signal:

| Company | avg players | peak | surge | Wikipedia | Typical quarterly move: figure / revenue per player |
|---|---|---|---|---|---|
| Paradox | 0.78 | 0.79 | 0.69 | 0.68 | 30% / 26% |
| 11 bit | 0.86 | 0.88 | 0.77 | 0.62 | 39% / 27% |
| CD Projekt | 0.71 | 0.80 | 0.90 | 0.80 | 48% / 51% |
| Pearl Abyss | 0.52 | 0.48 | 0.26 | 0.15 | 12% / 11% |
| Krafton | 0.20 | 0.19 | 0.21 | -0.19 | 27% / 23% |
| Ubisoft (PC) | 0.41 | 0.42 | 0.59 | 0.56 | 36% / 40% |

The bar was 0.30, set beforehand. Krafton failed on every input; Pearl Abyss on surge and Wikipedia. Revenue per player swings almost as much as revenue itself everywhere, so the smoothed (four-quarter) ratio was expected to be the better no-fit form, and was.

## Results for the named no-fit forecasters

Each cell: quarters won / quarters scored, average miss % against the hardest simple forecast's miss %.

| Company | Named forecaster | All | Outside 2020-23 | 2024 on | Holdout (8) |
|---|---|---|---|---|---|
| Paradox | peak players x 4-quarter ratio | 30/42, 16.0 v 21.9 | 14/26, 16.2 v 19.6 | 5/11, 15.1 v 14.7 | 4/8, 12.2 v 16.5 |
| 11 bit | same | 26/41, 28.6 v 38.2 | 16/25, 30.3 v 42.3 | 5/10, 33.7 v 36.9 | 4/8, 39.7 v 42.5 |
| CD Projekt | same | 23/37, 28.3 v 53.3 | 13/21, 25.9 v 30.9 | 8/10, 15.8 v 28.6 | 6/8, 17.5 v 21.7 |
| Pearl Abyss | avg players x last quarter's ratio | 13/28, 13.5 v 10.8 | 8/14, 13.1 v 10.9 | 6/11, 14.1 v 10.4 | 4/8, 17.1 v 10.7 |
| Krafton | same (default, too few quarters to choose) | 10/18, 26.1 v 24.3 | 5/11, 32.9 v 26.7 | 5/11 | 3/8, 35.3 v 25.6 |
| Ubisoft PC | peak players x 4-quarter ratio | 17/40, 47.8 v 35.6 | 10/24, 52.9 v 29.7 | 5/11, 65.5 v 34.9 | 4/8, 52.0 v 37.0 |

The hardest simple forecast was "same quarter a year ago" for Paradox and Ubisoft and the four-quarter average for the others. The release-aware simple forecast was never the hardest.

**Fitted pick, for information only.** For Paradox a level model, revenue = a x players + b x surge (both times the dollar rate), beat the no-fit forecaster by more than 5% before the holdout. It had only 7 quarters outside 2020-23 before the holdout, so under the rules it could not be named. Its record: all 23/31, 10.1 v 20.7; outside 2020-23 10/15, 9.7 v 15.3; holdout **7/8, 7.5 v 16.5**; right direction 81%. The same model that only knows a launch happened (no player data) missed by 36.9%, and players without surge by 17.0%. With only the first two months of the quarter: 21/31, 13.7 v 20.7; holdout 6/8. This is the one result worth following, but 10/15 is 67%, below the 70% bar, and see the incident note below.

## What added nothing

- **Plain player counts for service games.** Krafton's and Pearl Abyss's players moved with revenue only weakly; spending per player (collaboration items, events) decides the quarter.
- **Quarter-on-quarter ratio forms** (last quarter's revenue per player): worst no-fit form for every paid-game company, because the ratio jumps at each launch.
- **Exchange rates** as an added input: no gain (pooled miss 41.7% with, 39.7% without).
- **Wikipedia views:** a model on views alone did as well as views plus players (35.7% v 35.9% overall), and both lost to the hardest simple forecast on the holdout (37 to 41% v 29%).
- **Tree models:** the single tree was worse than the hardest simple forecast (43.4% v 35.7%); forest and boosting were about level with their no-Steam twins on the holdout.
- **Pooling:** pooled ridge with Steam inputs missed by 27.3% against 31.8% without and 35.7% for the hardest simple forecast overall, but on the holdout Steam added nothing (25.0% v 24.7%).
- **Part-quarter data** for 11 bit and CD Projekt: with two months the miss is far larger (11 bit 44% v 29%; CD Projekt 103% v 28%); their quarters are often decided by launches late in the quarter.
- **Ubisoft's own quarter target** misses by 13% on net bookings; the player-count forecaster by 67%. It called the right side of the target in 28 of 45 quarters.

## Lead (by script)

Signals are complete the day after quarter end. Days from then to the first publication of the figure: Paradox median 28 since 2024 (shortest 22); CD Projekt 58 (56); 11 bit 54 (44; two half-years were pre-announced); Pearl Abyss 41; Krafton 37 (28); Ubisoft 22, but the company pre-announced the total in 4 of the last 16 quarters, once before the quarter ended (lead minus 6 days). Using two months adds about 30 days. All three months were public 14 days before the release in 322 of 330 quarters.

## Live check

Forecasts made today for figures not yet reported (in `live_forecasts.csv`): CD Projekt Q3 2026 sales of products **PLN 345m** (last quarter 236m, a year ago 288m), due 24 November; 11 bit Q3 2026 revenue **PLN 48.9m** (last quarter 25.3m, a year ago 44.1m), due 25 November. These are forecasts, not reported figures.

## What it taught

1. For paid games, model **sales events**, not activity: surge beats players, and knowing only the release calendar is not enough; the size of the launch matters.
2. Use the smoothed ratio or a level model; never last quarter's ratio.
3. Where Steam is a small or unknown share (Ubisoft, Black Desert) or money is in-game spending (PUBG), player counts do not forecast revenue.
4. Lump payments (Game Pass, PlayStation Plus, licensing) and deferred pre-orders are invisible to Steam data. The forecaster under-called Q3 2025 for both 11 bit (by 36%) and CD Projekt (by 26%), quarters reported to include such payments.
5. Six companies were judged and none cleared all bars; one or two partial passes among six is what chance alone could give, so the family verdict is caution.

## Unverified, limits, incidents

- **Incident:** before the forecasters were frozen I printed a table of signals beside reported figures that included holdout quarters, then added the level models. The six no-fit candidates were fixed before that and are unaffected; the level model is reported for information only for this reason too.
- The date a month's row appears on steamcharts was not measured (October was present on 22 November; the hourly feed is live).
- App ids for CD Projekt, Krafton and Ubisoft games came from memory and were checked only against the steamcharts page title. Assassin's Creed Black Flag Resynced (July 2026) was not found by search and is missing from Ubisoft's signal. Four tiny 11 bit titles returned HTTP 500 and are missing. Pillars of Eternity, Steel Division and Mechabellum were left out of Paradox (publishing dates unknown). Purchase dates for Prison Architect and Brawlhalla are from memory.
- Reported figures are the scouts' files, not re-read against source documents here; eight Krafton values and Paradox's Q3 2023 Steam figure are marked unverified there. Ubisoft's PC figure is derived from a whole-percent share.
- Steam covers 78 to 88% of Paradox revenue, about half of CD Projekt's, an unstated share elsewhere.
- Series checked for breaks: every game with players has its October 2026 row; PUBG: BLINDSPOT stops in April 2026 and three dead 11 bit titles earlier.
- Paradox's own Steam revenue figure has 11 quarters outside 2020-23, one short; retest after the Q4 2026 report. Krafton also has 11.
- Next step: owner's ruling on the Steam store endpoints (review counts, prices); re-score the Paradox level model after four more quarters.

## Per-company verdicts

- **Paradox Interactive: build with caution.** Named no-fit forecaster has the smaller miss on every view but wins 54% outside 2020-23 and 4 of 8 on the holdout. The players-plus-surge level model (information only) won 7 of 8 on the holdout with half the miss. Lead about 28 days.
- **CD Projekt: build with caution.** Smaller miss on every view, 62% wins, 6 of 8 on the holdout (17.5% v 21.7%). Misses are still large and console or subscription deals are unseen. Lead about 57 days.
- **11 bit studios: build with caution.** Smaller average miss with and without 2020-23, but 4 of 8 on the holdout and a typical miss near 30 to 40%; Game Pass payments dominate some quarters. Weak.
- **Pearl Abyss: skip.** Black Desert: larger miss than the four-quarter average on every view. Crimson Desert has three reported quarters: too few to test.
- **Krafton: skip.** Players do not track PC revenue quarter to quarter, the forecaster loses to the four-quarter average, and there are only 11 quarters outside 2020-23.
- **Ubisoft: skip.** Miss 48% against 36% for "same quarter a year ago"; Steam is a small unknown share, deals move the figure, and the company often pre-announces it.

## Independent review, 22 November 2026

Three reviewers tried to break this result (future data, source figures, verdict). Every headline number was reproduced exactly, and no forecast used data from after its results release. The recorded verdicts differ from the text above in these ways:

- **Paradox: weak caution.** The statement above that the forecaster "has the smaller miss on every view" is wrong: since 2024 it is 5 of 11 with a larger miss (15.1% against 14.7%). A simple forecast this test left out, the average of the same quarter in the last two years, missed by 8.7% since 2024 and 11.2% on the last eight quarters. Three 2016 quarters used 2015 figures that were first printed later; without them the script's own rule would have named a different version. Nine of the last eleven forecasts were too high.
- **CD Projekt: caution, re-score after four more quarters.** Before the last eight quarters it lost outside 2020 to 2023 (4 of 13, 31.0% against 22.2%); the advantage is the holdout itself. Only two of six nearby versions won on the last eight (misses 17 to 28%).
- **11 bit: caution, close to skip.** No edge since 2024 (5 of 10; 4 of the last 8). The lead for first quarters is 29 to 35 days, not 44 to 52, because the forecast needs the fourth-quarter figure, published in mid to late April.
- **Krafton: too few quarters, not skip.** Eleven quarters outside 2020 to 2023. Versions using the year-ago ratio were ahead (13 of 18, 17.8% against 24.3%) but were not named in advance.
- **Pearl Abyss and Ubisoft: skip stands.**
- **The fitted Paradox model** was added after recent quarters had been seen and has 3 of 7 outside 2020 to 2023 before the holdout. Against the two-year seasonal average its last eight are 5 of 8, 7.5% against 11.2%. Information only.

**The two live forecasts are inflated and should be read as ranges.** CD Projekt, due 24 November 2026: the PLN 345m forecast rests on a two-day jump in The Witcher 3's peak players when a free upgrade for existing owners was due on 29 September; on average players it is PLN 284m, so the range is about 275 to 345m. 11 bit, due 25 November 2026: the PLN 48.9m forecast rests on a one-month fifty-fold jump in the 2018 game Moonlighter in August (cause unconfirmed); the range is about 36 to 49m.

## Review counts, tested 23 November 2026

The owner approved reading the store's public review file by script on 22 November. The test and its own independent review are in `review_results.md`. In short: review counts follow revenue about as closely as player counts and forecast it no better, except for 11 bit since 2024, where they meet the bars by exactly one quarter on eight quarters already used above. No verdict changed. Reviews also showed that Moonlighter's August 2026 player jump was not sales.

**Live forecasts, both signals together (forecasts, not reported figures):** CD Projekt, due 24 November 2026: about PLN 255m to 345m. 11 bit, due 25 November 2026: about PLN 30m to 49m, with the review-based versions at 30m to 40m.

## The two live forecasts, scored 23 December 2026: both lost

| Company | Forecast | Average of the last 4 quarters | Reported | Our miss | Its miss |
|---|---|---|---|---|---|
| CD Projekt, sales of products, Jul to Sep 2026 | PLN 345m | 228m | 203m | 70% | 12% |
| 11 bit studios, revenue, Jul to Sep 2026 | PLN 48.9m | 32.2m | 35.0m | 40% | 8% |

Both forecasts had been flagged as inflated by one-off jumps in player numbers: a free Witcher 3 upgrade and an unexplained August spike in Moonlighter. CD Projekt's figure also fell below the whole range given (255m to 345m); 11 bit's was inside its range (30m to 49m). Player counts rose without the sales to match. One quarter does not change the verdicts (caution). Details: [scoreboard](../scoreboard/SCOREBOARD.md).

## New launches and older games, 23 December 2026

Whether a new game lifts sales of the older ones, and whether weighting reviews by the game's age helps, was tested in [f_launch_lift](../f_launch_lift/results.md). Not as a rule, and no verdict changed.
