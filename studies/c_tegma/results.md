# Tegma: do Brazil's car counts tell its vehicle logistics revenue? (26 December 2026)

*Independently reviewed on 26 December 2026: verdict confirmed ([review.md](review.md)). Lines marked "Correction" were added by the reviewer.*

**Verdict: build with caution.** On 38 counted quarters our fixed formula missed by 5.7% on average. The hardest simple forecast without car counts missed by 8.5%. Ours was closer in 27 of 38 (71%) and in 7 of the last 8. That passes the bar for "worth building" by a single quarter: with one win flipped it is 68%, below the 70% needed. Our rules hold such a case at caution. One of the 27 wins (Q4 2016) was by less than half a point.

**Second grade: skip.** Shorter formulas that also use the car count do as well as ours. The verdict is about the early data, not about our exact formula. *(Correction, 26 December 2026: moved up beside the verdict.)*

**The company.** Tegma moves new cars by truck from Brazil's factories and ports to dealers. It hauls roughly a quarter of the cars sold in Brazil or exported.

**The figure.** Quarterly net revenue of its vehicle logistics division.

**The early data.** Three monthly counts: new cars registered, new light vans registered, and vehicles exported. They come from the dealers' and makers' bodies and are served by Brazil's central bank.

**How much is plain arithmetic?** None of the counts comes from Tegma. But the formula leans on its last reported quarter as well as on the count.

## The formula, fixed before any figure was listed

Year-ago revenue x growth in cars x latest growth in revenue per car.

- **Growth in cars:** this quarter's count over the same quarter a year ago.
- **Revenue per car:** division revenue divided by the national count. It moves with distance, price and Tegma's share. We assume its newest yearly growth goes on.

**This was not a blind choice.** An earlier checker had seen that distance and price move revenue a lot, so the task named a formula that carries them forward. The checker had looked at 2017 to 2019 and 2024 to 2026. On the 19 quarters from 2013 to 2017, outside that look, ours did better still: 5.0% against 9.4%, closer in 15.

*Correction (26 December 2026):* 2017 was inside that look, for distance, so the clean years are 2013 to 2016: 5.5% against 9.8%, closer in 12 of 15. The checker had also seen the typical size of distance changes since 2010, but not by quarter. The checker's own main formula was "last quarter x change in cars". Ours was its second form, "shown only", until the task made it the main one. With the checker's choice the score is 23 of 38 (6.0% against 8.5%), also caution.

## Scores (average miss, percent of the reported figure)

| Quarters | Number | Ours | Hardest without counts | Ours closer |
|---|---|---|---|---|
| **Counted (outside 2020 to 2023)** | 38 | 5.7 | 8.5 | 27 |
| Last eight | 8 | 7.8 | 11.4 | 7 |
| All, Q2 2013 to Q3 2026 | 54 | 7.7 | 18.3 | 37 |
| 2013 to 2019 | 27 | 4.9 | 7.8 | 18 |
| 2018 and 2019 *(Correction: added)* | 8 | 4.6 | 4.2 | 3 |
| 2024 on | 11 | 7.4 | 10.2 | 9 |
| 2018, 2019 and 2024 on (the 19 on Quartr) | 19 | 6.3 | 7.7 | 12 |
| Without six quarters whose growth scouts had seen | 32 | 5.1 | 8.2 | 23 |
| Without the end of auctions and auto parts | 30 | 6.4 | 8.2 | 19 |
| Without the 2018 truckers' strike | 34 | 5.4 | 8.7 | 26 |
| First quarters only | 9 | 7.6 | 10.4 | 5 |

- **The hardest simple forecast** is year-ago revenue x last quarter's yearly growth, with a step for the change in diesel prices. The diesel weight (0.35) is our assumption. Other weights from 0 to 1 give 8.5% to 8.9%.
- **It was picked from 21 named forecasts**, which missed by 8.5% to 23.9% (out_first.txt).
- **Removing any single quarter** leaves the uncapped result unchanged.
- **The 19 recent quarters alone** would give caution too: closer in 12 of 19, miss 18% smaller.
- **Bank analysts' yearly estimates** could be turned into a fourth-quarter figure for only four counted quarters. They missed by 15.0%, ours by 2.1%.

## Second grade: our formula against its own shorter forms

| Form | Miss, 38 quarters | Ours closer |
|---|---|---|
| **Average of ours and "last quarter x change in cars"** | 5.5 | 18 |
| Ours with half the growth in revenue per car | 5.6 | 19 |
| Ours without light vans | 5.7 | 17 |
| Last quarter x change in cars | 6.0 | 19 |
| Ours without exports | 6.4 | 21 |
| Year ago x growth in cars only | 8.3 | 25 |
| Growth in revenue per car only | 13.6 | 32 |

This grade is a skip. The car count carries the result, and several ways of using it do about as well. "Last quarter x change in cars" is the plainest and nearly as good, but it beats the hardest simple forecast in only 23 of 38.

**Two side versions:** revenue-per-car growth averaged over two quarters 6.5%; Tegma's own market table in place of the central bank's 5.8%.

## Why it works, and where it fails

- **The count changes a lot and revenue follows.** Changes in the yearly growth of cars and of revenue went together (correlation 0.78; 1 would be a perfect match).
- **What is unseen is smaller, not small.** Growth in revenue per car shifted by 5.6 points a quarter on average. That is close to our whole miss.
- **Largest misses:** Q1 2025 (20% too high), Q3 2019 (16% too high), Q3 2026 (13% too high) and Q2 2016 (13% too low).
- **Q1 2025 shows the danger.** National exports rose 39%, but exported cars travel far shorter distances. Tegma's market share also fell, from 25.0% to 23.1% ([release](https://web.quartr.com/m/documents/1962638)).

## Lead and timing

- **Lead: 13 to 24 days** for the first three quarters of the year and **48 to 71 days** for the fourth. The forecast date is the 20th of the month after the quarter ends.
- **Proof of the count's date is partial.** The makers' monthly letters carry save dates between the 7th and the 15th for eight quarters: Q3 2024 to Q3 2026, except Q1 2026. That one and the three before Q3 2024 were saved again later. Before 2024 we rely on the usual timetable. *Correction (26 December 2026): the reviewer opened four older January letters. They were made on 6 January 2014, 4 January 2017, 7 January 2019 and 7 January 2020, so December's count was out about two weeks before our forecast date. March, June and September before 2024 remain unchecked.*
- **Revisions:** we used the counts as served today. The first-printed exports we could compare since 2024 were mostly within 4%, once 7% (March 2024). That compares one month per quarter. Exports are about a sixth of the count. Older first prints were not checked. *Correction (26 December 2026): December exports were later changed by +7% (2013), -6% (2016) and 0% (2018, 2019). That is about half a percent of the quarter's count at most.*
- **Results dates** come from the releases, the company's list and Quartr (release_dates.csv).

## The figures used

- **Source:** Tegma's own workbook, 59 quarters. We decided beforehand that first prints set the verdict, and opened all 59 releases on its site.
- **From Q1 2013 on, every release prints the workbook's figure** to its rounding. Six (Q4 2015 to Q1 2017) print whole millions and were read by eye. One was compared with Quartr's copy and matched. *Correction (26 December 2026): the company's file for Q3 2019 is a reissue dated 31 March 2020, not the first print. The original of 7 November 2019 ([Quartr](https://web.quartr.com/m/documents/4073126)) prints the same 299.8 million, so no score changes.* So the workbook and the first prints give the same score.
- **2012 is the exception.** An accounting change in 2013 took joint ventures out of revenue, and Tegma restated 2012. We use the restated 2012 figures, as a base only. This was written down before the score (frozen_amendment.json).
- **That choice matters.** With the old 2012 prints ours is closer in 26 of 38 (5.6% against 8.1%), which is caution outright. Leaving out Q2 to Q4 2013 gives 25 of 35.

## Next live forecast

**Set up on 27 December 2026.** `forecast_live.py` works it out with the tested formula, and the [scoreboard](../scoreboard/SCOREBOARD.md) will show it against the result. The plainest form is saved beside it. Results are expected on 10 March 2027 (Quartr's calendar).

- **Period:** October to December 2026. Counts complete by mid-January 2027; forecast on 20 January; results in March 2027 if the usual timing holds (9 March in 2026).
- **Warning:** the earlier check says Tegma has bought Transcopa and agreed to buy ABC Cargas. Revenue from either would not be in the car count. Find out what is included, and from when, before using the forecast.
- **Checked on 27 December 2026:** Transcopa closed on 30 November and belongs to the *other* division, Integrated Logistics ([call of 1 December](https://web.quartr.com/m/sources/s334995992181382146632)), so it does not touch our figure. ABC Cargas (R$187m of revenue in 2025) would, but it was signed only on 27 November and still needs the competition authority's approval ([notice](https://web.quartr.com/m/sources/s65742025247)). The forecast task checks this again.

## Seen before the rules were fixed

Scouts had seen the division's growth for Q3 and Q4 2023, Q1, Q3 and Q4 2024, Q1 and Q3 2025, and Q2 2026. The tester had seen no revenue figure, only medians of the changes and the remark that revenue per car rose in 18 of 19 recent quarters.

## Sources and terms

- **Counts:** Banco Central do Brasil series 7384 (cars), [7385](https://dadosabertos.bcb.gov.br/dataset/7385-vendas-de-veiculos-pelas-concessionarias---comerciais-leves) (light vans, source: the dealers' body Fenabrave) and 1380 (exports). Open Database License. Registrations match Tegma's own market table within 1% in every month since 2012. Exports run about 6% above it; the central bank's series probably includes trucks and buses.
- **Tegma:** [workbook page](https://ri.tegma.com.br/informacoes-financeiras/historico-de-resultados/) and releases. The [terms](https://ri.tegma.com.br/servicos-de-ri/termos-e-condicoes-de-uso/) say the content belongs to Tegma ("pertencem à Tegma ou a terceiros"). They contain no ban on scripts or private use. Its tables stay local; fingerprints are in local_files.sha256.
- **Makers' letters:** [Anfavea](https://anfavea.com.br/site/conteudos/carta-da-anfavea/). No robots file (404) and no terms link found on the pages opened. The letters stay local.
- **Diesel:** ANP monthly pump price, copied from another study here. Owner-reported permission.

## Order, checks and slips

- **Order (UTC, 26 December):** rules 670dda4 at 14:46; inputs 87bc935 at 15:00; first score 15fdfe9 at 15:02. The gap before the score was short.
- **Later checks** (out_checks.txt) cannot change the verdict. No pair or trio of the named simple forecasts was harder than the one used. Giving our formula the same diesel step lowers its miss to 5.4%.
- **Slip:** Anfavea's file address (www) was used after reading robots only for the address without www. Tegma's file host api.mziq.com was not asked again: another study logged its 404 two days earlier.
- **Slip:** the first Quartr calls were logged together afterwards.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
