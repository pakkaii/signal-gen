# Independent review: Ichigo Green, monthly solar output

26 December 2026. Own script `review.py`, output `out_review.txt`. Nothing imported from the tester's code.

## Verdict: agree. Build with caution, of little worth to an investor.

- Rebuilt from the PDF files and weather pages: **37 of 53, 2.85% against 6.41%, 4 of the last 8.** Same as the tester; no month differs by more than rounding.
- One win flipped, or any month removed: still caution. One more win would make it "worth building" (38 and 5). It is a near miss, and the frozen bar stands.

## What I checked

**1. Timing**
- The notice came 2 days after the 1st in 18 counted months, 3 to 8 days after in the rest. Correct.
- The weather office shows each day's sunshine the next day. Seen live only for December 2026. That each past month was complete on the 1st cannot be shown.
- Daily sunshine is not on disk, so the exact score with days missing cannot be shown. Two substitutes:

| Missing, set to normal | Miss | Wins of 53 | Last 8 | Verdict |
|---|---|---|---|---|
| Nothing | 2.85 | 37 | 4 | caution |
| Nago only, last 8 to 11 days, **real figures** | 2.93 | 39 | 4 | caution |
| Every station, last day, simulated | 3.00 | 35 to 41 | 4 to 6 | caution or better |
| Last 2 days, simulated | 3.14 | 35 to 41 | 4 to 6 | caution or better |
| Last 3 days, simulated | 3.28 | 34 to 41 | 4 to 6 | caution or better |
| Last 10 days, simulated | 4.18 | 30 to 38 | 3 to 6 | caution or better |

- Ranges cover 90% of 4,000 runs. The simulation takes a share of the month's surprise by the number of missing days. At Nago the real surprise (0.129) matched the rule (0.131).
- So a forecast made about the 28th would keep the verdict and be up to 3 days earlier. Some runs reach "worth building"; looks made after the score cannot raise it.

**2. Stations**
- Stations, normals and weights were in the first commit (14:57 UTC). The output table on disk was made at 14:58. The commits and file times support the order; they cannot prove that nothing was seen.
- No page shows a break line in March 2021, though Yamaguchi's 2012 move is marked. Sunshine in the five years after was 0 to 7% above the five before at all 12 stations, with no single station out of line. I could not match station numbers to the office's list of 656 changed sites.
- Seven swaps, two shorter normals and leaving out each station in turn: 35 to 40 wins, miss 2.8 to 3.5%. Never below caution.

**3. Rivals**
- Eight more without sunshine. The hardest learns its weights from earlier months: 6.39%, ours closer in 37 of 53 and 4 of the last 8. Verdict unchanged.
- Switch-offs are printed only afterwards. A word search of the fund's saved news lists found one plant notice in 2018 to 2026: the Kiryu cable theft, one string of 36, about 0.1% of the fleet. No stop was announced beforehand. Whether grid companies publish switch-offs early was not checked.
- Our two large spring misses in 2026 (6.2% in April, 5.4% in May) were both too high, in months with many switch-off days.

**4. Reported output**
- All 120 notices read again: 120 outputs and 127 plans match. 109 months are printed again in later notices of the same fund year, none changed.
- The same 15 plants and sizes in every month since July 2017. None sold or added.
- **Doubt:** 53 of 119 files carry a server date later than the notice; 44 share one day in October 2020. Nine others were re-saved 1 to 58 days later, four of them counted months (April and July 2024, June and August 2025). A quiet correction inside a file cannot be ruled out.

**5. Private tables**
- Searched every committed file for all 3,657 output and plan values. No table remains.
- Left: the 15 panel sizes typed into `score.py` (a frozen file, so not touched), and two single monthly figures in `out_checks.txt`. The main session may drop them when it rewrites the history. `studies/idea_scout/notes/round8/CHECK_solar.md`, outside this folder, also lists the sizes and a few totals.
- Commit `4a035d3` still holds the plan table. History not touched.

**6. Worth**
- `results.md` says plainly that the figure matters little: rent guarantee, 2 to 8 days, results twice a year after output is known. I added a size: the gain is about 0.3% of a year's output in an average month.

## Corrected in results.md
1. Nago's slide was given as 103% to 96% of plan. Those are the figures for all 15 plants. Nago's own: 105% in 2018, 77% in the year to June 2026.
2. Added: missing-day results, file dates, size of the gain, what is still in committed files.

## Slips
- Tester: about two minutes between commits; an empty first-score file; the plan table in the first commit.
- Mine: five weather pages fetched (Nago, ten-day blocks), 10 seconds apart; rerunning the tester's reader rewrote `data/plans.csv` with identical content (fingerprint checked).
