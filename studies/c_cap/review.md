# Independent review: CAP's mining revenue from Chile's customs file

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and no Quartr call was made.*

## Verdict

**skip. I agree with the tester's word.** It is a narrow skip by the count: two more wins would have made it caution. Since 2024 the record is poor against anything that uses the company's plan.

| Grade | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| **A, the verdict** | yearly tonnage plan x revenue per tonne x iron ore price | 13.2% | 17.8% | 14 of 31 | 2 | **skip** |
| B, our extra steps | plain customs sum taken as revenue | 13.2% | 14.5% | 16 of 31 | 3 | skip |

**For a newcomer:** Customs dollars show what left the ports, but CAP's revenue also moves with later price corrections and freight, and since at least 2025 the customs file has shown each month's shipments one month late. So since 2024 a plain forecast from the company's plan and the ore price has been closer in 9 of 11 quarters.

## 1. Rebuild

- **Score:** my own code gives the same 14 of 31, 13.24% against 17.78%, last eight 2. All 31 quarters agree with `out_first.txt`, for both misses and for who won.
- **Revenue:** my own reader took all 43 first prints from the papers. No difference. Later quarters are the year to date less the previous year to date, each from its first paper. All 43 file dates agree, and so do the 19 year-ago figures in the papers of 2021 to 2026.
- **Customs:** all 155 months added up again from the raw files, with every code beginning with 2601 (six codes). No difference.
- **Tonnes:** the papers of 2014 to 2019 and 2024 to 2026 carry the same year-to-date tonnes. Those of 2023 agree with the papers of 2024. I could not check 2021, which no counted quarter uses.

## 2. Order of work

- Rules 00:21:43, revenue 00:30:14, customs 00:32:39, extra cut 00:35:38, first score 00:36:23 (local time). The scorer changed by one line, a cut that is only printed. The first output never changed and still comes out the same.
- **The January customs values could not have mattered.** The formula, rivals and verdict rule were committed before. The revenue, tonnes and plan tables still have the fingerprints committed before customs was opened.
- **What the files cannot prove.** At least 15 of the company's papers were on disk before the rules were committed. That no figure was read rests on the tester's word. The gaps are short.

## 3. The hardest rival

- **Known in time: yes, in every quarter.** 23 quarters have a plan in print, the youngest 57 days before the results. Asking on the assumed customs day gives the same plan each time. The previous quarter's results were always out by then.
- **Built as frozen: yes.** Where no plan was in print (2018, 2019) it uses the average of the last four, as the rules say.
- **Fair: yes.** Guidance and published prices are free to rivals. Past tonnes only serve to work out what is left of the plan. It uses no customs data.
- **But the word leans on it.** Without any plan the rival misses by 20.0%, ours wins 17 of 31, and the word would be "caution". Of 21 frozen lines I rebuilt, 17 give caution, 3 "worth building" and only this one "skip". The frozen rule names the closest rival, so this one counts.
- **Not confirmed:** the plans of 2015 to 2017 and 2026 stand in papers on disk. Those of 2024 and 2025 were read from slides that are not on disk. If all plans since 2024 were 0.5 million tonnes higher, the word would be "caution" (16 of 31). If 0.5 million lower, "skip" (15 of 31).

## 4. Missing rivals

The list (`review_candidates.md`, 30dc7e2) was committed before I scored it. I had already seen the tester's output.

- Four of the ten miss by less than the frozen hardest. The closest is half the frozen rival and half last quarter moved by the price: 16.5%. Ours beats it in 17 of 31.
- Read mechanically that would turn skip into caution. **I do not take it:** an added rival may lower a verdict, never raise it.
- For information, half our forecast and half the plan forecast misses by 11.85%, less than either alone. So customs is not worthless, but this was not a frozen formula.

## 5. Why customs dollars fail since 2024

All of this was found after the score. It changes nothing in the verdict.

| 2024 to 2026, 11 quarters | Miss |
|---|---|
| As frozen | 17.5% |
| Without our price step | 22.3% |
| Price corrections known and taken out | 10.6% |
| Corrections and freight taken out | 12.0% |
| The same, with customs one month later | **4.6%** |

- **One month late: shown.** The papers chart shipments by month from January 2025. Customs weight one month later matches them with a correlation of 0.99 and an average gap of 3% over 21 months. For the same month it is 0.15 and 40%. For 2015 to 2019 the quarters fit equally well either way, so the delay may be newer. Why customs is late, the files do not say.
- **Price settlement: shown.** The papers print it each quarter. The largest was minus 154 million dollars (first quarter of 2024).
- **Freight: shown.** None to speak of in 2024, 9% of revenue in 2025, 18% in the first nine months of 2026. In all 11 quarters revenue less corrections and freight equals printed price x tonnes within 3%. Taking freight out does not help by itself, because the one-month delay remains.
- **Other exporters: no.** Customs weight is 1% to 2% above the company's tonnes.
- **Own steel mill: small.** Sales at home were 6% to 8% of tonnes in 2014 to 2019. The mill stopped in 2024.
- **Revised files: at most a small part.** Yearly totals moved by up to 4%. Months cannot be checked.
- **The delay cannot be used in time.** The next month's file comes about 45 days after the quarter, before the results in only 5 of 31 quarters, all of them fourth quarters.

## 6. Robustness (frozen hardest rival)

| Quarters | Won | Our miss / rival's | Word |
|---|---|---|---|
| 2015 to 2019 | 12 of 20 | 10.9% / 20.5% | caution |
| 2024 to 2026 | 2 of 11 | 17.5% / 12.9% | too few |
| Without the accident quarters (2018Q4 to 2019Q4) | 10 of 26 | 13.6% / 12.5% | skip |
| Before the accident (2015Q1 to 2018Q3) | 8 of 15 | 10.7% / 12.2% | caution |
| Without the three partly seen quarters | 14 of 28 | 12.9% / 18.5% | caution, at exactly half |
| One win more | 15 of 31 | | skip |
| Two wins more | 16 of 31 | | caution |
| One win fewer | 13 of 31 | | skip |
| Any one quarter left out, same rival | | | skip, all 31 times |

The mean gain is 4.5 points with a standard error of 4.3, so it could be chance. Without the accident it is minus 1.1.

Since 2024 I set ours against 31 simple forecasts. It misses by less than 20 of them, mostly those built on past revenue. The 11 that do better all use the company's plan.

## 7. Private tables

No revenue, tonnes or customs series is in git. Three things were by period:

- the yearly tonnage plans, typed in `make_revenue.py`: moved to `data/typed/plan.py`; still in 3a74471 and every later commit before this one;
- revenue over customs by year, and revenue over product sales by quarter, in `out_later.txt`: now only ranges; the full lines are in aab03a0. They are ratios, not the tables;
- the plans are also written out in `frozen_amendment.json` (from 3a74471). I left it, because frozen files are not altered. **The owner may want to decide on this one.**

## Corrected in results.md

Verdict section with reason, firmness and second grade; causes measured instead of guessed; the reason for the 13% and 15% gap in 2026 (the spreadsheet line leaves out freight and price corrections from the second quarter of 2026); "independently reviewed".

## Not confirmed

Customs release days before 2023; the plans for 2024 and 2025; possible plan changes on slides nobody read; that no figure was seen early.

## My own limits

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. Section 7 of `review.py` also reads customs weight files from another study's private folder.

Forecasts of a reported figure, not investment advice.
