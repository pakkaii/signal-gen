# Independent review: Toho, cinema revenue from its monthly takings notices

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Worth building.** I agree with the word, but against a harder simple forecast than the test had named.

**Why, in two sentences.** Toho publishes the ticket sales of its cinemas every month, and ticket money makes up most of the cinema revenue it reports about five weeks after the third notice. Using them, our fixed formula missed by 2.3% on average, while the best simple forecast without them missed by 10.0%.

| Reading | Hardest forecast | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| First score, frozen list | yearly outlook on last year's quarter, blended with last quarter and year ago | 2.29 | 11.02 | 33 of 38 | 7 | worth building |
| **Grade A, the verdict** | **yearly outlook x usual share of the quarter, three years** | **2.29** | **10.01** | **32 of 38** | **6** | **worth building** |
| Grade B, beside it | last quarter's revenue x change in takings | 2.29 | 1.65 | 17 of 38 | 3 | skip: our extra steps do not earn their place |

**How much is bookkeeping: most of it.** Growth in takings explains 98% of the ups and downs of revenue on the year. What is left to forecast is revenue per yen of takings. It lay between 1.20 and 1.45 and usually moved 1.3% from one quarter to the next, while revenue itself moved 23%.

**Which form to use live:** last quarter's revenue x the change in takings since then. It missed by 1.65% (worst 5.7%) and won 34 of 38 and all of the last 8 against the hardest forecast. This was found after the score, so it does not support the verdict. Outside March 2024 to February 2025 the two forms are equal (1.54% each). Its advantage is that it recovers one quarter after a change in the cinema group.

## Rebuilt

- **Main score:** the same as `out_first.txt`: 33 of 38, 2.29 against 11.02, last eight 7. Running the study's own `score.py` again also gives an identical output. I did not rebuild four weak forecasts (screens, films distributed twice, last six quarters with price).
- **Notices:** all 169 read again with my own patterns. One difference, below. **Read by eye against the table, 18 months:** December 2012; April, May, June, November and December 2013; April and November 2014; March, May and June 2015; June 2016; March 2017; October 2019; February 2020; June 2024; July 2025; August 2026.
- **Revenue:** all 70 running totals read again, no difference. **Read by eye in the papers, 24 of them:** years to February 2012 to 2014, 2016, 2017, 2020, and 2023 to 2027. Subtractions are right, always within one year and from first prints.
- **Outlook:** all 32 yearly outlooks for the cinema line agree with the papers.

## Mistakes found

1. **October 2026 takings.** The correction of 17 November prints the old and the new figure. The study's reader took the old one, so its table holds the wrong value under both dates. No scored quarter uses it. The live forecast would start 1.3% too high.
2. **December 2012 to May 2013:** the table holds TOHO Cinemas alone, not the group's total printed below it (0.8% to 1.2% larger). The fixed formula is unchanged to two decimals. The last-quarter form would improve from 1.65 to 1.61.
3. **"Only with every digit hidden" was not exact.** The frozen file itself says ticket prices and seat numbers were seen in the October 2026 slides.
4. **The weak year has two possible causes, not one.** Toho also sold its stake in OS (18 screens) in the winter of 2023-24. OS had been in the notices as an associated company. The notices stopped naming their member companies in 2020, so I cannot see how the change was treated.
5. **A thin spot the draft did not mention.** "Average of the last four quarters x season x ticket price" missed by 11.07, just behind the hardest at 11.02. Had it come first, the word would have been caution, because we won only 4 of the last 8 against it. The harder forecast found here removes that near tie.

I corrected `results.md` for all five. Frozen files, the first output and the local tables are untouched.

## Is it circular?

**No, but it is close to bookkeeping.** No notice mentions operating revenue, and no quarter's revenue is printed in one. The two early outlook notices of 2014 and 2016 praise the cinemas but give no figure for them.

The two are not on the same basis:

- Takings include consumption tax and leave out shops, food and advertising. Revenue is without tax and includes them.
- For joint cinemas, only Toho's share is in the takings (the notices say so).
- From June 2015 the takings include two associated companies, Tokyo Rakutenchi and OS, whose sales are not in Toho's revenue. That added about 8%.

## Order of work

- **Shown by git:** rules and scorer 07d94d0 (22:59:57 local time), inputs deba7e1 (23:38:39), first score f00e289 (23:38:43). The scorer, the frozen file and the hiding script have not changed since the first commit. The fingerprints fit today's files.
- **Shown by the request log:** 13 results papers and 4 slide decks were on disk two to seven minutes before the freeze. All other papers came after it.
- **Not shown:** that nobody read those 17 files. The hiding script works on digits, but leaves "up", "down" and minus signs readable, as well as the length of each number. No log of its use exists.
- **Not shown:** that the score was first run after the inputs were fixed. Four seconds do not prove it. The page reader was committed only with the inputs, so it could have been adjusted while looking. My own reader gives the same revenue, and the formula has no fitted number, so I see little room for harm.

## Forecasts without the takings

My list (`review_candidates.md`, ef6b886) was committed before I scored it. I had read the draft's results by then, so the choice was not blind.

- **Hardest:** newest yearly outlook x average share of this quarter over three years, 10.01. It is a plain reading of the outlook that a sensible person would name first, and it was missing. With two years instead of three: 11.05.
- **Average or middle of all the named forecasts:** 10.26 and 10.32.
- **Outlook of the whole group, half-year outlooks, early notices:** 11.3 to 13.6.
- **Same quarter before the pandemic:** 13.3 alone, 13.1 averaged with last year.
- **Toho's outlook for its film distribution** (how strong its own releases look): 12.9 to 14.9.
- **National box office returning to its average:** 13.4, but the papers print it only to 2022.
- **All 61 forecasts scored:** worth building against 59, caution against 2. Fewest wins: 29 of 38.
- **Not scored:** a real release calendar. No dated one is on file. The frozen list already has the actual takings of Toho's own films, which is more than a calendar could tell, and that missed by 14.6 at best.

## Timing

Every counted quarter had its three notices out 30 to 40 days before the results, and at least 25 days before the cut-off. Results dates agree with the date on page 1 of each paper. Three notices carry a date one or two days earlier than Toho's news list; the study uses the later one, which is the careful choice.

## Robustness

The hardest forecast is chosen again each time, except in the last three rows.

| Quarters | Won | Ours against hardest | Last 8 | Word |
|---|---|---|---|---|
| No own or year-ago month in 2020 to 2023 | 31 of 34 | 1.54 / 10.39 | 8 | worth building |
| With the two straddling quarters | 33 of 40 | 2.31 / 9.80 | 6 | worth building |
| Every quarter, pandemic included | 44 of 55 | 2.77 / 24.35 | 7 | worth building |
| 2013 to 2019 | 25 of 28 | 1.35 / 9.19 | 8 | worth building |
| Since March 2024 | 7 of 10 | 4.95 / 9.38 | - | too few |
| Without our two best quarters | 30 of 36 | 2.35 / 8.87 | 5 | worth building, at the limit |
| One win flipped | 31 of 38 | 2.29 / 10.01 | 5 | worth building, at the limit |
| Against the best pair of forecasts, picked with hindsight | 29 of 38 | 2.29 / 9.86 | 5 | worth building, at the limit |

- **The strict count is the same as leaving out the year after the purchase.** All three lost quarters of that year, and the one won, have year-ago months in 2023. The verdict holds without them and with them.
- **Any one quarter left out:** always worth building.
- **The soft point is the last eight.** We lost two of them, September to November 2024 and December 2024 to February 2025. They leave the window as new quarters come in.

## Next live forecast

September to November 2026, results on 14 January 2027. Use the corrected October takings. Toho bought OS Cine Brothers in October (two Kobe cinemas with 18 screens, and a joint cinema becomes wholly its own). The takings already include it, but I could not find from which date its revenue is booked. This is the same kind of change that cost our formula 7% to 11% in 2024.

## Could not be confirmed

- What was seen before the freeze, and when the score was first run.
- How much of the weak year comes from Rakutenchi or OS. Toho's papers mention Rakutenchi's contribution only under property.
- The ticket prices used in some simple forecasts (from the tester's memory).
- That every PDF on Toho's site is the file first published. The copies carry 2026 file dates, but the dates on the pages are the original ones and none is marked as a correction. Toho corrected three of these papers later: August 2013 (twice), May 2015 and August 2025. I did not see those notices.

## Privacy

No committed file holds takings: I searched all of them for every monthly figure and found only chance matches, inside web addresses and in one unrelated count. The tables are in `data/`, which git ignores.
