# Independent review: Tan Chong Motor, revenue from car registrations

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: caution. Agreed.

| | Won | Miss, ours v hardest simple forecast | Last 8 |
|---|---|---|---|
| Main form | 18 of 31 | 6.50 v 9.97 (last quarter) | 3 of 8, 7.28 v 5.34 |

A pass needs 22 wins and 5 of the last 8. It fails both, and lately it is worse than its rival.

## 1. Rescoring

Cars were counted again from the raw register files: no difference in any quarter. All 47 quarters give the same forecasts, simple forecasts, actuals and leads as `out_base/periods.csv`, apart from rounding. "Last quarter" is the hardest simple forecast before the last 8 and on all 31. The two-month run (14 of 31, 9.51) and the 30-day run (18 of 31) agree too.

## 2. Revenue from the broker's reviews

**Single quarters? Yes.** In all 34 reviews of a second, third or fourth quarter that supplied a figure, the year to date printed in the same review equals the sum of our quarters.

**One definition? As far as the reviews show.** The line is group revenue throughout, and the segments add up to it in the review I read closely (2025Q3).

**First printed? For 46 of 55.**
- Seven come from a comparison column of a later review, and two (2013Q1, 2013Q2) are worked out. This is disclosed.
- The two worked-out figures are used only as past values, for 2015Q1 and 2015Q2. Without those: 16 of 29, 6.43 v 9.15.
- Without the scored quarters that lack their own review: 17 of 28, 6.54 v 10.17. Also without the quarters that lean on one as "last quarter": 15 of 25, 6.66 v 10.00.
- All these are caution.
- The 2014Q3 review heads its table "MBM Resources", another company. The figures are Tan Chong's: the next review repeats 1,149 and the year adds up. A slip by the broker.

**Unverified:** every figure against the company's own report, and every results date.

## 3. Was everything public on the forecast date?

- No revenue figure was used before its assumed results date.
- **The register is the weak point.** The ten-day delay comes from one file stamp in December 2026. The study holds no evidence that this open file existed in earlier years. If it was first put online later with its history, the older forecasts could not have been made from it at the time. The write-up says dates before December 2026 are not recorded, but not this. Lead is 24 days or more, so a somewhat longer delay would not matter.
- Today's copy differs from the industry's counts quoted at the time by up to 21%. Whether that is later correction or a different way of counting is unknown.

## 4. Order of work

- Rules were committed at 18:28:11, before any count. The register table and the change of revenue source followed at 18:37:22.
- The scorer's file is dated 18:43, before the first review was fetched (19:10). It was committed together with the revenue table at 19:23:51, three seconds before the first output. So git proves the inputs came first, but only file times show that the scorer was written before revenue was read.
- Seven quarters whose revenue was seen beforehand are disclosed. Without them: 15 of 24, 6.77 v 11.27.
- Later variants were kept out of the verdict.

## 5. The points asked about

**The fixed 75% share.** This is the choice that matters most.

| Share | Won | Miss | Last 8 | Verdict would be |
|---|---|---|---|---|
| 30% | 22 of 31 | 6.98 | 5 of 8, 3.95 v 5.34 | **Meets every mark** |
| 50% | 21 of 31 | 6.24 | 4 of 8 | Caution |
| 60% | 19 of 31 | 6.05 | 3 of 8 | Caution |
| **75% (frozen)** | **18 of 31** | **6.50** | **3 of 8** | **Caution** |
| 90% | 16 of 31 | 7.76 | 2 of 8 | Caution |

The 30% was found after the score, so it does not count. Nor would anyone have picked it beforehand: the reviews put about nine tenths of revenue in Malaysia and more in cars (474 and 511 of 530 in 2025Q3), which points to a higher share, not a lower one.

**Price weights.** They hardly matter. Every car at 1: 17 of 31, 6.88. Square root of the weights: 17 of 31, 6.53. Steeper weights (power 1.5): 18 of 31, 6.48.

**Brands.** Nissan only: 17 of 31, 6.87. Without TQ Wuling: 18 of 31, 6.60. The reviews say a sister company, not Tan Chong Motor, sells GAC in Malaysia, so leaving GAC out is right. With it: 17 of 31, 6.53. The reviews name UD Trucks as a brand of the group (580 trucks in 2025, against 6,435 Nissans); trucks were left out and the write-up does not say so. Renault and Infiniti do not appear in any held review: unverified.

## 6. Fragility

- One or two fewer wins: 17 or 16 of 31, caution. Three fewer: 15, skip.
- Without the tax quarters: 14 of 26, 5.69 v 7.52. One fewer win there is exactly half, still caution.
- No change of brands, weights or quarters gives a pass or a skip. Only a much lower share gives a pass.

## 7. Sentences in results.md to correct

- "With 30% to 50% instead, the same formula wins 21 or 22 of 31 and 4 or 5 of the last 8." Say plainly that 30% would meet every pass mark, and that the company's own split gave no reason to choose it.
- "The quarters add up to the printed yearly totals ... for 2014 to 2025" is right. Later reviews print 4,760.0 for 2014 instead of 4,760.6: trivial.
- `frozen_amendment.json` says the broker's disclaimer has "nothing against copying". The write-up says it rules out business or commercial use. The write-up's version should stand. The page is not among the held files, so I could not check it.
- Under "Brands", add that trucks sold by the group are not counted.

## 8. Caveats that must be printed

- Revenue and dates come from a broker's tables, not the company.
- The register's history may not have been public at the time of the older forecasts: unverified.
- The 75% is a guess, and the verdict depends on it more than on anything else.
- It lost to "same as last quarter" in 5 of the last 8 quarters.
