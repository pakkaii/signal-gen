# Independent review: Direcional, net revenue

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated.

## Verdict: skip. Agreed.

| Version | Won against "same as last quarter" | Miss, ours v rival | On its own |
|---|---|---|---|
| **Four-quarter share (decides)** | 10 of 31 | 13.1 v 11.5 | skip |
| Last quarter's share | 17 of 31 | 9.6 v 11.5 | caution |
| Growth in balance plus sales | 15 of 31 | 10.6 v 11.5 | skip |
| Opening balance alone | 12 of 31 | 15.0 v 11.5 | skip |

## 1. Is the losing version really the one that decides?

Yes. The frozen file calls the four-quarter share the main formula, lists the other three as side forms, and applies the bar to the main one. "Last quarter's share" would be a "caution", but it was not named as the deciding one before the score. It may be tested afresh on another builder; it does not rescue this one.

## 2. Rescoring

All 47 quarters and 423 forecasts agree with `out_first.txt` and `out/periods.csv`. No differences.

## 3. Inputs against the documents

- **Revenue and balance:** every value was found in the text of that quarter's release. April to June 2019 is a picture file; it matches Quartr's copy.
- **First prints:** 97 figures repeated in later reports were compared. Three differ, by 1 or 2 thousand reais. First prints are used.
- **Net sales:** the hard cases from 2015 to 2019 were read one by one, including those with land, a company sale and the block sale taken out. All are right.
- **Dates:** results come the day before Quartr's call in nearly every quarter from mid-2016. For three quarters (July 2020 to March 2021) the date used is the day of the call, perhaps a day late. They do not count.

## 4. Was everything public on the forecast date?

Yes. Every notice and earlier report is dated on or before the forecast date. The shortest lead is 16 days, the middle one 32.

## 5. Order of work

Rules and scorer (02:12:43), inputs with the amendment and a changed scorer (02:17:42), first score (02:17:48), write-up (02:18:43).

**The amendment** was made because the company stopped printing gross revenue by type. It came before the score, but with revenue in view, as `results.md` says. It did not cause the skip:

| Quarters | Won | Miss, ours v rival |
|---|---|---|
| Up to 2024, not touched by it | 5 of 24 | 15.7 v 12.4 |
| From 2025, touched by it | 5 of 7 | 4.1 v 8.2 |

If anything it falls where the formula does well. The change to the scorer does only what the amendment says.

## 6. Fragility

Leaving out any one quarter, our miss stays 0.6 to 2.3 points worse. The skip is firm.

## 7. Corrections made in results.md

- Services were about 40% to 76% of revenue until 2016, not 40% to 70% (76% in January to March 2015).
- Three small differences from later reports, not one.

## 8. What a reader could get wrong

- The last 8 quarters look good (5 of 8, 4.5 v 7.4). Eight quarters do not outweigh 31, and the frozen bar uses all of them.
- "The notice does help" is true for one side version only. It is not a passing result.
