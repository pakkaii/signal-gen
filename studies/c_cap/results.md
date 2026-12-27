# CAP (Santiago): mining revenue from Chile's customs file

**Draft, not yet independently reviewed.**

## Verdict

**skip.** In 31 counted quarters the forecast built on customs dollars beat the hardest simple forecast 14 times (45%). Its average miss was smaller, 13.2% against 17.8%, but all of that gain comes from the port accident of 2018 and 2019. In 2024 to 2026 it won only 2 of 11 and missed by more (17.5% against 12.9%). The last eight: 2 won.

## What was tested

CAP owns CMP, which digs about 98% of Chile's iron ore (company slides). The customs service publishes the dollar value of exports by product and month. The question: does the iron ore line, added up for three months, tell CMP's quarterly revenue before CAP reports it?

- **Figure:** revenue of the mining arm CMP, in US dollars, as first printed in CAP's quarterly management analysis. Later quarters are the year to date less the previous year to date. "Mining product sales" is another line: it exists only in a spreadsheet that starts in 2020. The two ran within 2% of each other in 2024 and 2025 but were 13% and 15% apart in the second and third quarter of 2026 (the reason was not looked into).
- **Main formula, fixed first:** customs dollars of the quarter x the usual gap between revenue and customs over the last four quarters x a price step. The price step is there because CMP revalues cargoes whose price is not final: half of the change in the iron ore price from quarter end to quarter end.
- **Rivals:** 9 plain rules and 4 readings of the company's yearly tonnage plan, each alone, with the iron ore price, and with the price and the same revaluation step (39 lines).
- **Hardest rival:** tonnes still to come in the company's yearly plan, split like last year, x revenue per tonne of the last four quarters, moved by the price. Where no plan was in print (2018, 2019), the average of the last four quarters moved by the price.

## Scores

| Quarters | Won | Our miss | Rival's miss |
|---|---|---|---|
| **All counted (31)** | **14 (45%)** | **13.2%** | **17.8%** |
| Last 8 | 2 | 16.0% | 14.6% |
| 2015 to 2019 (20) | 12 | 10.9% | 20.5% |
| 2024 to 2026 (11) | 2 | 17.5% | 12.9% |
| From 2016Q3, monthly publication announced (25) | 11 | 13.2% | 20.1% |
| From 2018Q4, list page known to exist (16) | 6 | 15.6% | 23.0% |
| Without the three partly seen quarters of 2026 (28) | 14 | 12.9% | 18.5% |
| Two months of customs only (31) | 11 | 20.4% | 17.8% |
| 2020 to 2023, for information, its own hardest rival (16) | 12 | 13.0% | 20.2% |

All rows but the last use the rival that was hardest over all 31 quarters. With the hardest rival picked for each cut, the page-known cut is 7 of 16 against 18.4%.

**Second grade (our steps against simpler uses of the same data):** 16 of 31 won against the customs sum taken as the revenue with no step at all (miss 14.5%). Our extra steps add little; in the last eight the plain sum was better (12.8% against 16.0%).

**Side versions:** year ago x customs growth 10 of 31, miss 19.7%; last quarter x customs change 11 of 31, 21.5%; main formula without the price step 14 of 31, 14.8%.

**One odd quarter:** taking out any single quarter leaves "skip" 27 times and "caution" 4 times, never better. The cut without the partly seen quarters also reads "caution", at exactly half won. "Skip" stands: the fixed count is all 31.

## Why it fails (looked at after the score)

- **The gap between customs and revenue is not steady.** Revenue was 0.95 to 1.22 times customs dollars by year between 2015 and 2025, and swings more by quarter (spread 13% in 2015 to 2019, 24% in 2024 to 2026).
- **Cargoes fall in different quarters.** Quarterly changes in revenue match customs changes only loosely (correlation 0.55; 1 would be perfect). They fit a little better with customs months one month later (0.64), as if customs records a cargo after the company books it. That was found after the score and is not a tested rule.
- **Revaluation is large and jumpy.** The company put it at minus 154 million dollars in the first quarter of 2024, when our forecast was 34% too high. Our price step catches only part of it.
- **The win was one accident.** When the ship loader at Guacolda II failed (November 2018), simple rules missed by up to 106%. Without 2018Q4 to 2019Q4, ours wins 10 of 26 and misses by more (13.6% against 12.5%).

## Dates and lead

Results day: the day the company's file was made, which is the same as or earlier than publication (2016Q4: 30 January 2017). Customs day: assumed 14 days after the quarter, the latest of four real stamps (10 January 2023, 7 January 2025, 14 January 2026, 4 December 2026). Lead on that basis: 16 to 67 days.

**Main limit on the data: old customs release days are not proven.** Today's files for 2014 to 2021 carry stamps of 2019 and 2023. A customs notice of 30 September 2016 announces monthly publication from that day; before it, monthly figures by code are not shown to have been out. The verdict is skip in every such cut, so this does not decide it. Values also change later: the yearly totals in a file of March 2026 differ from the files used by up to 4%.

## Data

- **Customs service of Chile** (www.aduana.cl), exports by code and month in FOB dollars, codes 2601. Robots file lets scripts in. Terms: no ban on scripts; "Todos los derechos ... pertenecen al Servicio Nacional de Aduanas". Tables kept local.
- **CAP** (investor.cap.cl and its file hosts): 43 quarterly analyses. Terms: copies "for private and personal purposes only"; the owner ruled this is private use. Tables kept local. The file hosts api.mziq.com and filemanager-cdn.mziq.com have no robots file (answer 404).
- **World Bank Pink Sheet**, iron ore, cost and freight, spot, monthly.
- **Quartr**, owner's standing permission: results calendar and yearly plans (quartr_calls.csv).

All 43 typed revenue figures were found again by script in their own paper, and all 27 that could be checked were reprinted unchanged a year later.

## Order of work (UTC, 27 December 2026)

Rules and scorer 60ca0f2 (16:21); revenue table 3a74471 (16:30); customs inputs 6bcdf8a (16:32); one more date cut e827df4 and first score c5149b4 (both 16:36). The rules were fixed before any revenue figure was listed. The gaps are short.

## Slips

- While checking the layout of the customs files, after the revenue table was committed and before the inputs were, the January values of the iron ore lines showed on screen. No rule was changed after that except one extra date cut in the print-out.
- Versions tried: 1 main, 3 sides, 1 timing check, 2 shorter forms.
- Pages of the company's slides between those read may hold plan changes that were missed (second quarter of 2025, first quarter of 2026: unverified).

## Next dates

October to December 2026: customs file expected between about 7 and 14 January 2027; results about 5 March 2027 (Quartr's calendar, not confirmed). No live forecast is proposed.

Forecasts of a reported figure, not investment advice.
