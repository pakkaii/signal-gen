# Review of the Insteel gross margin test (26 December 2026)

**Verdict: agree. Skip.** My own rebuild gives the same forecast, to one decimal, for all 44 quarters. It misses by 2.82 points against 3.02 for "same as last quarter" and wins 14 of 28. No mistake in `results.md` needed fixing.

**What I rebuilt:** `review.py` reads the raw Census files and the SEC figures with its own code, tariff table and price comparison. It takes the rod shares and release dates from the study's tables. Results are in `out_review.txt`.

## The five points

**1. Census files without a country table: neutral.** The rule was written after the margins had been downloaded, so the order alone does not prove it. The numbers do:

| Treatment | Miss | Won |
|---|---|---|
| As in the study | 2.82 | 14 of 28 |
| Month before, no stand-in | 2.88 | 15 of 28 |
| Leaving out the 11 quarters it could touch (last quarter: 3.21) | 3.14 | 8 of 17 |

Only October to December 2015 moves much (20.9% or 15.6%; it was 17.8%). All three are a skip.

**2. Tariff: dates and rates agree with the saved Federal Register texts.** I checked March, June and August 2018, May 2019, and June 2025. The April 2026 text puts 50% on "all aluminum and steel articles", which supports the study's reading for rod. The product list itself is still unread.

| Treatment | Miss | Won |
|---|---|---|
| No tariff | 3.07 | 12 of 28 |
| Half the tariff | 2.79 | 15 of 28 |
| 25% from April 2026 | 3.19 | 14 of 28 |

All are a skip.

**3. The longer delay (2.53, 17 of 28) is described properly.** `results.md` says it was picked after the score, from nine other lengths, and does not count. When the added delay is chosen from earlier quarters only, the answer depends on how that is done:

| Earlier quarters used | At least | Miss | Won |
|---|---|---|---|
| All | 4 | 2.77 | 15 of 28 |
| All | 8 | 2.81 | 14 of 28 |
| Without 2020 to 2023 | 4 | 2.66 | 16 of 28 |
| Without 2020 to 2023 | 8 | 2.71 | 15 of 28 |

The first two are a skip and the last two just reach "caution". The past did point to about one more month early on, so it is worth scoring on new quarters. All of this came after the score and cannot lift the verdict.

**4. No harder simple forecast found.**

| Forecast | Miss |
|---|---|
| **Same as last quarter** | **3.02** |
| Half last quarter, half average of last four | 3.06 |
| Average of last two | 3.32 |
| Average of last four | 3.78 |
| Same quarter a year ago | 5.29 |

The study left out the average of the last four, which the brief asks for. A plain rod price change, with lag and slope taken from earlier quarters, misses by 2.84 on the 25 quarters it can cover. Our formula misses by 2.91 there. So the stock method adds nothing over a simple fit.

**5. Reported margins are right.** I compared 25 quarters (16 of them counted) with six company documents on Quartr: the results of [April 2024](https://web.quartr.com/m/documents/358732), [April 2025](https://web.quartr.com/m/documents/1896018) and [October 2026](https://web.quartr.com/m/documents/3843967), and the annual reports for fiscal [2015](https://web.quartr.com/m/documents/216678), [2016](https://web.quartr.com/m/documents/216677) and [2019](https://web.quartr.com/m/documents/216674). Sales and gross profit all agree, and so do the three rod sentences.

## Other checks

- **Timing:** four Census covers show the dates in the table. The SEC figures were downloaded two seconds after the rules were committed. The first score was committed three seconds after the inputs, so an earlier private run cannot be ruled out. Running the scorer again gives `out_first.txt` exactly.
- **One quarter out:** 24 of 28 times it stays a skip. Without any one of January to March, April to June or July to September 2019, or April to June 2026, it would read "caution". `results.md` only shows the opposite case, where dropping the best quarter removes the gain.
- **Git:** no personal details or private paths, and the Census tables stay local.

## Remaining doubts

1. **The import price may be the wrong price.** In October 2026 the company said domestic rod prices were "well above prices in global markets". By the import shares in the study, most of its rod is domestic.
2. **Long quarters.** July to September 2026 had 14 weeks, which makes the stock look about 7% shorter in the live forecast. The same thing in 2015 moved one forecast by 0.2 points.
3. **Not checked:** the import shares (15% and 27%), the call wording, and the rod sentences of the other nine annual reports.
