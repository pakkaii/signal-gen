# Independent review: Midland Holdings, home agency revenue

2 January 2027. I did not make this study. Numbers come from `review.py` and `out_review.txt`, written from the frozen rules and not copied from `score.py`.

## Verdict: agree, build with caution, at the bottom of its range

The first score rebuilds exactly: 19 of 25 and 10.2% against 14.5%; 16 of 25 and 10.4% against 15.4%. With a home price index given to the rivals, the lead shrinks to 14 of 25. It is one small step from "skip".

## 1. What counts as the signal

| Reading | Share of the half itself | Share of the average half | Word |
|---|---|---|---|
| **Registry's figures for this half are the signal, totals included** | 19 of 25, 10.2% v 14.5%: worth building | 16 of 25, 10.4% v 15.4%: caution | **caution** |
| Totals free to the rivals, as the tester printed it | 14 of 25, 10.2% v 12.2%: caution | 14 of 25, 10.4% v 11.4%: skip | skip |
| Totals free, with half moves, mixes and the one-month shift | 10 of 25, 10.2% v 7.7%: skip | 10 of 25, 10.4% v 8.3%: skip | skip |

**The first reading fits how the project decided before.**

- **The written rule:** `recheck_passes/lists/older_tests.md`, point 1: a rival that uses the same count uses the signal. The owner's decision in `RULES.md` says a verdict judges the early data, not our exact formula.
- **Okuma:** the total of machine tool orders is the plain version of the signal. It was never a rival.
- **Sands China, CITIC, China Galaxy, HKEX:** a city or market total is itself the signal. The rivals got prices and other companies' reports, not the total.
- **Cross-Harbour:** the uncorrected count of tests is listed as another version, not as a rival.
- **Where the project did the opposite:** in Genesis (Huntly) and Austevoll (Pelagia) the national total was a rival. There the claim was that naming the company's own plants adds something. Midland's forecast names nothing of Midland's. It is a city total throughout.
- **Against this reading:** the task named total deals among the hard rivals, and the brief asks for "the nearest coarser public total". The tester said so in the frozen file and fixed the reading before scoring.

**What it means in use:** the early data earns "caution". Our split of new and used homes does not earn its place. The simplest version would do.

## 2. Harder rivals, without this half's Registry figures

All were written after the score was known. They can lower the word, not raise it.

| Rivals added | Hardest misses by | We win | Word |
|---|---|---|---|
| Smoother averages of 2 to 8 halves, medians, usual season | 14.5% / 15.3% | 17 / 17 | caution |
| Newest Registry month or three months of the half before | 15.6% / 16.1% | 14 / 16 | caution |
| This half's share turnover, weaker strengths | 14.0% / 14.8% | 17 / 18 | caution |
| Home price index, level | 14.0% / 14.5% | 14 / 14 | caution |
| **Home price index, rise within the half, one for one** | **11.8% / 12.4%** | **14 / 14** | **caution** |

- **The price index changes the first grade** from worth building to caution. The word stays.
- **It is close.** With the rise counted 1.5 to 3 times, 3 to 7 of 66 rivals give skip. Those strengths were picked with the results in view. When the strength is learned only from earlier halves, the word is caution from 4, 8 or 10 halves and skip from 6 or 12. I keep caution because the version with no chosen number, on all 25 halves, gives it.
- **Not scored:** profit notices that were out before the forecast day. They give a direction, which could be turned into a rough rival.

## 3. Timing

- **Totals: 7 January and 7 July are safe.** They come out around the 2nd to 5th. Search results show government notices dated 3 January 2025, 3 July 2025, 5 January 2026 and 3 July 2026.
- **The split of new and used homes: not safe.** In the tester's own request log the files with totals were last changed on 3 February and 2 December 2026, the split files on 10 February and 10 December at noon Hong Kong time. The split seems to follow on the 10th. That is two dates, not proof for every year.
- **What follows:** forecast on the 12th. The lead is then 40 to 77 days and the score is unchanged. With only what is out on the 7th: 14 of 25 (11.9%) and 13 of 25 (11.5%), caution on both. Against the price-rise rivals that weaker form is a skip.
- **The sixth month** is July or January, because the window starts one month late. So it is indeed not out. June and December are the fifth month and are used.
- **Is the shift applied throughout?** Yes in our formula, past halves and new half alike. The rivals with Registry figures use calendar halves. I gave them the shifted window too: no change without this half's figures, harder with them (section 1).

## 4. Papers

I read 17 results papers again from the PDF pages. All 34 figures of the home column, this period and the year before, match the held table. They include both papers behind each of the two second halves that move the score most. Input fingerprints, `out_first.txt` and `out_after.txt` reproduce. The freeze was committed before the first file of Registry numbers was requested.

## 5. How firm

- Any one half out: no grade changes. Any two out: the second grade is caution in all 300 cases.
- New homes counted 1.25 to 3 times: always caution.
- **Revenue per dollar from the last three or four halves instead of two: skip on both measures.** The frozen list showed the four-half version, but the text does not mention that it fails.

## 6. Lines to clean before publication

No tracked line, now or in the five commits since 5330922, gives a company or Registry figure by period, a signed miss by period, or a result with one named half left out. These are softer risks:

| Where | What | In commits |
|---|---|---|
| `results.md`, "Three halves missed by 24%"; `out_after.txt`, item 4 "largest three misses" | average over three halves | 170b3bf, 0fc1269 |
| `out_first.txt` and `out_group.txt`, lines 23 and 77, "without 2018" | two named halves left out; the gap to the full line points at them | 14b3f35, 170b3bf |
| The same files, lines 18, 21, 72, 75 | "last 8" less "since 2024" leaves three halves | 14b3f35, 170b3bf |
| `results.md`, "It was 75 to 99% of group revenue"; `out_after.txt`, item 5 | single lowest and highest value, no period named | 170b3bf |
| `results.md`, "the worst by 8 points (growth in the number of new homes in one year)" | one Registry difference, year not named | 170b3bf |
| `frozen_choices.json`, lines 38 and 39 | direction of sales or revenue in named periods, in words | 5330922 |

Commit titles are clean. Groups of exactly five halves ("since 2024") are at the limit. Cleaning only today's files leaves the old versions in history.

## Mistakes corrected in results.md

1. Forecast day too early for the split.
2. "The same release" is not exact, and the skip under the second reading is clearer than printed.
3. "No house price index" as a doubt: now tried.
4. The usual timetable of the 3rd to 5th holds for totals only.

## Requests and terms

- **Five requests.** data.gov.hk answered 404 twice; I did not try it again. www.rvd.gov.hk has no robots file (404). Its notice allows free copying "for personal or internal use" with the source named, not for commercial use. Then one file: private domestic price indices by class, Rating and Valuation Department, Government of the Hong Kong Special Administrative Region. It stays local in `data/review/`, with the log.
- **Four web searches,** no Quartr, nothing from the exchange's sites, no new Registry request.
- **Index months:** the file runs to November 2026, and a few later months showed on my screen. `review.py` drops everything after June 2026. No forecast for July to December 2026 was worked out.
- **The index is today's version.** Small later revisions would favour the rivals.

## Doubts

1. The price-rise rivals leave almost no room above "skip".
2. The release day of the split rests on two dates.
3. Five halves since 2024 are few, and the lead there is small.
