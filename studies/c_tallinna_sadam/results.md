# Tallinna Sadam: passenger harbour revenue from the port's own early counts (26 December 2026)

**Independently reviewed on 26 December 2026: the reviewer agrees (`review.md`).** Corrections are marked.

**Verdict: build with caution.** The fixed formula was closer than the hardest simple forecast in 9 of 15 quarters (11 were needed for a pass). Its average miss was 2.2% against 3.3%. It called the right side of the year-ago figure 13 times out of 15.

**Question.** Tallinna Sadam runs the port of Tallinn. About a week after each quarter it prints how many passengers and ships came. Do those counts give the quarter's revenue of its Passenger harbours segment (about a third of the group) before the report?

**Short answer: they help, about a month early.** This is not plain bookkeeping. The counts are early; prices, ship sizes, rents and electricity are not, and we carry those over from the past. Ship calls do most of the work. Passenger numbers alone are no better than a simple forecast.

## Scores

| Quarters | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (15)** | **2.18%** | **3.26%** | **9** |
| Last 8 | 1.59% | 2.69% | 6 |
| 2019 (4) | 1.31% | 3.51% | 2 |
| 2024 on (11) | 2.50% | 3.16% | 7 |
| Without the three partly seen quarters (12) | 2.35% | 2.72% (corrected: rival picked again; the fee rival has 2.78%) | 7 |

- **Hardest named beforehand:** the year-ago quarter x the change in the port's published fees. It was the best of 42, picked with hindsight.
- **One flipped win** leaves 8 of 15, still caution.
- **Leaving out one quarter** and picking the rival again gives caution 14 times out of 15. Without Q3 2024 it drops to skip (6 of 14).
- **When ferry fees rose** (corrected 26 December 2026 after review; the draft called this an open guess). We know +4.1% between April 2024 and mid 2026, and assumed two equal steps. The company's Q1 2022 report supports that: from 2025 these fees may follow consumer prices "to the extent of 2%". Fees per passenger also rose in two steps, about 2% from Q2 2025 and about 2.6% more from Q2 2026. The 2025 price list itself was not found. Had it all come in April 2025, we would win only 7 of 15, a skip.
- **Correction, two flipped wins** leave 7 of 15, a skip.

**Other simple forecasts, 15 quarters:**

| Simple forecast | Miss | We won |
|---|---|---|
| Half year ago x latest growth, half average of two years | 3.36% | 10 |
| Half average of the last four with season, half year ago x fees | 3.40% | 7 |
| Average of the last three, with season | 3.56% | 10 |
| Year ago | 3.80% | 9 |
| Average of the last four, with season | 3.89% | 8 |
| Average of the last six, with season | 4.15% | 13 |
| Average of two years | 4.95% | 12 |
| Year ago x latest growth (= last quarter x usual season) | 4.98% | 13 |
| Plain averages of the last three, four, six | 20% to 26% | 15 each |

"With season" means the year-ago quarter x the growth of those quarters together. Five more mixes tried afterwards missed by 3.1% to 3.7%, and we won 9 or 10.

## Do our extra steps earn their place? (second grade: skip)

| Form | Miss | Won against the hardest simple forecast |
|---|---|---|
| **Main** | 2.18% | 9 |
| Counts x published fees (side version, named beforehand) | 1.79% | 11 |
| Ship calls only, with the last step | 2.36% | 11 |
| Main with half of the last step | 2.25% | 9 |
| Main without the last step | 2.55% | 8 |
| Year ago x growth in passengers | 3.48% | 6 |

- The main formula beat the "ship calls only" form in 9 of 15, by too little to matter.
- **Two other forms won 11 each.** They do not change the verdict, which was tied to the main formula. Correction: the draft said they "would have passed". By the frozen rule they would be held at caution too, because one flipped win leaves 10 of 15, under 70%.

## Method

**Forecast = (year-ago vessel dues x growth in ship calls + year-ago passenger fees x growth in passengers + other lines unchanged) x leftover growth of the last quarter.** Leftover growth is last quarter's revenue divided by the same sum for that quarter. It carries fee rises and bigger ships forward.

- **Vessel dues** are charged per call on the ship's size: 48% to 59% of the segment. **Passenger fees:** 26% to 36%.
- **One cruise call counts as eight ferry calls.** This comes from the price lists plus our own estimate of ship sizes and discounts. With weights from 4 to 10 the main form wins 9 to 11 with a miss of 2.0% to 2.3%. With 1, 12 or 16 it wins 7 or 8.
- **The danger named beforehand** was that dues are booked on the yearly volume. The accounts say the average yearly rate and the expected number of calls set the price of each call. So calls still count in their own quarter, and dues did follow calls (correlation 0.75). Fees followed passengers (0.92).
- **Figure:** first print, from the segment note, year to date less the report before. All 15 single quarters were also found printed in the reports. No past quarter was restated a year later.
- One main version, three side versions. Later looks are in `checks.py`.

**Order (UTC, 26 December):** rules and scorer 15:11:05 (ddca562), inputs 15:11:37 (1a4a6c6), first score, unchanged, 15:13:11 (625bd68).

## Which quarters count

The idea had 18. **Q2 to Q4 2018 fall out:** the 2017 reports did not show segments, so the year-ago quarters were first printed in the very reports to be forecast. That leaves 15, or 12 without Q1 2019, Q1 2025 and Q3 2026, which were partly seen.

Added after review: with those three put back, using year-ago figures that were not yet in print, the count is 10 of 18 and the miss 2.65% against 2.90%. That would be a skip. It is not a fair test, but it shows how thin the result is.

## Timing

Forecast day = the day stamped inside the counts file + 4 days. Results day = time stamp of the report at the Nasdaq Baltic exchange. **Middle lead 30 days, shortest 28.** From Q4 2019 the company's web server also shows the counts file saved before our forecast day. For Q1 to Q3 2019 only the stamp inside the file exists, because the site was moved in December 2019.

| Quarter | Forecast day | Results | Days | Our miss | Hardest rival | Year ago |
|---|---|---|---|---|---|---|
[15 lines left out: they show, or give away, a company's own figures period by period. The full file stays on our computer.]

## Doubts

1. **Only 15 quarters,** and the segment is steady: a plain "same as a year ago" misses by 3.8%.
2. **The last step can carry noise.** In 2024 one bad quarter fed the next: +6.5%, then -5.7%.
3. **Fee lists are incomplete** (corrected). Those of April 2024, April 2026, July 2026 and January 2027 were found. For 2024, "no change" is right for ferries: their fees could not be indexed before 2025. For 2019 the reports say passenger fees fell in step with passengers. Cruise and cargo fee changes in 2019 and 2024 are unknown. With cruise dues up 5% or 10% in both years we would win 10 or 8, still caution.
4. **Ship sizes are not printed,** and calls include ferries at Muuga, which belong to the cargo segment.
5. **Analyst forecasts were not compared.** No company outlook for revenue was found.

## Next

**Q4 2026.** Counts are due about 8 to 12 January 2027. Results are planned for 26 February 2027 (exchange calendar). To beat: about EUR 9.1m (year ago), EUR 9.3m (x fees), EUR 9.9m (x latest growth). Our last step is x1.059. The main formula decides. "Counts x published fees" and "ship calls only" are written down beside it. They were picked out after 15 results had been seen, so only quarters reported after today count for them, and at least 12 are needed before either gets its own verdict. Nothing was scheduled.

## Sources and terms

- **AS Tallinna Sadam,** ts.ee: interim reports, quarterly key figures, price lists, 2018 prospectus. The robots file bars nothing. No terms of use were found, only a privacy policy.
- **Nasdaq Baltic:** list of reports and their time stamps. Terms allow one copy "for personal and non-commercial use only"; the owner ruled this is private use. No reports were copied from it for this test.
- Tables stay on our computer; `inputs_sha256.txt` fixes them. Quartr was not used.
- **Seen before the rules were fixed:** sentences saying that the segment's revenue or dues rose in 2025 and 2026, without sizes, and a few segment figures for 2015 to early 2018 from the prospectus.
- **Rule slip:** the rules and the inputs were committed 32 seconds apart, inside the same minute. Only the order of the commits proves which came first. The April 2024 price list was found through a web search.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
