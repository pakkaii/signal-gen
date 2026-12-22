# Independent review: Labrador Iron Ore Royalty

Code: `review.py`, written from `frozen_choices.json` without using the original scorer. Everything under "After the fact" was chosen after seeing the result.

## Does it rebuild?
Yes. All 28 quarters match on both lines (forecast, benchmark, win or loss, lead), and so do all 135 printed win counts and averages on each line. Benchmark: same as last quarter. `fx_wb.csv` matches the raw files for 2018Q4, 2024Q4 and 2025Q1.

- Main line outside 2020-23: 13/14, average miss 8.57% v 16.48%. Last 8: 8/8.
- World Bank line: 12/14, 7.90% v 16.48%.

## Figures at source
- **Labrador, in Quartr:** 2023Q4, 2024Q4, 2025Q1, 2025Q2 and 2026Q3 match, with their dates. The 2023Q4 and 2024Q4 decimals come from year less nine months.
- **Labrador, search text:** 2019Q1 (39.2) and 2019Q4 (39.6, 5 March 2020) match. **The 2019Q1 results date, 13 May 2019, was not confirmed.** An earlier project note gives the same date, also from search text. The lead is only 3 days; if the date is wrong and the lead vanishes, the record is 12/14.
- **Rio Tinto tonnes:** 2018Q3 to 2019Q4 and 2023Q3 to 2026Q3 match (19 quarters).
- **Vale prices:** 2018Q3 to 2026Q3 were searched for in the filings named; all were found. 2024Q4 fines (US$93) also match Vale's own release of 19 February 2025.
- **Seven hand-filled Vale dates:** each is the results-call date or the day after the evening release, so none is too early. Six are in scored quarters, with leads of 5 to 19 days. Five of those are wins, and none depends on the exact day.

## Look-ahead
- No earlier revenue was used before it was public. No previous-quarter tonnes or prices differ from their first print.
- The pellet and concentrate split for 2018Q3 to 2019Q2 comes from Rio's October 2019 review. It was not confirmed as public at the time. If only the total had been known, 2019Q1 is still a win (-5.8% v +19.3%). 2018Q4 is a loss anyway.
- 2025Q1 tonnes come from the July review. Search text shows April tables whose total (Rio's share) fits. The split was not confirmed here; with the total only, it is still a win (+26.9% v +57.3%).
- Prices for 2020Q1, 2021Q4, 2022Q2, 2022Q4 and 2023Q1 are later prints, all inside 2020-23. 2024Q4 is also a later print (the April 2025 report); its fines price matches the original release, and its pellet price (US$143.0) was not checked against it. Vale's January 2026 report prints the same two prices.

**One real problem: "5 of the last 8 seen" is too low.** The scout's note (`idea_scout/notes/evening_A.md`) says it opened the 2026Q3 and 2025Q3 reports, "which list all 15 quarters from Q1 2023". So the revenue of all 11 clean quarters from 2024 had been on screen before the freeze. The form had been tried on only two, and it has no fitted number, so the harm is probably small. But the cap is written in terms of seen quarters.

## After the fact
Form against same as last quarter, outside 2020-23, unless said.

| Change | Wins | Miss v benchmark, % |
|---|---|---|
| As run | 13/14 | 8.57 v 16.48 |
| Add 2019Q2 (-3.5%) and 2019Q3 (+3.8%) | 15/16 | 7.96 v 17.03 |
| Without 2025Q1 | 12/13 | 6.61 v 13.34 |
| Without 2024Q4 | 12/13 | 7.77 v 15.78 |
| Without both | 11/12 | 5.58 v 12.32 |
| 2024 on | 11/11 | 9.22 v 17.26 |
| Against year ago | 10/14 | 8.57 v 17.43 |
| Against year ago x growth | 11/14 | 8.57 v 22.95 |
| Against two-year average | 9/13 (69%) | 8.87 v 19.65 |
| Not seen, frozen list | 8/9 | 10.89 v 18.90 |
| **Not seen, if all from 2023 count as seen** | **2/3 (67%)** | 6.20 v 13.60 |
| The same, plus 2019Q2 and 2019Q3 | 4/5 | 5.19 v 16.53 |

The best single simple forecast in the clean quarters is still same as last quarter, so (d) changes nothing.

## The two big misses
**2024Q4 (-19%).** Tonnes are not the cause: Labrador's royalty tonnes equal Rio's (2.31 and 1.94 Mt). The price is. The royalty implies about US$130 to 135 a tonne, against a stated US$109 in 2024Q3 and US$110 in 2025Q1. The 65% iron index only went 114, 118, 117. Labrador does not explain the jump.

- *Guess:* later price adjustments or a timing catch-up. In support, the royalty was 6.3% of Rio's printed mine sales in the second half of 2024 and 5.4% in the next half, against 5.9 to 6.0% in the others.
- *Guess:* a small part is currency. The US dollar ended the quarter at C$1.44, against an average of 1.40.

**2025Q1 (+34%).** Mostly the same error coming back, because the form starts from last quarter's revenue. Had 2024Q4 been what the form gave, the miss would be +8.7%. Using Labrador's own pellet tonnes as well (2.15 Mt, against Rio's 2.31) it would be +3.0%.

## Does price add anything?
Through 2023, yes: 4.48% v 12.05% in 2020-23, when prices and currency moved about 10% a quarter. From 2024, no: tonnes alone miss by 8.33% against 9.22%, and are closer in 7 of 11 quarters. That holds without the two big misses (4.84% v 5.37%). Prices and currency moved only about 3% a quarter, less than the mismatch between Vale's price and this mine's. Since 2024 the result is a tonnes signal. Price is insurance for when prices swing again, not something recent quarters prove.

## Verdict
Read literally, the frozen cap is met (8/9 not seen, smaller miss), so "caution, close to worth building" follows from the rules. Its premise is wrong, though. With all revenue from 2023 counted as seen, only 3 clean quarters are unseen and 2 were won: 67%, under the 70% needed, and too few to mean much.

**Recommended: plain "caution"**, with the seen count corrected, until new quarters come in. The beat over simple forecasts is sturdy; the claim that it was tested on unseen quarters is not.
