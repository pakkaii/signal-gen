# Independent review: Chow Tai Fook, half-year revenue (25 December 2026)

**Verdict I would record: build with caution, close to worth building.** The numbers are right and reproduce exactly. The label "worth building" does not survive our own written rules. My code is `review.py`, its output `out_review.txt`.

## Why caution

1. **It hangs on one half-year.** With the company's own numbers put in, the record is 12 of 16 and 5 of the last 8, exactly on both bars. One win fewer gives 11 of 16 and 4 of 8. The protocol says that if one flipped period fails a bar, "say so and hold at caution". Icelandair, Embraer executive jets and Atlas Honda were held for this. `results.md` mentions the thin margin but does not apply the rule.
2. **The count with company numbers decides.** A company number is a simple forecast "wherever it gives a number", so count A (14 of 16) is only information. Count B is the right reading.
3. **Leaving out two halves helped.** In September 2013 and March 2014 the company printed revenue growth itself, and its number beat ours both times. Counted as losses they give 12 of 18 (67%), which is caution. Leaving them out is defensible, because the shop-sales figure did not exist yet. But the frozen file also says a half with no lead "counts as lost", and does not explain the difference.
4. **Without the two half-seen halves it fails a bar.** The record is 10 of 14, but only 4 of the last 8. `results.md` gives the first number and not the second.

## What I rebuilt

I re-read 31 halves of revenue, the split and the dates, and 54 quarters of growth, from the saved papers. No differences. Growth is always total sales (shop sales, or revenue before mid-2014), never same-store. All forecasts match.

| Main form against | Won | Miss | Last 8 |
|---|---|---|---|
| Average of two years (hardest) | 14 of 16 | 1.46% v 13.44% | 7 |
| **The same, company number where printed** | **12 of 16** | **1.46% v 11.65%** | **5** |
| All 27 halves | 24 of 27 | 2.31% v 17.50% | 6 |
| All 27, company numbers in | 20 of 27 | 2.31% v 13.60% | 5 |
| Year ago x group shop-sales growth | 11 of 16 | 1.46% v 2.34% | 5 |
| Main form with last half's error carried forward | 8 of 16 | 1.46% v 1.50% | 4 |

**Is "year ago x group shop-sales growth" a simple forecast?** I say no. Its only news is the update being tested, so it is a plainer version of the signal, and it was frozen as a side form. If it were a rival, the result would be caution (11 of 16, or 10 of 16 with company numbers). It shows that most of the value is in the update, not in our formula.

## Which halves count

Won with company numbers in:

| Set | Won | Last 8 | Label by the bars alone |
|---|---|---|---|
| As frozen | 12 of 16 | 5 | worth building |
| March 2024 in | 13 of 17 | 5 | worth building |
| September 2013 and March 2014 in | 12 of 18 | 5 | caution |
| All three in | 13 of 19 | 5 | caution |
| Without the two half-seen | 10 of 14 | 4 | caution |

- **March 2024 should be in.** Our rule cuts by the date a period ends, and this one ends in 2024. It does not change the label, and one win fewer in the last 8 still fails.
- **September 2012 and March 2013** have growth for one quarter only. Applied to the whole half, it misses by 8.9% and 6.3%, and loses to "a year ago" both times. Leaving them out is fair.

## Other choices

- **September 2019 was lost by 0.07 points.** Reading "flat" as 0% is fair. The same notice gives growth words by region, which imply a 0.78% miss, and says a loss of HK$800m to 1,000m is about 3% of revenue, which implies 1.6%. We would have beaten either.
- **Currency.** Ten updates do not say how the yuan is treated. Reading the six counted ones the other way changes no win.
- **Seen beforehand.** The frozen file also admits a general memory of yearly revenue since 2019 and of the falls in the year to March 2025. So September 2024 and March 2025 were not fully unseen either.
- **Recent forecasts run high:** seven of the last eight halves, not only the last four.

## Order of work and early news

- Git shows rules and scorer, then inputs, then the first score, then results. The scorer, the rules and `out_first.txt` never changed. Text files with the digits visible were on disk ten minutes before the freeze, so the hiding rests on the tester's word.
- Updates since 2022 print shop-sales growth, not revenue growth. Only October 2024 adds a revenue range.
- I found nothing on revenue in numbers between an update and the results. I did not open the papers on leases, share awards and related-party deals; their titles do not suggest sales.
- In 11 call transcripts (searched by keyword) I found targets for shops, stock and spending, but none for revenue. In June 2025 management spoke of margin "guidance we had provided", which I could not find. Answers to analysts are missing, so spoken revenue guidance cannot be ruled out.

## Fixes needed

1. **Before any push: the growth table is not really local.** `periods.csv` gives back the average group growth exactly in all 19 halves where the company printed it (`F_plain` divided by `S_yearago`). `out_first.txt` and `out_checks.txt` allow similar sums. Either drop those columns, also from the unpushed commits, or stop saying the table stays local.
2. Change the verdict line, and cite the one-flip rule.
3. Add the last 8 (4 of 8) to the sentence about the half-seen halves.
4. "65 updates": 64 are different; October 2024 was filed twice.
5. Add the "about 3% of revenue" sentence of October 2019 to the early news.
6. Say that leaving out March 2024 goes against the date rule.
7. "The stricter of our two counts" is unclear to a beginner. Say "when the company's own number is the one to beat".

No figure rests on a search summary.
