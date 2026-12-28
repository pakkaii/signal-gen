# Review of the DPM Metals test (28 December 2026)

By an independent reviewer who did not make the study. Own code: `review.py`, printed to `out_review.txt`.

## Verdict: build with caution

The first score, "worth building", is correctly worked out under the rules fixed beforehand. **I disagree with it as the final word.** Its judge was the best of the forecasts named before the score. The rules (`studies/recheck_passes/RULES.md`) ask for the hardest forecast that does not use the notice, with every free step. Harder ones exist and all of the hardest give "caution".

| Judge (none uses this quarter's notice) | Won | Last 8 | Ours / rival | Word |
|---|---|---|---|---|
| Hardest named: half plan, half average of last 6 | 17 of 22 | 6 | 5.7% / 12.9% | worth building |
| Next named: half plan, half average of last 3 | 15 of 22 | 6 | 5.7% / 12.9% | caution |
| Tester's hardest added one | 17 of 22 | 5 | 5.7% / 11.4% | caution |
| My hardest: two thirds plan, one third average metal of last 6, last quarter's share | 15 of 22 | 5 | 5.7% / 10.9% | caution |
| Half plan, half average metal of last 6 plus metal made but not sold last quarter | 13 of 22 | 5 | 5.7% / 10.4% | caution |

On the other measure (share of the average quarter) the same five give 4.7% against 9.9%, 10.5%, 9.0%, 8.6% and 8.1%, with the same words.

I tried 371 forecasts, plus 12 with unsold metal. Of the 371, 201 give "worth building" and 170 "caution"; none gives "skip". With the hardest of all 371 as judge, leaving out any one quarter still gives "caution". The gain in size is solid: our miss is about half that of the hardest rival. The number of wins is not good enough.

The shorter form (last quarter's share) also gets "caution" against the hardest rivals: 16 of 22, 4.8% against 10.9%.

## What was rebuilt

- All 22 counted quarters: forecasts and figures equal, both measures equal.
- **Documents:** 19 revenue figures looked up in the reports, all correct, the ones for Vares, Ada Tepe and the third quarter of 2026 among them. Metal sold compared with the notices, all correct. The results day equals the day printed in the report in 22 of 22.
- **Yearly plan for metal sold:** compared with the reports and notices of 2017 to 2019 and 2024 to 2026; no difference found.

## Changes after the freeze

- **Plan dates:** touch one counted quarter (second of 2019) and only help the rivals. No effect on the word.
- **Vares:** touches five counted quarters, third of 2025 to third of 2026. The frozen rule could not work as written, because the notice for the fourth quarter of 2025 prints no metal sold by Vares. The change was reasonable, and disclosed. It was not neutral: **the untouched frozen rule gives "caution"** (14 of 22, last 8: 4, 7.3% against 11.0% on the average quarter). So does leaving those five quarters out. results.md did not say this; a line is added.

## Prices

- The World Bank files of November and December 2026 agree in all 235 quarter averages since 2015. No older file is on disk, so older revisions cannot be tested directly.
- As a stand-in, the gold price each report printed at the time was compared in 13 quarters: middle gap 0.03%, largest 0.08%. Revisions do not matter for gold. Copper was not checked this way.
- Notices came on day 7 to 13 of the month. The World Bank normally prints in the first days of the month; the exact days were not checked.

## Matching

- **Ada Tepe 2019:** the 424 ounces sold before formal opening were booked against the mine's cost. The report says so. Leaving them out is right.
- **Prepaid gold:** delivered November 2019 to January 2021, not from 2016. In the only counted quarter it touches (fourth of 2019) it was booked at about 8% under the market price, on about a seventh of revenue. That is about 1% of the figure.
- **Copper hedges of 2017 to 2019** are inside revenue only in part. The usual share carries them.

## Mistakes found

1. results.md said the notice comes "8 to 13 days" after the quarter. It is 7 to 13 (7 October 2024, 7 April 2025). Corrected.
2. The frozen file gives the 8th as the earliest notice day. Same slip, no effect. Not altered.
3. The share of 57% to 63% of group revenue in 2017 to 2019 is by year. Single quarters range wider (70% in the first quarter of 2017). Line added.

4. The local table of metal counts holds one misread number: silver PRODUCED by Vares in the third quarter of 2026 (the 1 of Ada Tepe was read as a thousand). No score uses it: the metal sold is right. The local table is left as fingerprinted; correct it before any forecast that uses metal produced.

## Private-use material

- No table of metal sold or revenue by quarter is in any committed file.
- **To clean from history:** only `studies/c_dpm_metals/requests_log.csv` as it stands in commit `08d20c4` (17 links with release titles, lines 34 to 50, in the address and in the saved-file name). Commits after it up to the one before `40fade6` carry the same copy. From `40fade6` on the file is clean.
- **Not yet committed, needs cleaning first:** `studies/idea_scout/requests_log.csv` in the working folder has new lines of 28 December with two DPM release titles in links.

## Remaining doubts

- Wins since 2024 are 6 of 11 against the hardest rival of that period, and "skip" in 2020 to 2023.
- Most of the sum is bookkeeping, as results.md says.

No web request and no Quartr call was made for this review.
