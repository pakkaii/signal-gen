# Independent review: DH Group, services revenue

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: caution. Agreed.

| Rival | Won | Miss, ours v rival | Last 8 |
|---|---|---|---|
| Year ago x latest growth (hardest over all 19) | 11 of 19 | 3.80 v 7.11 | 4 of 8, 3.40 v 4.48 |
| Same as last quarter (hardest before the last 8) | 14 of 19 | 3.80 v 7.60 | 6 of 8, 3.40 v 9.26 |

## 1. Rescoring

All 34 quarters give the same forecasts, simple forecasts and actuals as `out_svc/periods.csv`, apart from rounding. Total revenue (12 of 19, 10.86 v 13.30) and loan broking alone (13 and 14 of 19) agree too.

## 2. Inputs against the documents

- **Notices:** all 592 typed loan and commission figures were found in the text of the right notice.
- **Revenue:** all 181 typed segment figures were found in the workbook or report, and all 19 Italian figures in the reports. The parts add up to group revenue in every quarter.
- **Limit:** the script shows that a number is in the paper, not that it was read from the right column. I read only the charts for 2025Q4 and 2026Q2; they agree.
- **Dates:** the date used is printed inside all 78 notices and reports.

## 3. Was everything public on the forecast date?

Yes. Every notice came after the last report and before the next one. The shortest lead is 43 days, the middle one 51. Both quarters of each growth rate come from the same notice, so later corrections do not leak in. The Polish commission of April to June 2026 was later cut from 1,160 to 1,041; the first figure is used. Using the later one changes no win.

## 4. Order of work

- Rules and scorer at 19:57:57, input tables at 20:21:11, first score at 20:21:15 (committed 20:21:35). Later variants were kept out of the verdict.
- Some papers were read with numbers masked before the rules were fixed. Git cannot prove the masking.

**Is leaving out the sales of flats fair?** Yes. The choice and its reason were fixed before any revenue was read. Flats were 52% of revenue in January to March 2018 and 28% in the next quarter, and are printed apart. It does help the result a lot: on whole group revenue the miss is 10.9%, and the total is what readers see first. From 2024 on the gap is small: 3.95 v 8.62 on the total, 8 of 11 won against "last quarter" and 6 of 11 against "year ago x latest growth".

## 5. The second rival

The rule that the verdict must also hold against a rival that is harder over all quarters was in the frozen text. It was applied correctly, and it is what turns a pass into a caution.

It is not harsh. Against "last quarter" alone, 14 of 19 is exactly the number needed. One win fewer fails, so the best label possible there was a bare pass.

## 6. Fragility

| Test | Against year ago x latest growth | Against last quarter |
|---|---|---|
| One, two fewer wins | 10, 9 of 19: caution, skip | 13, 12 of 19: caution |
| Without 2018Q4 and 2019Q1 | 10 of 17, 2.88 v 6.16 | 13 of 17, 2.88 v 7.10 |
| Without 2025Q1 | 10 of 18, 3.71 v 6.97 | 13 of 18, 3.71 v 7.56 |
| Without 2026Q3 | 11 of 18, 3.88 v 7.42 | 14 of 18, 3.88 v 7.97 |
| Every forecast 2% lower | 14 of 19, 4.21 v 7.11 | 13 of 19, 4.21 v 7.60 |
| Every forecast 2% higher | 12 of 19, 4.15 v 7.11 | 15 of 19, 4.15 v 7.60 |

- A pass needs three more wins. Four losses to the harder rival were by less than one point (2018Q1, 2018Q2, 2019Q2, 2026Q3).
- Skip needs two fewer wins. The smaller miss is firm in every test.

## 7. Sentences in results.md to correct

- "Our scorer picks the hardest rival from the quarters before the last 8." Correct, but say that this rule and the second one were both fixed beforehand.
- "The flats spoil it." Add that this is mostly 2018 and 2019: from 2024 on, whole group revenue is missed by 3.95%.
- "Loan broking is now about 93% of it." True for the last two quarters; it was 90% to 92% in 2025.
- "It is three wins short, so it is not 'close to worth building'." Right. Add that two fewer wins would make it a skip.
- I found no wrong number among those I checked.

## 8. Caveats that must be printed

- It forecasts services revenue, not the group total.
- It beats "last quarter" clearly, but wins barely more than half against "a year ago x latest growth", and only 4 of the last 8.
- 19 quarters count, eight of them from when the group was about an eighth of today's size.
- The year-end pattern was seen after scoring and can only be tested on new quarters.
