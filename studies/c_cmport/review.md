# Independent review: China Merchants Port, half-year ports revenue (25 December 2026)

**Verdict I would sign: build with caution, at the weak end.** I agree with the label, but the headline should be 10 of 13, not 15 of 21. Since 2024 the forecast has shown no edge. Code: `review.py`; output: `out_review.txt`.

## What matches

- **Revenue:** I re-read all 33 halves, five figures each, plus the Brazil figures and release dates, from the saved papers. No differences. Second halves are full year less first half, both first printed.
- **Volumes:** my own reader of the saved files gives the same forecasts and rivals to within HK$0.1m, in all 29 halves. A separate check of 310 terminal figures (ten series, every June and December file) found no difference.
- **Terminals:** the ones counted match the lists of subsidiaries in the annual reports, and the years they joined and left.
- **Every score** in `results.md` that I rebuilt (record, misses, last 8, eras, parent) agrees.

## Problems, by importance

### 1. Six counted halves use files made after the results

`results.md` says the 2012 to 2015 files "carry only the date they moved". They also carry a creation date inside each PDF:

| Half | File made | Results |
|---|---|---|
| 2012 January to June | 15 May 2013 | 30 August 2012 |
| 2012 July to December | 15 May 2013 | 27 March 2013 |
| 2013 January to June | 27 March 2014 | 29 August 2013 |
| 2014 January to June | 16 February 2015 | 28 August 2014 |
| 2014 July to December | 31 July 2015 | 31 March 2015 |
| 2015 January to June | 11 February 2016 | 31 August 2015 |

An earlier version probably existed, but we do not have it. The other two files (December 2013 and December 2015) were made 4 and 24 days before the results, with no proof of when they were posted. Our rule counts only forecasts whose inputs were in print, so **the 13 dated halves are the record.**

| Halves counted | Won | Miss, ours v rival | Last 8 | One win fewer |
|---|---|---|---|---|
| All 21 | 15 (71%) | 2.6% v 5.8% | 6 | 67%, fails |
| Without the six above | 12 of 15 (80%) | 2.9% v 7.1% | 6 | 73%, holds |
| **13 with a dated upload** | **10 (77%)** | **3.1% v 7.3%** | **6** | **69%, fails** |
| Also without June 2024 and December 2025 | 9 of 11 | 3.4% v 8.2% | 7 | too few halves |

June 2024 and December 2025 may count: the replacements were public before the results. But their lead is **4 days, not 49 and 46**. The lead then runs from 4 to 45 days, middle 15 for June and 43 for December.

### 2. No edge since 2024

It won 3 of 5, with a miss of 3.4% against 3.2%. Two of those wins were by under 0.5 points. "Short answer: yes" is too strong. The hardest rival uses the same monthly file (its headline total), so the terminal detail has added nothing lately.

### 3. The parent has been the better guide since 2020

| Average miss | Ours | Headline total | Parent, on last half | Parent, on year ago |
|---|---|---|---|---|
| Counted from 2019 (7) | 2.8% | 3.4% | 5.0% (we won 5) | 12.7% (we won 3) |
| 2024 on (5) | 3.4% | 3.2% | 3.4% (we won 3) | 3.2% (we won 1) |
| **All from 2020 (13)** | **6.0%** | **5.7%** | **3.2% (we won 4)** | **4.1% (we won 3)** |

- **Built fairly?** Yes. The quarters are in the parent's papers, and like-for-like year-ago figures are used.
- **Hardest rival under the frozen rule?** No: neither beats the headline total on the seven halves. That rests on 2019, when the parent took in another port. Since 2024 "parent, on year ago" and the headline total tie at 3.16%.
- **If the parent were used from 2019 anyway:** 15 of 21 on last half, 13 of 21 on year ago. Still caution.
- **The replaced quarter matters.** If the missing October to December sales were 7% below the quarter before, the 2024-on miss of "parent, on last half" would be 2.8%; if 7% above, 5.2%.

### 4. The bulk weight sits on the edge

At 8 or 9 tonnes a container the record is 14 of 21, which fails the bar. From 10 to 25 it is 15 or 16. `results.md` shows only 5, 15 and 20. The miss hardly moves (2.5% to 2.7%).

Other changes: base a year ago 12 of 21; no currency step 13; Brazil never apart 14; new terminals ignored in their first half 15. Three wins and one loss were by under 0.5 points.

### 5. Smaller errors

- **Replaced files.** `results.md` says three were replaced. Five June or December files since 2016 were: December 2016, December 2017, June 2022, June 2024, December 2025.
- **`timing.csv` and the frozen file say the first upload was used for December 2016 and 2017.** The code reads the March 2018 replacements. The effect is under HK$0.1m.
- **Chiwan.** A note in the files says part of its containers leave the Shenzhen total from June 2018. The frozen file says they all stay, so the rule takes off too much. With my estimate of the right share: 15 of 21, 2.8%.

## Order of work

- Git shows rules and scorer, figures, score, then results. The frozen files never changed.
- **It does not prove the figures were unseen.** All four commits came within 3 minutes 11 seconds, and the figures 1 minute 51 seconds after the rules. Text with the digits visible was on disk from 17:31, 32 minutes earlier. Our brief asks for no such burst, and `results.md` does not mention it.
- **I see no sign of tuning.** Bulk weights of 15 to 25 would have scored the same or better, and ignoring new terminals slightly better. Last half as the base follows our written rule. The original year-ago idea fails the 70% bar (12 of 21), but would also be caution.

## Sources

- **China Merchants Port:** the copyright line is quoted correctly and is not a ban. No terminal volumes are in the committed files. `periods.csv` does give back the growth of the headline total.
- **Internet Archive:** no robots file, at least 10 seconds between requests. It answered 503 (busy) twice; the second time another query went out 41 seconds later. That is not a way round a refusal, but it was quick. Its terms were not read, and `results.md` does not say so. I tried: the page needs JavaScript, so they are **still unread**.
- **Not listed:** two pages read on the parent's site, and robots files tried at two Chinese filing sites (one missing, one timed out). The European Central Bank file was already in the project.
- No user names, local paths or emails found.

My three requests to archive.org are added to `requests_log.csv`.

## Exact fixes needed in results.md

1. **Verdict:** "Build with caution (reviewed). On the 13 halves with proven dates it won 10, with a miss of 3.1% against 7.3%. One win fewer would fail the 70% bar. Since 2024 it has been no better than the best simple forecasts."
2. **Short answer:** "Over the long run yes, to within about 3%. Since 2024 it has had no edge."
3. **Table:** put the 13 dated halves first, in bold; call the 21 "including eight halves without proven dates".
4. **Timing, "Not proven":** "Six of the eight files were made after the results (date inside the PDF), so they are later versions. The other two have no proven upload date."
5. **Timing, replaced files:** "Five files were replaced later." For June 2024 and December 2025: "the lead of the files we used is 4 days."
6. **Parent:** add the row "All from 2020 (13): ours 6.0%, parent on last half 3.2% (we won 4), parent on year ago 4.1% (we won 3)".
7. **Bulk doubt:** "At 8 or 9 tonnes a container it wins 14 of 21 and fails the bar."
8. **Hardest simple forecast:** explain that "headline total" also counts ports where the company only owns a stake, and comes from the same monthly file.
9. **Add:** "Rules, figures, score and results were committed within about three minutes, so git cannot prove the figures were unseen."
10. **Sources:** "The Internet Archive's terms were not read." Name the parent's site.
11. **`timing.csv`:** correct the December 2016 and December 2017 rows.

**As a newcomer:** the first 300 words are plain. Only "headline container total" and the too-confident short answer need work.
