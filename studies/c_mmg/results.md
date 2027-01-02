# MMG: half-year revenue from its own reports of metal sold (27 December 2026)

**Independently reviewed on 27 December 2026** (`review.md`). The first score and the verdict stand. Four statements were corrected; they are listed at the end.

**Verdict: build with caution.** The tonnes MMG reports cut the average miss from about 8.7% to 3.0%, so the report really does tell you the revenue early. But the best simple forecast without those tonnes was still closer in 6 of 19 half-years, so our formula won 68%, not the 70% a pass needs.

This is almost all bookkeeping. MMG, a copper and zinc miner listed in Hong Kong (code 1208), prints the tonnes it sold some weeks before its revenue. Metal prices are public. Tonnes times price nearly gives the revenue, and anyone who reads the same report can do the sum. A good score here says the report settles most of the revenue number early. It does not say the market is unaware of it.

| 19 half-years outside 2020 to 2023 | Average miss | Our formula won |
|---|---|---|
| **Our formula, with the tonnes sold** | **3.0%** | |
| **Hardest simple forecast without the tonnes:** average of "company's output guidance" and "last half", both moved to new prices | **8.7%** | **13 of 19** (last 8: 7) |
| Last half's revenue moved to new prices | 11.1% | 16 of 19 |
| Same as last half | 14.1% | 18 of 19 |

- **Why not a pass?** A pass needs 70% of half-years won. 13 of 19 is 68%, one win short. Our miss is about a third of the rival's, which earns "caution". One more win would not have been enough either: our fixed rules hold a pass at caution if it is lost when a single win flips.
- **A rival found in review reads differently.** The mines' yearly output guidance times the market price misses by 8.0%, a little less than the 8.7% above. Our formula beats it in 16 of 19, which alone would read as a pass. We do not use it to raise the verdict: a pass has to beat every sensible simple forecast, and the one above still wins too often. That rule was committed before the new rivals were scored.
- **A simpler sum did better (second grade: skip).** Last half's revenue x growth in (all tonnes x prices) misses by 2.4%, less than our 3.0%. Our metal-by-metal formula wins only 9 of 19 against it. The extra detail did not help; use the simple sum.
- **Lead:** 20 to 55 days before the results, usually 40.
- **Direction:** right about up or down in 18 of 19. The hardest rival got 15.

Forecasts of a reported figure, not investment advice.

## What a pass would have told an investor

Only that total revenue is close to known once the production report is out. Profit is not: costs, treatment charges paid to smelters, tax and one-off items are not in this sum. We did not check analysts' forecasts or the share price. Analysts very likely do the same sum.

## The method

Fixed in `frozen_choices.json` before any revenue figure was opened. Nothing is fitted.

**Forecast, metal by metal** = last half's revenue per tonne sold x change in the average market price x tonnes sold this half. Published hedges (sales prices locked in beforehand) are added.

- **Prices:** World Bank monthly averages. MMG's reports quote exchange prices under licence, so we did not use those.
- **Before mid-2014** MMG did not print revenue by metal, so the same sum is done mine by mine.
- **Second half** = the year as first printed, less the first half as first printed.
- **Rivals:** 22 simple forecasts that never see this half's tonnes. They get the new prices, the published hedges, the company's output guidance, and the removal of mines sold or closed.

## Every counted half-year

Revenue in US$ million. H1 is January to June, H2 July to December.

| Half | Production report | Results | Days | Forecast | Actual | Our miss | Rival's miss | Won |
|---|---|---|---|---|---|---|---|---|
| H2 2011 | 2012-02-08 | 2012-03-28 | 49 | 1,169 | 1,158 | +1.0% | -13.0% | yes |
| H1 2012 | 2012-07-25 | 2012-08-29 | 35 | 1,172 | 1,219 | -3.9% | -2.3% | no |
| H2 2012 | 2013-01-31 | 2013-03-27 | 55 | 1,288 | 1,281 | +0.6% | -4.7% | yes |
| H1 2013 | 2013-07-22 | 2013-08-28 | 37 | 1,228 | 1,178 | +4.3% | +7.8% | yes |
| H2 2013 | 2014-01-23 | 2014-03-11 | 47 | 1,232 | 1,292 | -4.7% | -12.9% | yes |
| H1 2014 | 2014-07-17 | 2014-08-20 | 34 | 1,229 | 1,194 | +2.9% | +4.3% | yes |
| H2 2014 | 2015-01-15 | 2015-03-10 | 54 | 1,328 | 1,286 | +3.2% | -2.9% | no |
| H1 2015 | 2015-07-16 | 2015-08-18 | 33 | 1,134 | 1,114 | +1.8% | -2.8% | yes |
| H2 2015 | 2016-01-28 | 2016-03-09 | 41 | 882 | 837 | +5.3% | +2.5% | no |
| H1 2017 | 2017-07-27 | 2017-08-22 | 26 | 1,864 | 1,942 | -4.0% | +2.4% | no |
| H2 2017 | 2018-01-24 | 2018-03-07 | 42 | 2,146 | 2,201 | -2.5% | -0.2% | no |
| H2 2018 | 2019-01-24 | 2019-03-06 | 41 | 1,710 | 1,771 | -3.4% | +3.5% | yes |
| H1 2019 | 2019-07-18 | 2019-08-21 | 34 | 1,359 | 1,387 | -2.1% | +28.1% | yes |
| H2 2019 | 2020-01-22 | 2020-03-04 | 42 | 1,633 | 1,645 | -0.7% | -14.9% | yes |
| H1 2024 | 2024-07-24 | 2024-08-13 | 20 | 1,848 | 1,918 | -3.6% | +39.6% | yes |
| H2 2024 | 2025-01-23 | 2025-03-04 | 40 | 2,609 | 2,561 | +1.9% | -7.8% | yes |
| H1 2025 | 2025-07-22 | 2025-08-12 | 21 | 2,702 | 2,817 | -4.1% | -6.7% | yes |
| H2 2025 | 2026-01-22 | 2026-03-03 | 40 | 3,363 | 3,401 | -1.1% | -8.3% | yes |
| H1 2026 | 2026-07-21 | 2026-08-11 | 21 | 4,828 | 4,540 | +6.3% | -0.1% | no |

**Left out, decided before any revenue was scored:** 2020 to 2023 (project rule); H2 2010 (a different company); H1 and H2 2016 (the big Las Bambas mine entered the figures); H1 2018 (the Sepon mine left them). **H1 2011** was dropped after the reports were read but before any revenue was opened: the tonnes it needs from 2010 were not fully in print in time. Our formula would have won it (0.2% against 3.9%). The review checked the 2010 and 2011 reports and agrees: sales for July to September 2010 were not in print by the forecast date.

**The exclusions do not decide the verdict.** Our formula would have won all four of those left-out half-years that can be scored (H1 2011, both halves of 2016, H1 2018). With H1 2011 it is 14 of 20, with all four 17 of 23. Both reach 70%, both lose it if one win flips, so both stay at caution.

## How fragile is it?

| Test | Won | Our miss / rival's | Verdict |
|---|---|---|---|
| Counted | 13 of 19 | 3.0% / 8.7% | caution |
| With H1 2011 | 14 of 20 | 2.9% / 8.4% | caution (one flipped win loses 70%) |
| Before 2020 | 9 of 14 | 2.9% / 7.3% | caution |
| Without our two best (H1 2019, H1 2024) | 11 of 17 | 3.1% / 5.7% | caution |
| One win flipped | 12 of 19 | | caution |
| Last 8 | 7 of 8 | 2.9% / 13.6% | |
| Without two half-years where a rival's size of miss had been seen (H2 2015, H1 2017) | 13 of 17 | | worth building |
| With 2020 to 2023 (28 half-years; the hardest rival becomes guidance alone) | 23 of 28 | 3.9% / 12.2% | worth building |
| 2011 to 2015 | 6 of 9 | 3.1% / 5.9% | |
| 2017 to 2019 | 3 of 5 | 2.5% / 9.8% | |
| 2024 to 2026 | 4 of 5 | 3.4% / 12.5% | |

- **One half-year removed at a time:** taking out any of the 13 wins leaves "caution". Taking out any of the 6 losses gives 13 of 18, or 72%, but that is lost again if one win flips, so the fixed rule still says "caution".
- **Two half-years do much of the work.** The rival missed H1 2019 by 28% (a road blockade at Las Bambas) and H1 2024 by 40%. Without H1 2024 its average is 7.0%.
- **Chance:** a coin toss would win 13 or more of 19 about 8% of the time.

**Stronger rivals found afterwards.** We tried eight more mixes after the score. The hardest, two parts guidance to one part last half, misses by 8.3% and our formula wins 12 of 19. The review scored 13 more simple forecasts (two of them the tester had tried). Two came out a little harder than the 8.7% above: guided output x market price (8.0%, we win 16 of 19) and guidance with by-products moved too, averaged with last half (8.5%, we win 13 of 19). The verdict stays at caution.

## Other forms that use the tonnes

| Form | Miss | Our formula won |
|---|---|---|
| One ratio for all metals together | 2.4% | 9 of 19 |
| Without the published hedges | 2.6% | 1 of 19, with most of the rest identical |
| Tonnes x market price, no accounts | 7.9% | 15 of 19 |
| Last half's prices, new tonnes | 8.3% | 14 of 19 |
| Side version: unsettled tonnes at the closing price | 2.5% | 6 of 19 |
| Side version: mine by mine all through | 2.3% | 3 of 19 |
| Side version: average of the last two ratios | 2.8% | 6 of 19 |

All three side versions did a little better than the main formula. They do not count: the main formula was chosen first. The same goes for the simpler sum; it can be the main formula only in a test on new half-years. In all, 1 main formula, 3 side versions, 22 rivals and 4 shorter forms were scored.

**Metal by metal** (13 half-years), our miss against last half moved to new prices: copper 2.4% against 13.1%, zinc 9.1% against 15.0%, lead 6.8% against 14.2%, gold 9.4% against 15.7%, silver 10.8% against 14.3%. Copper was 76% of revenue in H1 2026, so it carries the total.

## Weak points

- **Hedges are no longer published in the production reports.** We found no hedge table after December 2024. Hedge losses inside revenue were US$154 million in H2 2025 and US$127 million in H1 2026. The formula could not see them. They explain nearly half of the H1 2026 miss (US$288 million, or 6.3%).
- **Adding the hedges that were published did not help.** Leaving them out scores slightly better.
- **One frozen rule rested on a wrong belief.** For H2 2018 we took the base tonnes from the accounts, thinking they left out Dugald River's zinc from before its official start on 1 May 2018. They do not. The first score keeps the rule. Repaired (May and June taken as two thirds of the quarter), that half misses by 1.4% instead of 3.4% (1.8% when lead is repaired too, as in the review), and the average becomes 2.9%. The wins do not change, and the first score is the one that counts.
- **Gaps in the reports:** Las Bambas gold and silver sales were not printed before the December 2018 report, and silver sold at the Khoemacau mine not before the December 2025 one.
- **World Bank prices** are today's file, not the file as it stood on each date. The review compared the files of 3 November and 2 December 2026: no price since 2010 had changed. The December file held November's prices two days after the month ended, and the shortest gap in our test is 15 days. We could not confirm the same speed for older years. If the last month were missing, the score would be 12 of 19, still caution.

## Checks

- **Revenue tables:** the metals add up to the printed total in every document that has them. The mines add up in all but two, where our reader missed an "Other" line (US$8.3 million in 2017, minus US$3.0 million in H1 2018).
- **Tonnes:** quarters add up to the year to date except in two rows and one plain misprint (Rosebery copper, June 2022), which we replaced from the earlier report. From 2013 the reports' copper matches the accounts within 1% apart from 2016 and H1 2018, when some mines' metal was not in revenue. Silver, gold and early Dugald River and Century zinc differ more; `check_tonnes.py` lists every gap above 1%.
- **Early news:** none of the 15 notices we opened (profit alerts, hedge and mine notices) gives a revenue figure. Press and analysts' notes were not checked.
- **Source:** all documents came from hkexnews.hk, the Hong Kong exchange's filing site, by script, 10 seconds apart, with no refusals. The site's terms bar scripts. The owner reported the exchange's written permission on 21 December 2026; we have not seen it ourselves. The site has no robots.txt file.

## A live forecast for July to December 2026

- **Next production report:** 20 January 2027, by MMG's own calendar ("subject to change").
- **Results:** expected in early March 2027 (3 March in 2026). No date found.
- **Needed:** tonnes sold in the September and December quarters, from that report; World Bank prices to December 2026; H1 2026 revenue by metal and its hedge losses (US$126.6 million), already on file.
- **Watch:** any hedge volumes MMG publishes, and whether the purchase of Anglo American's nickel mines in Brazil closes. It had not closed at the October 2026 report. Metal from there would have no base.
- **Freeze two forms beforehand:** the main formula and the one-ratio sum.

## Order of work (UTC, 27 December 2026)

| Step | Commit | Time |
|---|---|---|
| Rules and scorer | de3d6cc | 15:02 |
| Tonnes, guidance, hedges, amendment | 2a8b4dc | 15:09 |
| Revenue and checks | 0a897a7 | 15:12 |
| First score, unchanged (`out_first.txt`) | 13eec57 | 15:13 |

The tester says no revenue figure was opened before the 15:09 commit. The results documents were already on disk or being downloaded by then, so this rests on their word. Only about a minute passed between the revenue commit and the score. Later checks are in `checks.py` and `out_checks.txt`, the review in `review.py` and `out_review.txt`.

## Corrected in review, 27 December 2026

1. Taking out one lost half-year does not give "worth building": the fixed one-flip rule keeps it at caution.
2. A slightly harder rival exists (8.0% instead of 8.7%). It does not change the verdict.
3. The simpler sum did better than our formula, not just "as well".
4. "No revenue opened" is the tester's statement, not something the files prove.

Forecasts of a reported figure, not investment advice.

## Live forecast: July to December 2026

*Set up on 2 January 2027. Nothing is saved yet: the production report and December's prices were not used or not out. The choices are in `frozen_live_rule.json`.*

- **Forecast:** total revenue in US$ million, by the exact formula that was tested. `forecast_live.py --check` rebuilds the test and reads three past reports again (17 values, 0 differ).
- **Beside it:** the one-ratio sum, which did better in the test (2.4% against 3.0%). It is a second line.
- **To beat:** the average of last half's revenue and MMG's yearly output plan, both at new prices. The verdict rests on it (8.7%, we won 13 of 19). Plan x market price (8.0%) and two parts plan to one part last half (8.3%) are saved as columns only: a rival found after the score may lower the verdict, never raise it.
- **When:** the evening the production report is out, 20 January 2027 by MMG's calendar ("subject to change"). Last evening 26 January, because last year a profit notice came on 27 January. **Results:** 2 March 2027 by Quartr's calendar.
- **Hedges:** the production reports print none, so the main formula supposes none. The interim accounts (page 29) do list hedges open on 30 June 2026 for July to December: 35,600 tonnes of copper and 29,375 tonnes of zinc. A column for information shows the forecast with them. The test never used such lists.
- **Nickel in Brazil:** not closed by any notice on the exchange's list up to 2 January 2027. The European Commission had to decide by 21 December 2026, and the contract's last date was 31 December. The outcome is unverified. At most eleven days of nickel sales could be missing; they would be left out of every column.
- **Output plan used (report of 14 October 2026):** Las Bambas 390,000 to 400,000 tonnes of copper, Kinsevere 70,000 to 75,000, Khoemacau 43,000 to 48,000; Dugald River 175,000 to 180,000 tonnes of zinc, Rosebery 32,000 to 37,000. "Upper end" of a range is its upper half, as in the test.
- **Doubt:** the main formula will be too high if hedge losses go on. In January to June 2026 they were US$126.6 million and it was 6.3% too high.

Forecasts of a reported figure, not investment advice.
