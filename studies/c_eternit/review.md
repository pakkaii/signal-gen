# Independent review: Eternit (ETER3), asbestos export tonnes

## Verdict

**I agree: build with caution. It is a weak caution.** I rebuilt the score with my own code from the raw customs files and the saved releases. Every main number came out the same.

| Counted quarters | Tester | Review |
|---|---|---|
| Quarters | 27 | 27 |
| Our average miss | 9.06% | 9.06% |
| Hardest simple rival (half last quarter, half a year ago) | 18.16% | 18.16% |
| Ours closer | 17 of 27 | 17 of 27 |
| Ours closer, last eight | 4 | 4 |

A full pass needs 19 wins. Caution needs a miss at least 10% smaller and 14 wins. Ours is 50% smaller with 17 wins.

## The strongest objection: a missing reading of the company's plan

On 12 March 2025 managers said they expected 180,000 tonnes for 2025. The test read this as 45,000 a quarter, or as 180,000 less what was done, spread evenly.

There is another plain reading. 180,000 is 7.9% more than the 166,890 tonnes of 2024, so add 7.9% to each year-ago quarter. All of this was in print by the forecast date.

| 2025, four quarters | Miss | Closer |
|---|---|---|
| Ours | 13.1% | 2 of 4 |
| Year ago plus the planned 7.9% (**added after the score**) | **12.6%** | 2 of 4 |
| 180,000 less what was done, spread like 2024 (added after the score) | 19.6% | 2 of 4 |
| 45,000 a quarter | 21.6% | 2 of 4 |
| 180,000 less what was done, spread evenly | 21.8% | 1 of 4 |

This matters. The test's own frozen rule says that if ours loses to a plan reading on the same quarters, the verdict drops one step. Read strictly, that means **skip**.

I would not apply it, for four reasons:

- The frozen rule lists its readings, and this one is not among them. I found it after seeing the scores.
- It rests on four quarters, two wins each, and half a percentage point.
- The plan is not what wins. The year-ago figure alone does better still on those quarters (12.3%).
- Carried on into 2026, as the test did with the 45,000, it misses by 21.9% against our 14.9%.

In the Yamato Kogyo test a missing plan reading did overturn the verdict. There it covered all 30 quarters. The main session should decide knowingly, because the brief does ask for every reading beforehand.

The 45,000 was a **production** budget, not a sales plan. Also, Quartr's search showed no call text for 2024, May 2025 or August 2025, so other plans may have been missed.

## Other rivals

- I tried 20 simple mixes after the score. The hardest misses by 16.2% on the counted quarters. The fewest wins ours gets against any of them is 16 of 27. Caution holds.
- Mine capacity (300,000 tonnes a year, printed in March 2015) misses by 162%.
- **Since 2024 the lead almost disappears.** Half year ago and half "year ago x latest growth" misses by 13.49%, ours by 13.46%.

## Does it hold when quarters are removed?

| Quarters | Our miss | Hardest rival there | Ours closer | By the bar |
|---|---|---|---|---|
| All 38 | 9.1% | 17.5% | 24 | caution |
| With early 2019 | 10.3% | 20.8% | 18 of 28 | caution |
| Any one quarter left out | | | | caution, 27 of 27 times |
| Any one year left out | | | | caution six times; a pass without 2026 |
| 2024 on | 13.5% | 14.8% | 4 of 11 | too few to judge |
| Last eight | 13.9% | 16.3% | 3 of 8 | too few to judge |

**What the weaker record since 2024 does.** Under the written rules the bar is judged on all counted quarters. The last eight block only a full pass. So the recent record does not turn caution into skip, but it must be stated, and it is. The first 16 quarters carry this result. On the 11 newest alone, the lead is 9% with 4 wins: that would be a skip if 11 quarters were enough to judge.

**What to expect live:** a miss of about 13% to 14%, not 9%.

## Order of work

Sound, as far as the record shows.

- Rules and scorer 16:11:11, inputs 16:13:24, first score 16:13:34 on 26 December.
- The commit called "first score" at 16:13:25 holds an empty file. I ran the frozen scorer on the committed inputs. It crashes before printing anything, as the tester says.
- The fix changed two lines, not one. It touches the start of the quarter list and keeps 2014 out of the "all" table. No counted quarter, formula or rival changes.
- The company's plan was added after the tonnes were typed in and before the score. The rules had announced that search.
- The releases and customs files were on disk before the rules. The tester says the numbers were masked. I cannot prove that either way.

**Leaving out January to March 2019 is fair.** The mine stopped on 11 February 2019, and the reason was written before the score. Counting the quarter helps us: 18 of 28, still caution.

## Reported tonnes

All 53 filled rows of figures.csv match what I found.

- **2015 to 2018:** in all 16 releases the export, home and total figures are in the text, and export plus home gives the total. Home sales are kept out.
- **April 2021 to September 2026:** I read all 22 page pictures. The quarters add up to the printed totals within one tonne.
- **2020 and early 2021:** 18.0, 22.0, 29.3 and 35.1 are printed in thousands with one decimal, and are used as printed.
- **Units:** customs kilos and company tonnes are converted correctly. All 149 customs months match the raw files. The only row from another town is one kilo.
- **First printed:** most files carry a stamp within days of the release date. The file for January to March 2018 was saved again in 2023, so its first printing is not proven.
- April and May 2019 and four other months have no customs row. They count as zero. None is in a counted quarter.

**The July to September 2018 miss.** Customs showed 17,600 tonnes against 25,800 reported. In early 2019 it was the other way round. Over the three quarters to March 2019 the two nearly agree (70,200 and 73,200). Late customs entries are the likely cause. This is my reading, not a proven fact.

## Timing

- The rivals' figures were in print on every forecast date. The late release of 27 April 2018 is handled properly.
- The 8th of the next month is an assumption for old months. It is backed by two recent stamps only.
- **Revised customs figures** cannot be checked against first prints. I shook the numbers instead. With random errors of 5% a quarter our miss is 10.0% and caution always holds. With 10% it holds in 93% of tries, with 15% in 58%. If first prints were always 10% too low, ours would miss by 12.9% and win 16.
- With only two of the three months, times 1.5, the miss is 11.7%.

## Is it worth forecasting?

Yes.

- Exports were 16% to 27% of group revenue in 2015 to 2018 and 25% to 33% since 2024. One counted quarter was just under 15%: October to December 2016, 14.7%.
- Revenue follows tonnes closely. Since 2024 both moved the same way in 10 of 10 quarters. In 2015 to 2018 they did in 12 of 15.
- Price and the exchange rate still matter. Revenue per tonne fell from about R$2,305 in 2024 to R$2,091 in 2026. Tonnes alone do not give the revenue figure.

## Court ruling and live forecast

- The statements match the saved accounts for July to September 2026, page 56. Page 76 adds that one minister suspended the effects "for the moment" and that the mine may work until a further decision on the closing date.
- The arithmetic is right: 34,500 tonnes so far, 44,900 with last December, 51,800 with the average of the two months. Past misses of 12% to 16% make 39,000 to 60,000 a fairer outside range.

## Access and privacy

- **Company site:** 61 logged requests, at least 12 seconds apart, none refused after the missing robots file. The terms contain no ban on scripts.
- **Customs:** the 2014 request is not in the log. The tester says so. The other years are exact copies of the scout's files.
- **Rule broken:** four Quartr calls at once. The tester says so.
- **Private details:** none found in the committed files.
- **Published tables:** customs.csv is committed, as in the earlier Kinross study. The c_vale study records the ministry's terms as Creative Commons BY-ND, which allows sharing with credit and without changes. I did not read those terms again. The releases and accounts stay in data/, which git ignores.
- The saved 2025 accounts are a damaged file of exactly 8 MiB. No score depends on it.

## What I corrected in results.md

Production, not sales; the missing plan reading; the thin call search; "flatters"; two lines changed, not one; the 2018 gap; the wider live range; the segment share; the customs terms; the damaged file. The verdict line is untouched.

## Files

review.py is my code and out_review.txt its output. Section 3 was added after I had seen the scores. This review made four Quartr calls, one at a time, and no other web requests.
