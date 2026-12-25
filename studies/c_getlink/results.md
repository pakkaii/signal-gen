# Getlink: quarterly Shuttle revenue from its own vehicle counts (26 December 2026)

**Verdict: build with caution.** All the bars are met (17 of 23, 73.9%), but one lost win makes it 69.6%, and the project holds such a pass at caution. Independently reviewed: see `review.md`.

**Question.** Getlink runs the Channel Tunnel. About two weeks before its revenue it prints how many trucks and passenger vehicles its shuttles carried. Do those counts give the quarter's Shuttle revenue (EUR 254m in Q3 2026)?

**Short answer: yes, to within 1.6% on average.** The hardest simple forecast missed by 2.9%. Since 2024 the gap has been much smaller (2.0% against 2.3%).

| Quarters | Our miss | Hardest simple forecast | Won | Hardest one without the counts | Won |
|---|---|---|---|---|---|
| **Counted: 2016 to 2019 and 2024 on (23)** | **1.61%** | **2.90%** | **17 (74%)** | **3.14%** | **18 (78%)** |
| Last 8 | 1.83% | 2.70% | 6 | 3.83% | 7 |
| 2016 to 2019 (12) | 1.22% | 3.43% | 10 | 2.92% | 9 |
| 2024 on (11) | 2.03% | 2.32% | 7 (64%) | 3.39% | 9 |
| All, with 2020 to 2023 (35) | 2.46% | 4.38% | 24 (69%) | 9.46% | 29 |
| 2020 to 2023 (12, not counted) | 4.10% | 7.22% | 7 | 21.55% | 11 |

Both rivals are the hardest on the 23 quarters, not on each row.

- **Hardest simple forecast:** a year ago, adjusted for the pound, x growth in all vehicles added together. It uses the counts too, but no truck and car split and no change in price.
- **Hardest one without the counts:** a year ago x latest growth.
- **Others:** year ago 3.2%, average of two years 3.4%, year ago at constant currency 4.2%, the same x latest growth 3.3%, last quarter 18.8%.
- **Company guidance:** none found for Shuttle revenue; Getlink guides to yearly EBITDA.
- **Rival picked afresh on each part:** 2016 to 2019, year ago x latest growth (won 9 of 12); last 8, year ago at constant currency (2.61%, won 6).

Forecasts of a reported figure, not investment advice.

## The method

**Forecast = Shuttle revenue a year ago x half the change in the pound x growth in vehicles x latest growth in revenue per vehicle**

- **Vehicles:** a truck counts as two passenger vehicles. Set by reasoning; Getlink prints no split of the revenue.
- **Pound:** half of revenue moves with it, because Getlink's reference documents for 2007 to 2013 say "around half" is in sterling. Rate: the European Central Bank's average for the quarter.
- **Revenue per vehicle:** its yearly growth in the newest reported quarter.

Nothing is fitted. The pound method in the last line of the table below was added after one release had been read, before any score. The rules and scorer were committed before the first Getlink revenue release was opened. The inputs were committed next, then one score, saved unchanged in `out_first.txt`.

**Versions tried.** One decides. The others cannot:

| Version | Miss | Won of 23 | Last 8 |
|---|---|---|---|
| Without the growth in revenue per vehicle | 2.82% | 13 | 4 |
| Average growth of the last four quarters | 1.73% | 16 | 6 (1.39%) |
| Last quarter's revenue per vehicle | 6.32% | 6 | 1 |
| Pound handled the way Getlink does it (year to date), rivals the same way | 1.60% | 17 | 6 (1.72%) |

Six other settings also ran: truck weights of 1, 1.5, 3 and 4 won 17, 17, 16 and 14; pound shares of 40% and 60% won 18 and 16. Misses were 1.63% to 2.03%.

## Doubts

1. **Against the hardest forecast, which already uses the counts, nearly all the edge is price growth.** Against a year ago with the pound, counts give about 1.8 points and price 0.8. Without the price step we win only 13 of 23. A rival made up afterwards, the hardest forecast plus a flat 3% a year, misses by 1.63% overall and 1.09% in the last 8, better than ours there (we win 13 of 23 and 4 of 8). With 2% it misses by 1.60% and 1.16%, and we win 11 and 2. Nobody could have known the 3% in 2016, so it does not decide. All vehicles x the average price growth of the last four quarters needs no hindsight and misses by 1.52% (built by the reviewer after the score). A live test should carry both.
2. **The truck and car split adds little.** With every vehicle counted as one, the same formula misses by 1.78%, and by 1.60% in the last 8, better than the main one there. The main one was closer in 15 of 23.
3. **The pass is fragile.**
   - With 1% random error in our forecast, wins stay at 70% or more in only 44% of trials.
   - Since late 2023 Getlink prints whole millions, and two older quarters rest on a rounded year. Redrawing that rounding keeps 70% in about 63% of trials, and 5 of the last 8 in 93%.
   - Q2 2026 is a win by less than 0.1 points.
4. **The edge has shrunk since 2024.** On those 11 quarters alone the win share is 64%, under the bar.
5. **The counts are public.** Anyone following the company can do this sum. We did not compare with analysts' forecasts.

**One unusual quarter.** Leaving out any single quarter keeps our miss at 0.48 to 0.60 of the rival's and at least 16 wins of 22 (73%). The worst misses are Q1 2024 (5.7% too high, when price growth stopped), Q2 2025 (3.7% too low) and Q1 2026 (3.4% too low).

**Brexit and strikes.** Leaving out Q1, Q2 and Q4 2019 (stockpiling, the French customs action) gives 14 of 20 (70%), 1.68% against 2.97%. Leaving out 2016 gives 15 of 21 (71%). Leaving out the two quarters partly seen beforehand gives 15 of 21.

**MyFerryLink** left the accounts in 2015. The Shuttle line barely changed (Q1 2015: 124.6 before, 124.8 after). No other redefinition was noticed.

## Timing

| Quarter | Traffic notice | File saved in the state's store | Revenue | Days |
|---|---|---|---|---|
| Q3 2016 | [10 Oct 2016](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2016/10/FCBWR096062_20161010.pdf) | same day | 19 Oct 2016 | 9 |
| Q4 2016 | [10 Jan 2017](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2017/01/FCBWR097996_20170110.pdf) | same day | 24 Jan 2017 | 14 |
| Q1 2017 | [10 Apr 2017](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2017/04/FCBWR099950_20170410.pdf) | same day | 20 Apr 2017 | 10 |
| Q2 2017 | [11 Jul 2017](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2017/07/FCBWR102512_20170711.pdf) | same day | 25 Jul 2017 | 14 |
| Q3 2017 | [11 Oct 2017](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2017/10/FCBWR104572_20171011.pdf) | same day | 19 Oct 2017 | 8 |
| Q4 2017 | [11 Jan 2018](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2018/01/FCBWR106609_20180111.pdf) | same day | 25 Jan 2018 | 14 |
| Q1 2018 | [11 Apr 2018](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2018/04/FCBWR108675_20180411.pdf) | same day | 18 Apr 2018 | 7 |
| Q4 2018 | [10 Jan 2019](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2019/01/FCBWR114877_20190110.pdf) | 26 Feb 2019 (not before the revenue) | 22 Jan 2019 | 12 or 14 |
| Q1 2019 | [15 Apr 2019](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2019/04/FCBWR117042_20190415.pdf) | same day | 18 Apr 2019 | 3 |
| Q2 2019 | [11 Jul 2019](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2019/07/FCBWR119221_20190711.pdf) | 23 Jul 2019 (not before the revenue) | 23 Jul 2019 | 12 |
| Q3 2019 | [10 Oct 2019](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2019/10/FCBWR121136_20191010.pdf) | same day | 23 Oct 2019 | 13 |
| Q4 2019 | [14 Jan 2020](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2020/01/FCBWR122929_20200114.pdf) | same day | 23 Jan 2020 | 9 |
| Q1 2024 | [9 Apr 2024](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2024/04/FCBWR156220_20240409.pdf) | same day | 25 Apr 2024 | 16 |
| Q2 2024 | [9 Jul 2024](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2024/07/FCBWR158020_20240709.pdf) | same day | 25 Jul 2024 | 16 |
| Q3 2024 | [10 Oct 2024](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2024/10/FCBWR159501_20241010.pdf) | same day | 17 Oct 2024 | 7 |
| Q4 2024 | [9 Jan 2025](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2025/01/FCBWR160939_20250109.pdf) | 13 Jan 2025 | 28 Jan 2025 | 19 |
| Q1 2025 | [8 Apr 2025](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2025/04/FCBWR162341_20250408.pdf) | same day | 24 Apr 2025 | 16 |
| Q2 2025 | [7 Jul 2025](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2025/07/FCBWR163765_20250707.pdf) | same day | 24 Jul 2025 | 17 |
| Q3 2025 | [7 Oct 2025](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2025/10/FCBWR164929_20251007.pdf) | same day | 21 Oct 2025 | 14 |
| Q4 2025 | [8 Jan 2026](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2026/01/FCBWR166091_20260108.pdf) | same day | 22 Jan 2026 | 14 |
| Q1 2026 | [10 Apr 2026](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2026/04/FCBWR167287_20260410.pdf) | same day | 23 Apr 2026 | 13 |
| Q2 2026 | [7 Jul 2026](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2026/07/FCBWR168545_20260707.pdf) | same day | 23 Jul 2026 | 16 |
| Q3 2026 | [8 Oct 2026](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/2026/10/FCBWR169715_20261008.pdf) | same day | 22 Oct 2026 | 14 |

- **Middle lead 14 days,** shortest 3 (Q1 2019), longest 19.
- **Proof:** every notice carries its own printed date, and France's official store files it under that date. For 21 of 23 the store's own saved date is also before the revenue. For Q4 2018 and Q2 2019 the file was saved again later, so only the printed date stands.
- **Q4 2018:** the notice says "Thursday 22 January 2019", but that was a Tuesday, so the lead is 12 or 14 days.
- **Four January and July dates** (Q4 2016, Q2 and Q4 2017, Q4 2018) are those announced for the revenue. The release itself was not found.
- **Not counted: Q2 and Q3 2018.** The store has no Getlink notice for them. The frozen rule asks for a dated notice. With assumed dates the formula would have won both (1.4% and 2.0% against 2.1% and 4.0%). With both: 19 of 25 (76%); one flip would leave 72%. The gap was in the store's listings before the second amendment.
- **Q1 and Q2 2016** came before monthly notices began in August 2016.

## Figures

- **`revenue.csv`:** first prints, one document each. 19 of the 23 counted figures come from the release of the day. Q2 2017 and Q4 2018 are the "published" column a year later; that column matched the first print except in 2015, restated by 0.1 to 0.3. Q4 2016 and Q4 2017 are the year in whole millions less nine months.
- **`traffic.csv`:** counts since January, this year and last, as printed that day, with one correction: the October 2015 release prints 2,204,022 cars for nine months, and we use 2,024,022, which the next notice confirms. The quarter is this notice less the previous quarter's.
- **Checks:** 2014's quarters add up to its year and 2017's to its nine months. Cars plus coaches equal the notices' passenger vehicles for 2016 and Q3 2018. A script found each figure taken from the store in its document again.

## Next

- **Next result: Q4 2026.** Last time it came on 22 January. Quartr lists only the full-year results, 25 February 2027. The January date is not confirmed.
- **Still needed:** December's traffic notice (last time 8 January) and the pound's average to 31 December.
- **Known so far:** with no growth in vehicles the formula gives about EUR 163m (pound to 23 December), against 155m a year ago. Each 1% of growth adds about 1.6m. This is not a forecast.
- **A live forecast** should save its row on the day of the December notice and carry four rivals: the hardest simple forecast, year ago x latest growth, the hardest one plus 3%, and all vehicles x the average price growth of the last four quarters.

## Sources, terms and slips

- **Getlink's notices and releases:** paternity Info-financiere.gouv.fr/DILA, from the [open store](https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/); file names and dates are in the links. DILA's own description, page 3: "Les données sont réutilisables gratuitement sous licence ouverte v2.0", with credit, link, file name and date. The host has no robots file.
- **The store lists files without company names,** so about 900 other companies' files were opened to find Getlink's. They were deleted.
- **Exchange rates:** European Central Bank reference rates. **Remaining figures:** [Quartr](https://web.quartr.com/), used for Getlink's own past figures only.
- **Seen before the rules were fixed:** Q3 2026 revenue (254m) and its vehicle growth, the title "Q3 2024: revenue stable", and some vehicle counts. After the rules but before the score: Q3 2016 revenue in a search summary.
- **Slips:** one address on www.info-financiere.gouv.fr was asked for together with its robots file, which turned out to bar it. Only a catalogue came back; it was not used and the site was not visited again. A few Quartr calls went out two at a time. The 2018 gap was visible in the committed inputs before the score, but was not written into the amendment.
- **Would fill the 2018 gap:** Getlink's own newsroom, which could not be reached from here, or Business Wire, whose terms were not read.
