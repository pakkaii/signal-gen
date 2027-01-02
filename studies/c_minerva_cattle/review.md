# Independent review of the Minerva cattle test

2 January 2027. Own code: `review.py`, output `out_review.txt`. Totals only.

## Verdict
**The numbers stand. The word does not.** Under the project's own rules the head count is **too few quarters to judge**: 11 countable quarters, 12 needed. All 11 were won, with a miss of 0.00% against 10.4% (share of the quarter itself) and 10.3% (share of the average quarter). It is not a skip. Revenue is a skip, confirmed.

| Reading | Quarters | Our miss | Hardest simple forecast | Won | Word |
|---|---|---|---|---|---|
| All 14, as the tester counted | 14 | 0.00% | 11.4% and 10.9% | 14 | worth building |
| **Without 2019 (the rules' reading)** | **11** | **0.00%** | **10.4% and 10.3%** | **11** | **too few** |
| Without 2026 | 11 | 0.00% | 10.5% and 9.9% | 11 | too few |
| Without both | 8 | 0.00% | 8.7% and 8.9% | 8 | too few |

## Why 2019 does not count
- The fixed formula multiplies by last quarter's ratio, so it needs the company's own head count for Uruguay. The first workbook on disk that shows it was posted on 24 February 2023. The workbook posted in February 2022 still has only Brazil and "all others".
- In 2019 an investor could have added up INAC's plants, but would have had nothing to check the sum against: no earlier figure for Uruguay and none with the results, only the total of four countries.
- `TEST_BRIEF_R4.md`: "Only forecasts whose inputs were all in print before the forecast date count." The studies of MMG, Legend, Beijing Energy and the Polish flat builders left quarters out for this reason.
- **The case for 14:** the plain sum needs nothing from the company, and the 2019 figures, when first printed, match. That is good evidence for the link. But the verdict is given on the fixed formula, and the tester named the problem in the frozen file without applying the rule.
- **A weaker spot in the 11:** for three quarters of 2024 the previous workbook is not on disk. The company seems to replace its file, so it was probably in print. On proof alone, 8 quarters remain.

## What was rebuilt
Both files were read with new code, the weekly PDF by position on the page. All 54 simple forecasts, both measures, the national-total check, 2020 to 2023 and revenue agree with the first score to the decimals shown. The Paraguayan side table was not rebuilt; it carries no verdict.

My 34 extra simple forecasts were listed in commit 36b8f8a before scoring (5166915 until the branch was rewritten at 20:47; same contents). I had then already seen both sides by quarter on screen. The best of them lowers the hardest miss for heads from 12.9% to 11.4%, and for revenue from 13.8% to 12.9%. No word changes.

## Can a match this exact be real?
Yes. I found no mix-up.
- The state's side is INAC's own workbook and PDF. The company's side is ten workbooks from its own file list. They share no file, and the 2026 sums come out the same when read straight from INAC's page.
- The plain sum is exact to the head in 10 of 14 judged quarters and at most 10 head off in the others. Small gaps, and one large one, suggest two records of the same animals, not one pasted into the other. Copying by the company cannot be ruled out. It would not harm the forecast, because INAC publishes first.
- Ownership dates hold. BPU from September 2023 gives the company's figure for that quarter; from August or October it misses by more than 5%. Without BPU the judged miss is 17.9%, without Carrasco 20.9%.

## The quarter that does not match
It lies in 2020 to 2023. The cause was not found.
- The company's count is the lower one, and its four countries add up exactly to the total in the workbook of February 2022. So the low number was already in use then.
- Tonnes sold per head look 18% too high with the company's count and normal (2% low) with INAC's. That points to a slip at the company, not at INAC.
- No missing plant-month explains it, nor two or three together. Some mixes of plant and class come close, but with so many possible mixes that means nothing.
- It can return: nothing in INAC's data would warn us. It happened once in 31 quarters.

## Lead time
- The weekly report holding data to 26 December was made on 28 December, two days later. This was seen once.
- INAC's monthly file was a year behind on 2 January 2027. A live forecast rests on the weekly report alone.
- That weekly reports showed months by company in earlier years is assumed.
- INAC marks 2026 as preliminary. National totals for 2022 and 2023 have not moved since May 2024, and 2026 has not moved since the company reported. The first weeks after a quarter remain unchecked.
- The company's results releases give only the group's total slaughter (the pages on slaughter and on countries in one release were read, others seen in search results). INAC lists companies and never names Minerva. I found no earlier print of the figure.

## Order of the commits
The rules and the scorer were committed at 20:36, and the first file with counts arrived at 20:39. The frozen file allows the weekly PDF for 2026. "Carrasco is zero" was saved at 20:40, after both files had arrived, and committed at 20:42 with the inputs, before the score. The exact match in all three quarters shows it was right, but that was learned from the score.

## What it is worth
Uruguay brought in 11% of gross revenue over the last four quarters, and 8% of the cattle. Knowing the heads did not help with revenue: 16.7% against 12.9%, and 18.0% against 12.4%. The project lets a printed operating figure count, so "worth building" would be allowed with 12 quarters. It should then always carry the words "reads the answer early, small figure, no help with revenue".

## Access
- **No Uruguayan result uses Google or gsx2json.** Those files feed only the Paraguayan side table. `review.py` opens none of them and gets the same scores.
- The owner's permission names www.inac.uy and www.senacsa.gov.py. It does not name docs.google.com or gsx2json.com, which SENACSA's page uses for its open tables. No refusal was passed, and the closed picture downloads were left alone.
- **Two slips.** gsx2json.com was asked once after a missing robots file (404), without its terms being read; the rule is robots, then all terms. The table addresses at Google were built by the tester, not taken from a link. Google's robots file was read, but no copy was kept, so I cannot confirm that it allows them.
- **Advice:** leave the Paraguayan side table out of anything published until the owner has ruled on those two hosts.

## Leaks and wording
Every version of every tracked file was searched for the company's and INAC's numbers: none found. No personal details. One fact about one plant stands in tracked files without a number: the month after which Carrasco had no cattle. The owner may want it out before a push. The wording is plain.

## What a live version would need
1. The plain sum of the four plants. Nothing fitted.
2. Every weekly report saved as it appears. Its table by month shows only the ten largest companies, but its table by week shows all of them. If Carrasco starts again, only the weekly table would show it.
3. Two readings of the same quarter some weeks apart, to see whether INAC revises.
4. A check of Minerva's plant list each quarter.
5. October to December 2026, due about mid-March 2027, would be the twelfth quarter. The word can then be given.

## Requests and slips of the review
One new request to www.inac.uy (the 2023 yearbook, linked on its page). Three Quartr calls. While reading the PDF as text I saw the rows for October to December 2026; they were not added up, and no forecast was worked out.
