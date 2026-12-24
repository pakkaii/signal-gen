# Independent review: Vibra Energia, fuel revenue

The reviewer did not write the test and scored it with their own code (`review.py`, output in `out_review.txt`), written from the frozen text without using `score.py`. "Miss" is the average miss in percent of the reported figure. The hardest simple forecast is last quarter's litres at new prices, unless stated.

## Verdict: too few quarters to judge, very promising. Agreed.

The sum works, and nothing tried here breaks it. What is weak is the proof that the litres were in print in time.

| Quarters counted | Won | Miss, ours v hardest |
|---|---|---|
| All 11, trusting the printed timetable | 11 of 11 | 0.97 v 5.68 |
| 9 with something dated before results | 8 of 9 | 0.89 v 5.31 (same as last quarter) |
| **7 with a dated copy of the by-distributor page** | **6 of 7** | **0.99 v 4.73 (same as last quarter)** |
| The same 7, rival picked on all 11 | 7 of 7 | 0.99 v 5.66 |
| 5 whose revenue had not been seen beforehand | 5 of 5 | 0.68 v 4.87 (same as last quarter) |

## 1. Rescoring

It reproduces: 399 numbers in `out_first.txt` compared, no differences. The fragility table agrees too.

**What a stranger can rerun:** everything from `volumes.csv` and `prices.csv`, which are committed by month and product, so no extra table is needed. The raw files are only in the local data folder. All litres and prices in the committed tables were rebuilt from them and match. A new download will differ as the regulator adds and corrects months, so `out_review.txt` records the raw files' fingerprints.

## 2. Order of work

Rules, inputs and scorer at 02:50:02, revenue table at 02:53:42, first score at 02:53:48, write-up at 02:56:40. None of the frozen files, inputs or first score changed afterwards.

**Seen before freezing:** 13 revenue figures, honestly listed. That is **6 of the 11 counted quarters and 5 of the last 8**.

- The deep-test protocol says never to open the last eight before the choices are frozen. The later brief for this test allows reading documents first, and it wins where they differ. So no rule was broken, but the last 8 are not an untouched test, and no better verdict may rest on them.
- It probably did little harm. Nothing is fitted, and the five unseen quarters did better than the six seen (0.68 against 1.20).
- Git cannot show that no forecast was tried. The table of 36 figures was committed under four minutes after the rules.

## 3. Timing

"Shown" means a date found on a saved copy of the page, or inside a document.

| Quarter | Results | Lead assumed (25th) | Shown in print | Lead shown |
|---|---|---|---|---|
| Jan-Mar 2024 | 8 May 2024 | 13 | national litres only, 29 Apr | 9 |
| Apr-Jun 2024 | 6 Aug 2024 | 12 | nothing before results | none |
| Jul-Sep 2024 | 5 Nov 2024 | 11 | nothing before results | none |
| Oct-Dec 2024 | 24 Feb 2025 | 30 | national litres only, 4 Feb | 20 |
| Jan-Mar 2025 | 6 May 2025 | 11 | 25 Apr | 11 |
| Apr-Jun 2025 | 11 Aug 2025 | 17 | 5 Aug | 6 |
| Jul-Sep 2025 | 5 Nov 2025 | 11 | 4 Nov | 1 |
| Oct-Dec 2025 | 11 Mar 2026 | 45 | 2 Feb | 37 |
| Jan-Mar 2026 | 6 May 2026 | 11 | 5 May | 1 |
| Apr-Jun 2026 | 14 Aug 2026 | 20 | 3 Aug | 11 |
| Jul-Sep 2026 | 4 Nov 2026 | 10 | 3 Nov | 1 |

- **Only one quarter (January to March 2025) is shown to be in print on the forecast date itself, the 25th.** For the other six the dated copy shows the final file of the 1st to 5th of the next month. The preview was probably out earlier, but no copy shows it.
- **The timetable slips.** Copies of 24 April, 24 August and 23 September 2025 do not yet show the preview due on the 20th. In January 2024 an update came on the 15th, which is neither printed day. Previews two weeks after the 25th would have put January to March, April to June and July to September 2024 after results.
- **New evidence for 2024:** the regulator's own monthly paper. The March 2024 issue was made on 29 April 2024 and the December issue on 4 February 2025. They hold national litres, not Vibra's, and the date is when the file was made, not when it was posted. The June issue was made on 6 August 2024, the day of the results. The September file is dated January 2025.
- **If the last month was not out:** without it the formula still wins all four quarters of 2024 (1.6 against 5.7), and 10 of 11 overall (3.1 against 5.7). A late file would cost accuracy, not the result.
- **Is the preview the same file?** Yes, in the one case that can be checked: the file saved in March 2022 has the same products and company names and already holds January 2022. Vibra's figures there have not changed; national litres rose by 0.3%. The jet fuel copy of August 2026 already held final June figures, so it is not a test of a preview.
- **National ethanol was later raised.** The March and June 2024 papers had 3% to 4% less than today's file; petrol and diesel are the same. Vibra's own ethanol looks unaffected: its growth in the file equals the growth it printed.
- **Prices:** in time by the regulator's description. Producer prices come about 12 days after each week. The monthly pump file on the page was last updated on 4 December 2026. No older dated copies were checked, and old prices could have been corrected since.
- **Results dates:** all 11 are the working day before the call listed in Quartr. The hour of release was not confirmed, so the one-day leads may be under a day.
- **One saved copy is mislabelled:** the copy filed under 22 July 2025 shows an update of 5 August, so the Archive must have served a later one. The copy of 24 August shows the same date, so nothing changes.

## 4. Is 2019 rightly left out? Yes.

- The rule was in the first commit. It says proof must be found before the first score, so nothing found now can bring 2019 in.
- **Sales by distributor were public in 2019.** The regulator's bulletin "Abastecimento em Números" gave each distributor's share by product for the year to date. Numbers [61](https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/boletins-anp/ban/boletim-n61.pdf), [62](https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/boletins-anp/ban/boletim-n62.pdf) and [63](https://www.gov.br/anp/pt-br/centrais-de-conteudo/publicacoes/boletins-anp/ban/boletim-n63.pdf) cover 2018, January to March 2019 and January to June 2019.
- **But the two for 2019 came too late.** Their files were made on 10 June and 14 August 2019; results were on 6 May and 31 July. Numbers 64 and 65 are not at the same address, so the second half of 2019 is open. Whether a monthly dashboard existed then is unverified.
- The bulletins do support the litres used: shares for petrol, ethanol, diesel and jet fuel agree with today's file within 0.11 points. Fuel oil differs by up to 3 points.

## 5. Figures against the documents

- **All 11 counted figures** were read in the company's releases, plus October to December 2023 (43,846) and January to March and April to June 2019. All match. Nine-month and yearly totals add up, so no counted quarter was quietly restated.
- **January to March 2025 is like with like.** Retail 26,970 + B2B 16,868 = 43,838. The same two lines for the quarter before are 27,966 + 16,481 = 44,447, exactly the net revenue first printed for October to December 2024. The rest of the headline (1,198) is exactly the electricity segment.

## 6. Is the rival hard enough?

Chosen as the frozen file says. It is almost a tie: 5.68 against 5.70 for "same as last quarter", which beat the formula once. "11 of 11" hangs on that 0.02.

| Harder rivals, set directly against the formula | Won | Rival's miss |
|---|---|---|
| Whole market's litres x prices | 9 of 11 | 2.69 |
| Diesel price x national litres | 10 of 11 | 3.02 |
| Year ago x growth in national litres x prices | 11 of 11 | 3.29 |
| Average of the same quarter in the last two years | 9 of 11 | 7.98 |

- **A fair harder rival was missing.** National litres x price needs none of Vibra's own litres. It halves the rival's miss, and the formula still wins 9 of 11 with a third of the miss. With 2019 it wins 11 of 15.
- **Company comments:** no revenue figure was given beforehand in what was searched. On the call of 5 November 2026 management spoke of margins and diesel supply for October, without a number.

## 7. Noise

With random errors of 3% in every month and product of Vibra's litres, the usual result is still 11 of 11 with a miss of 1.5. With 5% it is 10 of 11 and 2.2.

## 8. Problems, most serious first

1. Four of the 11 quarters rest on a printed timetable that is known to slip. Two have no dated support at all.
2. "Lead 10 to 45 days" was assumed, not measured. What is shown is 1 to 37 days, one day in three cases.
3. Five of the last 8 results had been seen before the rules were fixed.
4. A national-litres rival was tested only as a side version, and never set directly against the formula.
5. The regulator's terms may forbid scripted downloads (see Access). This does not change the score, but it blocks the live forecast by script.
6. It is bookkeeping. Whether analysts already publish the same sum was not checked.

## 9. Corrections made in results.md

- The lead is now called conditional on the timetable, with the leads actually shown.
- "Even a loss would leave 11 of 12" is now "10 or 11".
- "If proof turned up, there would be 15 quarters" is gone: the frozen rule does not allow it. The bulletins were added.
- The jet fuel copy no longer counts as a check of previews, and the slips in the timetable are named.
- "About a dozen" seen figures is now 13, with 6 of 11 and 5 of 8.
- The direct result against whole-market litres was added.
- "Terms of use were not found" is replaced by what the terms say.

## 10. Fit for a live forecast of October to December 2026? Yes, once the regulator's terms are settled.

This would also give the study its first measured lead. Quartr estimates results on 11 March 2027; the last two came on 24 February and 11 March.

Save by hand unless the owner clears scripts:

| Day | Save, with the date and a fingerprint |
|---|---|
| Now | the two litre files (October and November are in) and both price files |
| 20 to 25 January 2027, daily until December appears | both litre files, the page that prints their update date, the monthly pump price file, the weekly producer price file |
| The same day | the forecast and every rival, committed |
| 1 to 5 February 2027 | the same files again, to measure how far the preview moves |

- Write down first: the forecast from the first complete file counts; the one from February is for information. Name the national-litres rival as well.
- **Watch for tax and subsidy changes.** Management spoke of diesel subsidies on the November call. A change in what net revenue includes would break last quarter's ratio, as in 2022 and 2023.
- **A win makes twelve only if the timetable is accepted for 2024.** On dated proof it would be the eighth quarter, or the tenth with the two monthly papers. Saving every preview from January 2027 is the way to settle it.

## Access: the regulator's terms need a ruling

`results.md` said the terms were not found. They are linked at the foot of the pages the author saved.

- The [site terms](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) allow non-profit copying if the source is named, and forbid using the content to sell services.
- A [2021 document on its services](https://www.gov.br/anp/pt-br/acesso-a-informacao/termo-uso-politica-privacidade-lgpd.pdf) forbids robots, scrapers and any automatic collection without written permission. It describes the service mainly as log-in systems that hold personal data, so it may not be meant for open data files. That is a reading, not a ruling.
- **No script should ask the regulator's site for more files until the owner rules or the regulator agrees in writing.** Until then the files would have to be saved by hand in a browser.
- **This review broke the order too:** it fetched bulletins from the same site by script before reading these terms. It stopped once they were read.

One Internet Archive search was out of service (error 503) and was not repeated. Two bulletin addresses did not exist (404). The Archive's own terms page could not be read by the author. All requests are in `requests_log.csv`.
