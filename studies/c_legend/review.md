# Independent review: Legend Holdings, half-year group revenue (26 December 2026)

**Verdict agreed: skip.** Every number reproduces. No single half decides it, and neither of the two 2016-17 choices does on its own. `results.md` needs the corrections at the end. Code: `review.py`; output: `out_review.txt`.

## What matches

- **Forecasts:** 440 values rebuilt with my own code; none differs (largest gap 0.000004%). All 464 numbers I compared in the score rows of `out_first.txt` agree. Both scripts, run again in a separate folder, give the committed outputs.
- **Legend's figures:** all 96 agree with my own reading of the 24 saved papers. Year-ago columns differ from first prints only for the 2016 property sale.
- **Dates:** 97 dates and times agree with the exchange's lists.
- **Look-ahead:** none. Every input, the ratios included, was in print before its forecast date.
- **Order of work:** rules committed 23:52:51; first results paper requested four seconds later. Rules, scorer and Lenovo table did not change afterwards.
- **Personal details:** none beyond the project's public commit identity. Downloads are git-ignored.

## The two choices about the property sale

Main form against the hardest rival (the group-to-Lenovo ratio in every case):

| Year-ago rest used for January to June 2017 | July to December 2016 out | In, as subtracted | In, property in both numbers |
|---|---|---|---|
| **As fixed (RMB 3.7bn)** | **5 of 13, 1.57% v 1.50%** | 6 of 14, 1.80% v 1.85% | 5 of 14, 1.65% v 1.48% |
| No cut (9.7bn) | 6 of 13, 1.41% v 1.50% | 7 of 14, 1.65% v 1.85% | 6 of 14, 1.50% v 1.48% |
| Less the property segment printed in August 2016 (5.3bn) | 5 of 13, 1.49% v 1.50% | 6 of 14, 1.72% v 1.85% | 5 of 14, 1.57% v 1.48% |

- **Only one cell reaches caution** (no cut, as subtracted). Its 2016 figure mixes two groups, so it does not count.
- **The exclusion was fixed beforehand:** the frozen file names that half. But a clean figure existed. Page 2 of the yearly paper prints revenue with property, RMB 306,953m, which gives RMB 172.0bn for the half. Counting it makes our record worse.
- **The 2017 cut is a rule, applied as written, but a poor one.** It used property's share of the rest in 2015 (62%). The August 2016 paper already showed 46% for the half in question.

## Rivals

| Row | Our miss | Rival shown | Hardest named rival in that row |
|---|---|---|---|
| Last 8 | 1.17% | 2.14%, won 5 of 8 | **1.80%** (Lenovo's growth in yuan), won 5 of 8 |
| 2020 to 2023 | 0.98% | 1.90%, won 7 of 8 | **1.37%** (same), won **4 of 8** |
| 2024 on | 0.86% | 1.46%, won 3 of 5 | 1.44% (same), won 3 of 5 |

- The hardest rival was chosen as the frozen file says, and is fair.
- Of five more I built after the score, two are harder: the average of the two best named rivals (1.32%, we win 4 of 13), and the rest as the average of last half and a year ago (1.26%, 5 of 13).
- **The rest-of-group step is weak, not wrong.** It uses last year's level for something that mostly grew.
- **One side version meets the caution numbers:** rest at last half's level, 8 of 13, 1.29% v 1.50%. The rules rightly bar it from the verdict. It also gains from the 2017 cut: with the 5.3bn base it is 1.35%.

## Does it hang on one half?

No. Leaving out any one gives 4 or 5 of 12. At least two losses would have to become wins.

## Other problems

1. **"We have no signal for it" is too strong.** Joyvio and Levima were 82% of the rest in January to June 2026. The exchange's list holds 22 notices of their quarterly reports, so cninfo was not the only route.
2. **The rest-of-group table mixes footings:** 2015 and January to June 2016 include the property business.
3. **The Lenovo sum check is weaker than it sounds.** 12 of 13 January-to-March values are whole millions, apparently the year less nine months, so they add up by construction.

## Exact changes needed in `results.md`

| | Where | Change |
|---|---|---|
| 1 | "Not independently reviewed." | Replace with: "Independently reviewed: see `review.md`." |
| 2 | After the first table | Add: "The rival is the one that is hardest on the counted halves. In the last 8 halves Lenovo's growth in yuan was harder (1.80%, we won 5 of 8), and in 2020 to 2023 too (1.37%, 4 of 8)." |
| 3 | "the yearly paper leaves property out and the August paper includes it. Counting it as printed gives 6 of 14. With property left in both numbers we missed by 2.7% and the rival by 1.2%." | Replace with: "the income statement in the yearly paper leaves property out and the August paper includes it. Subtracting them anyway gives 6 of 14. Page 2 of the yearly paper also prints revenue with property (RMB 306,953m). On that footing we missed by 2.7% and the rival by 1.2%, and the record is 5 of 14, 1.65% against 1.48%." |
| 4 | After "cut the base too far." | Add: "It used property's 2015 share of the rest (62%); the August 2016 paper already showed 46%. With that figure the record is 5 of 13, 1.49% against 1.50%." |
| 5 | After "no ratio 1.65%, 4 of 13." | Add: "The first would meet the numbers for caution, but the rules fixed beforehand bar side versions from the verdict." |
| 6 | "and we have no signal for it" | Replace with: "and we tested no signal for it" |
| 7 | "not comparable" in the rest-of-group table | Replace with: "14.7 with property, 6.7 without". Below the table add: "2015 and January to June 2016 include the property business sold in 2016." |
| 8 | "**Levima** was left out: cninfo was not used." | Replace with: "**Levima and Joyvio** were left out. HKEXnews lists notices of their quarterly reports; we did not open them." |
| 9 | After "add up to the printed years within US$1m." | Add: "Most January-to-March values appear to be the year less nine months, so this proves little for them." |

## Not checked

Lenovo's dollars against its own papers: none is saved. Legend's one saved notice confirms two quarters. Also unchecked: Quartr's yearly totals and calendar date, HKEX's permission, whether the subsidiaries' notices give revenue, and whether the scorer was run before the committed first score.
