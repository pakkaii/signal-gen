# Independent review: Bolan Castings (26 December 2026)

**I agree: build with caution, but a weak one.** Score confirmed with my own code: 29 of 47, 21.3% against 37.9%; last 8 only 4, 29.4% against 34.0%. As a sales number it is of little use to a newcomer. As a warning that sales are about to drop or jump it may be of some use, but that was only seen afterwards.

Numbers are in `out_review.txt`, made by `review.py`, which shares no code with `score.py`.

## 1. Is the gain carried by a few collapse quarters? Mostly yes

- Four quarters give 77% of the gain: July-September 2011, 2013 and 2025, and October-December 2015.
- Grade after dropping the quarters that help most (hardest rival picked again each time):

| Dropped | Won | Miss | Grade |
|---|---|---|---|
| none | 29 of 47 | 21.3% v 37.9% | caution |
| 4 | 23 of 43 | 19.6% v 23.7% | caution |
| 5 | 22 of 42 | 19.9% v 22.4% | caution, just |
| 6 | 23 of 41 | 20.0% v 21.7% | **skip** |
| 8 | 19 of 39 | 19.9% v 19.2% | **skip** |

- Dropping the quarters that help us is harsh by design. Dropping the rival's six worst still gives caution; its eight worst gives skip.
- With misses capped at 100, 75, 50, 40 or 30% the whole record stays at caution (25 to 27 of 47).
- **Last 8 alone:** the caution rule is met (4 of 8, miss 13% smaller) only against the rival picked on the full record. It fails without July-September 2025, with any cap, or against the rival that was hardest in those 8 (26.8%). Eight quarters are too few for a grade.
- From 2017 to the end of 2024, 16 counted quarters, the count gave nothing: 7 wins, about the same miss.

## 2. Harder rivals without tractors: none changes the grade

| Rival (none was frozen) | Our wins | Its miss |
|---|---|---|
| Geometric mean of last quarter and year ago, per open day | 29 of 47 | 36.3% |
| Middle of the last eight, averages of eight, other smoother forms | 27 to 32 | 36.6% or more |
| Best of 6,105 half-and-half pairs, picked with hindsight | 30 of 47 | 33.7% |
| Hardest rival, shaded down 15% with hindsight | 29 of 47 | 33.8% |
| Rival that did best so far, no hindsight | 30 of 47 | 39.9% |
| Sales-tax dates, effect learned from earlier changes | 26 of 47 | 36.0% |
| Sales-tax dates, effect fitted with hindsight | 26 of 47 | 31.4% |

Tax dates come from Bolan's own reviews: rises in March 2011, January 2013 and January 2014; cuts in early 2012, July 2014 and July 2016. Later changes are not in those reviews and were not tried. Against the tax rivals we win 26 of 47, close to the 50% floor.

The shut-day step can hurt the rival. In July-September 2025 it turned an 11% miss into 109%. It still helps the rival over the whole record (37.9% with it, 42.2% without).

## 3. Inputs

- **PDFs opened again, 13:** 2010Q3, 2011Q3, 2012Q1, 2013Q3, 2014Q1, 2015Q4, 2016Q4, 2024Q4, 2025Q1, 2025Q2, 2025Q3, 2026Q2, 2026Q3 (quarter of the calendar year). All figures match. Dates match, except 2010Q3, whose misprint is stated in results.md.
- By script, 76 of 77 figures were found in their own file and 72 of 73 again a year later. The two exceptions (2007Q3 and 2008Q1) are rounding, and neither is scored.
- **Mistake found:** July 2008's count was read as the year's total, 29,785 instead of 1,597. It touches only forecasts for October 2008 to September 2009, which are not scored. It did spoil one sentence (see section 6). The Millat study is not affected.
- In every other year the 12 months read add up to the workbook's own total.

## 4. Timing

- Commits were in the right order. Rules and figures are 51 seconds apart, as results.md admits, so the order rests on the tester's word that amounts were masked.
- Every figure used was authorised before its forecast date. Shut days had all ended or been announced by then.
- The day the count appears is known for one month only. From the 10th to the 20th the whole record stays at caution. From the 17th the last 8 fail the rule.

## 5. Stops known only from search summaries

Not acceptable as evidence: nobody opened a source. Acceptable as a gift to the rival. Without them (and without the two part-stops dated that way) it is 30 of 47, 21.3% against 38.7%. Same grade. With no stops at all: 32 of 47, 42.2%.

## 6. Changed in results.md

1. Sales per tractor ran from Rs 35,000 (not 11,000) to 154,000 and moved by 28% (not a third) a quarter. This came from the July 2008 slip.
2. "Does one odd quarter decide it? No" now says that a few do, and that six dropped quarters give skip.
3. Added: how useful it is, and that search summaries are not evidence.

Not changed, but wrong: the last line of `checks_output.txt` ("last 8, hardest picked on the last 8", 28.7%) was run with three stops already removed. With the frozen stops it is 26.8%.

## 7. Of any use?

- **As a number, no.** 23 of 47 forecasts missed by over 20%, 10 by over 30%. In a normal quarter last year's and last quarter's sales do as well.
- **As a warning, perhaps.** When Millat's output was more than 25% below its last-four average, Bolan's sales were below theirs in 14 of 15 quarters. When it was 25% above, 8 of 8. Over all 47 it picked the right side 40 times; the best forecast without the count, 31. I worked this out after seeing the scores, so it cannot raise the verdict.
- Bolan is tiny, and the count is the one already used for Millat.

## Doubts left

First prints of the count are not kept. Seven of the last eight figures had been seen by scouts. Only future quarters can settle it: October to December 2026 is next.
