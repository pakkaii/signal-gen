# Independent review: Ipiranga, fuel revenue (25 December 2026)

The reviewer did not write the test. Own code, `review.py`, was written from the frozen text without importing `score.py`; output in `out_review.txt`. "Miss" is the average miss in percent of the reported figure. The rival is national litres x prices unless stated.

## Verdict: too few quarters to judge. Agreed, and slightly weaker than it looked.

| Quarters counted | Won | Miss, ours v rival |
|---|---|---|
| All 11 | 9 of 11 | 1.68 v 2.74 |
| Without the two under ANP's warning | 7 of 9 | 1.73 v 2.68 |
| Without those and April-June 2026 | 6 of 8 | 1.59 v 2.42 |
| 7 with a dated by-distributor page | 6 of 7 | 2.00 v 3.61 |
| **5 with a dated page and no warning** | **4 of 5** | **2.22 v 3.84** |
| If both warned quarters had been lost | 7 of 11 (64%) | - |

The frozen rule caps the verdict below 12 quarters, and nothing here fails badly enough for a skip. But the 70% bar would not be met if the two warned quarters had gone wrong.

## 1. Rescoring: it reproduces

487 numbers in `out_first.txt` compared, no differences. Litres for Ipiranga, Vibra and the whole market were rebuilt from the raw files for 428 month-products each: the largest difference is rounding. From 2018 on, "IPIRANGA PRODUTOS DE PETROLEO S.A" is the only name with Ipiranga in it. Jet fuel is zero throughout.

## 2. Order of work: kept

Rules, inputs and scorer 03:41:49; revenue 03:45:07; first score 03:45:22; write-up 03:46:22. Rules, scorer, inputs, revenue and first score each have one commit.

- **Seen before:** 4 of the 11 figures, all in the last 8, plus all of Vibra's results. Both are stated. On the 7 not seen: 5 of 7, 1.36 v 1.95.
- **Changes from Vibra's method were fixed first and are sound.** Leaving out jet fuel follows from the file. The new rival makes the test harder: against Vibra's five rivals the gap would be 1.68 v 4.70.
- Git cannot show that nothing was tried. The table came three minutes after the rules.

## 3. The regulator's warning

The copy saved on 18 May 2026, page changed on 7 May, says above the fuel file: "Os dados abertos referente à movimentação de Combustíveis Líquidos apresentam inconsistências nos dados recentes (a partir de outubro de 2025). Em breve, os dados serão atualizados." In English: the open data on the movement of liquid fuels show inconsistencies in the recent data (from October 2025 on); the data will be updated soon.

| Page changed | Files dated | Warning |
|---|---|---|
| 2 Feb 2026 | 2 Feb | no |
| 23 Mar 2026 | 23 Mar | no |
| 7 May 2026 | 5 May | **yes** |
| 3 Aug 2026 | 3 Aug | no |

- **A user at the time was probably not told.** The notice came between 23 March and 7 May, most likely with the page change of 7 May. Ipiranga and Vibra both reported on 6 May, a day before the page changed. A forecast made in January or April would have used the file as it stood.
- **What was in the file then: unknown.** The Internet Archive's index has no copy of the litres file at its present address. The only older copy found is of March 2022, at the former address. One further index request (another folder) got error 503 and was not repeated.
- **National litres were already right.** ANP's monthly papers made on 28 January 2026 (October to December) and 4 May 2026 (January to March) agree with today's file within 0.11% for petrol, ethanol and diesel. The fault was therefore probably not in the national totals. Whether it was in the split by distributor is not stated anywhere.
- **Today's file is right for Ipiranga.** Diesel is 0.3% and 0.9% below what the company printed, petrol plus ethanol 1.1% and 1.3% below, as in every other quarter.
- **So yes, later correction can flatter the test.** The rival can be shown to have been workable in those two quarters, going by the papers' file dates (not posting dates); the formula cannot. Each of the two wins would have held only if that quarter's litres were wrong by no more than about -4.4% to +1.5%.
- **A third quarter is touched.** The April-June 2026 forecast, dated 25 July, divides by January-March litres. No copy between 18 May and 9 August shows whether the warning still stood.

**Vibra**, same test: 11 of 11, 0.97 v 5.68 becomes 9 of 9, 1.10 v 5.55 without the two, and 7 of 8, 0.90 v 4.77 without the three. Against national litres x prices, 9 of 11 (0.97 v 2.69) becomes 7 of 9 (1.10 v 2.45). A dated note was added to that study's `results.md`; its frozen files, inputs and first score were not touched.

## 4. Timing

All 11 results dates are the day before the call listed in Quartr. The date was read on the release itself for January-March 2024 only. The dates in `timing.csv` were read again in the saved pages and are right.

| Quarter | Results | Shown | Days |
|---|---|---|---|
| Jan-Mar 2024 | 8 May 2024 | national litres only, 29 Apr | 9 |
| Apr-Jun 2024 | 7 Aug 2024 | national litres only, 30 Jul (June inferred) | 8 |
| Jul-Sep 2024 | 13 Nov 2024 | nothing | none |
| Oct-Dec 2024 | 26 Feb 2025 | national litres only, 4 Feb | 22 |
| Jan-Mar 2025 | 7 May 2025 | by distributor, 25 Apr | 12 |
| Apr-Jun 2025 | 13 Aug 2025 | by distributor, 5 Aug | 8 |
| Jul-Sep 2025 | 12 Nov 2025 | by distributor, 4 Nov | 8 |
| Oct-Dec 2025 | 4 Mar 2026 | by distributor, 2 Feb, **file perhaps faulty** | 30 |
| Jan-Mar 2026 | 6 May 2026 | by distributor, 5 May, **file under ANP's warning** | 1 |
| Apr-Jun 2026 | 12 Aug 2026 | by distributor, 3 Aug | 9 |
| Jul-Sep 2026 | 11 Nov 2026 | by distributor, 3 Nov | 8 |

- **Only January-March 2025 is shown in print on the forecast date itself, the 25th.** For the rest, the copy shows a later update.
- The copies show an update date, not the file. That the update held the quarter's last month rests on ANP's printed timetable.

## 5. Figures against the releases

- **All 11 counted figures and October-December 2023 were read again in Quartr. All match.** Nine-month and yearly totals add up.
- **Same line throughout:** Ipiranga net revenues, before removing sales between segments. The one change is the loyalty app in January-March 2024. October-December 2023 went from 30,573 to 30,652 (0.3%), and the forecast rightly starts from the first print.
- The July-September 2025 table does label the row "Net income"; the text and later releases confirm it is net revenue.
- No revenue guidance turned up in one search of the calls.

## 6. Is it separate evidence from Vibra?

**Fair for the counted quarters, a little too harsh overall.** "Ipiranga from Vibra's litres" is computed correctly: 1.81 v 1.68.

| Ipiranga's revenue from | Counted 11 | 2021 to 2023 | All 22 |
|---|---|---|---|
| Its own litres | 1.68 | 2.35 | 2.01 |
| Vibra's litres | 1.81 | 4.31 | 3.06 |
| National litres | 2.74 | 3.46 | 3.10 |
| Own beat Vibra's | 5 of 11 | 9 of 11 | 14 of 22 |

- The study left out the 2021 to 2023 comparison, which speaks for Ipiranga's own litres. It is now in `results.md`. Those years never count.
- Why Vibra's litres work so well since 2024: the two companies' shares of the national market moved together (correlation 0.78), probably as irregular sellers lost ground.
- The other way round, Vibra's own litres clearly beat Ipiranga's: 9 of 11, 0.97 v 2.39. Part of that is jet fuel, which Ipiranga does not sell.
- Revenue growth moves together (0.87), formula misses do not (-0.12). Eleven points are too few to rest much on either.
- The conclusion stands: do not add these eleven to Vibra's.

## 7. Other rivals tried, for information

Vibra's just-printed revenue growth: 7 of 11, 1.68 v 2.60. It is out too late for the 25th, and before Ultrapar in only 7 of 11. Year ago x growth in national litres x prices: 8 of 11, 1.68 v 3.56. Neither changes the verdict.

## 8. Problems, most serious first

1. Two quarters are scored with a file corrected later. The study flagged this, but did not say that national litres were right at the time, that one "dated copy" is the file ANP warned about and another may share the fault, or that a third forecast is touched.
2. The four quarters of 2024 rest on a timetable for the litres by distributor. One has no dated support at all.
3. The margin over the hard rival is thin: about one point, and 1.11 v 1.23 in 2024. A late final month turns 9 of 11 into 3 of 11.
4. The comparison with Vibra's litres left out the years that point the other way.
5. One wrong fact: the import subsidy was said to add to revenue. Ultrapar books it as a lower cost of sales.
6. It is close to bookkeeping, as the study says.

## 9. Corrections made in results.md

The warning paragraph, the clean five-quarter line, "on these quarters" in the claim about Vibra, the 2021 to 2023 comparison, and the subsidy. No number from the first score changed.

## 10. A live forecast of October to December 2026?

**Yes, as a second line beside Vibra's, not as a separate success.**

- It costs no extra request: Vibra's script already saves the same litres file and pump prices.
- Quartr estimates Ultrapar's results on 24 February 2027, about two weeks before Vibra's (11 March). It would be the first quarter with a measured lead and a saved preview.
- It would be Ipiranga's twelfth counted quarter, but only the tenth without the warned two.
- Score it against national litres x prices, and save Vibra's litres in the same formula beside it.
- If ANP's page carries a warning on the day, save the page and say so before results.

## Access

ANP's papers and index pages were fetched through `net.py` at least 10 seconds apart, under the owner-reported permission; the reviewer has not seen it. The one refusal-type answer was the Archive's 503. Ultrapar's own site was not used. The requests are in `requests_log.csv` and `get_review.py`.
