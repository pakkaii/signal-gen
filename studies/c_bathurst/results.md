# Bathurst Resources: export coal sales from New Zealand's customs weights (26 December 2026)

**Independently reviewed on 26 December 2026: skip confirmed (`review.md`).** Corrections by the reviewer are marked.

**Verdict: skip, for the formula fixed beforehand.** It was closer than the hardest simple forecast in 9 of 15 quarters (11 needed for a pass). Its average miss was 17.4% against 17.9%, too small a gain even for "build with caution".

**But a check made after the score found something much better.** One part of the customs data equals Bathurst's own export sales almost to the tonne: **19 of 19 quarters since January 2022, average gap 0.1%.** Eight of those quarters played no part in finding it. We found it after seeing the results, so it cannot change the verdict. It is written down in `next_frozen.json` and counts only from the next report on.

**Question.** Bathurst Resources (ASX: BRL) sells coal abroad from its Stockton mine, held through a 65% joint venture. The coal leaves New Zealand through the port of Lyttelton. Does the customs weight there give the quarter's export sales, in thousand tonnes, before the company reports them?

**Is it plain bookkeeping?** Largely, once the right customs line is used: customs weighs the same ships that the company counts. An investor can still learn the figure early, by about 5 to 10 days (corrected by the reviewer; it said 7 to 10), but not for the December quarter.

## Scores

| Quarters | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (15)** | **17.4%** | **17.9%** | **9** |
| Last 8 | 20.0% | 21.2% | 5 |
| 2019 (4) | 21.2% | 10.2% | 1 |
| 2024 on (11) | 16.1% | 20.7% | 8 |
| All three months in print (10) | 7.7% | 14.2% | 7 |
| Two months only (5) | 36.8% | 25.3% | 2 |

- **Hardest simple forecast:** half the year-ago quarter, half the company's yearly sales forecast less what is sold, shared over the quarters left. It was the best of 56 rivals named beforehand.
- **One win flipped** leaves 8 of 15: still skip.
- **Leaving out one quarter** and picking the rival again gives skip 13 times and caution twice.
- **Best possible verdict was caution anyway.** While reading reports with digits hidden, I saw the number of ships written in words for 7 of the last 8 quarters.
- **Second grade (do our steps earn their place?): skip.** "Year ago x growth in customs weight" missed by 14.4%, better than the main formula.
- **Side target, export revenue:** 24.1% miss, against 20.9% for the average of the last four. No use.

| Other simple forecasts, 15 quarters | Miss | We won |
|---|---|---|
| Half year ago, half last quarter | 18.3% | 6 |
| Yearly forecast less what is sold, shared out | 22.2% | 8 |
| Year ago | 22.4% | 10 |
| Average of the last six | 22.7% | 10 |
| Average of the last four | 23.6% | 10 |
| Last quarter | 24.6% | 8 |
| Average of the last four x usual season | 25.5% | 9 |
| Average of the last four + the cargo named as moved | 26.4% | 10 |
| Average of the last three | 27.2% | 11 |

## Why it failed

1. **Two exporters use the port.** NZ Coal & Carbon (Roa) says on its own site that its coal also goes through Lyttelton. In quarters with one of its ships, the total customs weight was 12% to 35% too high. Our formula took off an average share, but such ships come one at a time.
2. **The third month is often missing.** For 5 of 15 quarters it was not out five days before the report. Four to eight ships make a quarter, so guessing a month costs a lot.

## What the check found (after the score)

Customs files split coal by type. Bathurst's sales match **bituminous coal (code 2701.12) plus the large "Confidential items" rows**. The rest ("other coal", 2701.19) looks like the other exporter.

| Quarters | How many | Average gap to reported sales | Within 1% |
|---|---|---|---|
| Sep 2018 to Dec 2019 | 6 | 11.9% | 3 |
| 2022 and 2023 (not looked at while finding it) | 8 | 0.1% | 8 |
| Mar 2024 to Jun 2025 | 6 | 0.1% | 6 |
| Sep 2025 to Sep 2026 (confidential rows) | 5 | 0.1% | 5 |

If this had been the main formula: 10 of 15 won, 11.4% against 17.9%. With three months in print: 9 of 10, 1.5% against 13.7%. With two months: 0 of 5, 31.3% against 14.1%. So **the finding is useful only when the third month is out in time.**

~~2020 and 2021 were not checked. In 2019 the split did not work well; the reason is unknown.~~

**Correction (reviewer, 26 December 2026):** September 2020 to December 2021 has now been checked (five quarters; June 2021 is not on file): all five within 1 thousand tonnes. That makes 24 of 24 since September 2020. Before that, two pairs of quarters differ by exactly one cargo, which the company counted in the neighbouring quarter. March 2019 stays unexplained.

## The confidential rows

From July 2025 most coal at Lyttelton moved to "Confidential items". Before any tonnage was opened, the rule was: a confidential row at Lyttelton above 5,000 tonnes counts as coal. Before July 2025 the largest was 620 tonnes; after, the large ones weigh 36,700 to 84,200 tonnes, a coal cargo. **This was an inference:** the file does not name the goods and hides their value. The later match with reported sales in five quarters out of five supports it strongly. Nothing in the file separates coal from another bulk good of the same size, if one ever appeared.

## Method

**Forecast = coal weight through Lyttelton x (reported sales / coal weight, over the last four reported quarters).** The third month was used only if it was out five or more days before the report. Otherwise: the first two months + the average of the 12 newest months.

- **Counted:** quarters ended March to December 2019 and March 2024 to September 2026. **December 2018 is left out:** the quarter before it was first printed in the same report, so no simple forecast existed. That leaves 15 of the expected 16; 12 were needed.
- **Yearly forecast as a rival:** in print for 13 of the 15. For March and June 2019 only a production forecast existed.
- One main formula, seven shorter forms; five variants tried later (`checks.py`).

**Order (UTC, 26 December):** rules and scorer 15:31:09 (e9e4f00), inputs 15:35:58 (77645a5), first score 15:36:44 (2604550).

## Timing

| Quarter | Customs, third month | Report | Days | Months used |
|---|---|---|---|---|
| Mar 2019 | 26 Apr 2019 | 17 Apr | -9 | 2 |
| Jun 2019 | 24 Jul 2019 | 24 Jul | 0 | 2 |
| Sep 2019 | 23 Oct 2019 | 30 Oct | 7 | 3 |
| Dec 2019 | 30 Jan 2020 | 30 Jan | 0 | 2 |
| Mar 2024 | 24 Apr 2024 | 29 Apr | 5 | 3 |
| Jun 2024 | 22 Jul 2024 | 31 Jul | 9 | 3 |
| Sep 2024 | 22 Oct 2024 | 30 Oct | 8 | 3 |
| Dec 2024 | 30 Jan 2025 | 28 Jan | -2 | 2 |
| Mar 2025 | 22 Apr 2025 | 30 Apr | 8 | 3 |
| Jun 2025 | 22 Jul 2025 | 29 Jul | 7 | 3 |
| Sep 2025 | 21 Oct 2025 | 28 Oct | 7 | 3 |
| Dec 2025 | 29 Jan 2026 | 30 Jan | 1 | 2 |
| Mar 2026 | 20 Apr 2026 | 30 Apr | 10 | 3 |
| Jun 2026 | 20 Jul 2026 | 30 Jul | 10 | 3 |
| Sep 2026 | 19 Oct 2026 | 29 Oct | 10 | 3 |

- Customs days come from saved Stats NZ release pages. **That the port file came out the same day is assumed, not proven.**
- Report days come from Bathurst's own list. Where Quartr shows an earlier filing day, that is used (June and September 2026; the list gives 6 November for the latter, so the idea's note of 18 days was too long).
- March 2024 is right on the limit. On two months it would be 8 of 15 won, 17.9% against 17.9%.

## Doubts

1. **The good line was found after the results.** The match is too exact for luck, but how early the first print is right was not tested: the files are today's revised version.
2. **Customs classes can change,** as in July 2025.
3. **December quarters stay blind,** because the customs month comes out around the day of the report.
4. **Correction (reviewer, 26 December 2026):** the report of April 2022 does give an outlook for the next quarter; `inputs_notes.json` says no report does. That quarter is not counted, so no score changes.
5. **Webcasts were barely checked.** Two were searched for an outlook on a single quarter; none was found. Two presentations (November 2024, May 2025) are pictures and were not read.

## Next

- **December 2026 quarter:** report due around 29 January 2027 (our guess from past years), customs for December at about the same time. So two months only, and a poor test. A rail line closure in November adds doubt. To beat: about 260 thousand tonnes.
- **March 2027 quarter:** the first good test. Customs around 20 April 2027, report around 30 April (both guessed from this year). Formula and rivals as in `next_frozen.json`. It needs 12 quarters of its own for a verdict. Nothing was scheduled.

## Sources and terms

- **Stats NZ,** overseas merchandise trade by code, country and port, and release pages; licensed CC BY 4.0. Files already on disk (saved 21 November 2026). `signal.csv` is our sum.
- **Bathurst Resources,** bathurst.co.nz: 30 quarterly reports and 18 presentations, from its own list. There is no robots file (404). **No terms of use were found:** the home page, privacy policy and supplier terms were read. The footer has only a copyright line. Tables therefore stay on our computer, and no per-quarter misses are printed. `inputs_sha256.txt` fixes the tables.
- **NZ Coal & Carbon,** nzcoal.com: two pages. Robots allow it; only a privacy policy is linked.
- **Quartr:** filing days, and two webcasts searched by keyword.
- **Seen before the rules were fixed:** no tonnage by me. Ship counts for 11 quarters and several directions, listed in `frozen_choices.json`. The scout had seen December 2018, July to December 2018 and the year to June 2026.

**Slips.** (1) The first score was committed with per-quarter misses, which together with the public customs weights give the company's table away. The file was trimmed, and the old version was taken out of the history before publishing. (2) Inputs and first score were committed 46 seconds apart. (3) Two pages of nzcoal.com were opened after its robots file but before looking for terms.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
