# Jet2: does the regulator's passenger count forecast winter passengers?

*Independently reviewed on 26 December 2026: verdict agreed (see `review.md`). Changes are marked "Correction".*

## Verdict

**Build with caution.** Our forecast missed Jet2's October-to-March passengers by 5.5% on average. The hardest simple forecast that ignores the regulator missed by 8.4%. Ours was closer in 8 of 12 half-years; 9 were needed for "worth building".

**This is close to bookkeeping.** The regulator counts nearly the same passengers as Jet2 does, so most of the result is plain arithmetic. What an investor gains is time: the count was run 6 to 72 days before the company reported.

Twelve half-years is the bare minimum. One fewer would have meant "too few to judge".

*Correction (review, 26 December 2026):* the project had seen the full-year passenger number for **5 of the last 8** half-years before the rules were fixed. On the 7 half-years not seen we won only 4, and 7 are too few to judge.

*Correction (review):* the regulator's count alone, with no formula, missed by only 4.1% over the 12, less than our 5.5%.

## What was tested

Jet2 is a British holiday airline (called Dart Group until 2020). It reports April to September in November, and the full year to March in June or July.

- **Figure:** passengers flown October to March, which is the full year less the first half.
- **Signal:** the UK Civil Aviation Authority (CAA) publishes each airline's passengers every month.
- **Formula, fixed before scoring:** same half a year ago × growth in the CAA's Jet2 count, October to March. Nothing was fitted.

## Results

Average miss, as a percentage of the reported figure:

| Forecast | 12 counted | Last 8 | All 14 | Our wins (12 / last 8 / all) |
|---|---|---|---|---|
| **Our formula** | **5.5** | **2.0** | **6.1** | |
| Seats on sale and load factor, else first-half growth (hardest) | 8.4 | 7.5 | 34.9 | 8 / 6 / 9 |
| The same without load factor | 8.5 | 7.9 | 35.0 | 9 / 7 / 10 |
| Average of first-half growth and seats with load factor | 9.5 | 8.3 | 22.7 | 8 / 6 / 9 |
| Year ago × seats on sale, latest | 9.8 | 10.4 | 11.8 | 9 / 7 / 11 |
| Year ago × first-half growth | 11.3 | 8.4 | 37.4 | 9 / 7 / 10 |
| Year ago | 13.7 | 14.8 | 15.2 | 10 / 8 / 12 |

"Seats on sale" is Jet2's own announced growth in winter seats. "Load factor" is the share of seats filled. All 32 simple forecasts are in `out_first.txt`. The 34.9 in the "all" column comes from the half to March 2023, after the pandemic.

**Second grade: do our steps beat shorter uses of the same count?** No. The CAA count alone, with no year-ago step, missed by 4.1%; ours won 7 of 12 against it. A live forecast could simply use the count. *Correction (review):* not clearly. In 2024 to 2026 the formula missed by 0.4% and the count alone by 1.7%, always too high.

## Half by half

| Half to March | Reported (m) | Our forecast (m) | Miss | Hardest rival's miss |
|---|---|---|---|---|
[12 lines left out: they show, or give away, a company's own figures period by period. The full file stays on our computer.]

Bold marks the halves the rival won.

- **The early misses are partly the company's rounding.** Up to 2013 the first half was printed as "2.2m" or "3.6m". *Correction (review):* that alone can move the winter figure by 3% to 6%; with the full years, rounded the same way up to 2012, by up to 11%.
- **The way passengers were counted changed too.** The full years to March 2010 and 2011 include charter passengers; the first halves do not. *Correction (review):* a charter difference is shown only for 2011 (3.6m with charter, 3.4m without). The annual reports print 3.1m for 2010 in the same row as the 3.4m, so 2010 may not differ.
- **We do not know why 2018 missed by 9%.** The CAA count grew 45% and Jet2's figure 60%, as two new bases opened. Hired aircraft are one possible reason, since the CAA lists those flights under the airline that flew them. Unverified.
- **In 2025 and 2026 the simple forecast was just as good:** both missed by less than 1%.

## How fragile it is

- **One win flipped (7 of 12):** still caution.
- **Any half removed:** 11 are left, so "too few". Our miss stays smaller each time.
- **A second, more even set of company figures** was written down before the CAA count was added up. It uses the 3.4m scheduled passengers for 2011 and later, finer prints for three others. There we win 9 of 12, miss 4.4% against 8.3%. That reaches the bar for "worth building", but one win flipped would drop it to caution, so our rules would hold it at caution too.
- **October to February growth when the March file is late** (named beforehand): 9 of 12, miss 5.0%. A side version cannot lift the verdict either.
- **Without halves whose figures the project had partly seen** (2016 to 2018, 2025, 2026): 7 left, 4 wins, miss 7.7% against 9.2%. A different simple forecast does better there: 6.4%. Also without 2015: 3 of 6, 8.8% against 7.8%.
- **Without the two halves with a counting break, and the one after:** 9 left, 7 wins, 1.8% against 7.0%.
- **Averaging any two simple forecasts** (checked after the score): the best missed by 8.1%. None left us with fewer than 7 wins.

**Main doubt:** the good record rests on 2013 onwards, and in 2025 and 2026 the company's own statements forecast almost as well.

## When the count was in print

| Half to March | CAA files run by | Results | Days |
|---|---|---|---|
| 2010 | 17 Jun 2010 | 24 Jun 2010 | 7 |
| 2011 | 16 Jun 2011 | 23 Jun 2011 | 7 |
| 2012 | 15 Jun 2012 | 21 Jun 2012 | **6** |
| 2013 | 26 Jun 2013 | 18 Jul 2013 | 22 |
| 2014 | 19 Jun 2014 | 26 Jun 2014 | 7 |
| 2015 | 30 Jun 2015 | 16 Jul 2015 | 16 |
| 2016 | 3 May 2016 | 14 Jul 2016 | 72 |
| 2017 | 29 Jun 2017 | 13 Jul 2017 | 14 |
| 2018 | 15 Jun 2018 | 12 Jul 2018 | 27 |
| 2024 | 24 May 2024 | 11 Jul 2024 | 48 |
| 2025 | 2 Jun 2025 | 9 Jul 2025 | 37 |
| 2026 | 21 May 2026 | 8 Jul 2026 | 48 |

- **A run date is not proof of publication.** We allowed 5 days for that. For four early halves only 1 or 2 days were then left. Without those four: 7 wins of 8, miss 1.7% against 7.6%.
- **March 2019 fell out.** The February 2019 file on the site today was run on 12 July 2019, a day after the results. That was noticed before the score. *Correction (review):* the change was committed 21 seconds after the regulator's sums, which included this half. Counted, it would have been a loss (we miss by 9%, the rival by 4%): 8 of 13, still caution.
- **March 2009 fell out:** its file ran in September 2009, after the results. *Added by the review:* counted, it would have been a win, but with a miss of 19%.
- **March 2020 and 2023** were scored but do not count. March 2021 and 2022 were not scored, because the CAA has no Jet2 row for January 2021.

Did Jet2 give the number away early? In April 2020, yes (that half is not counted). In June 2012 it said to expect about 10% more passengers for the year. In February 2024 it gave winter bookings, up 17%. All three were used as rivals.

## Next live forecast

**October 2026 to March 2027: 6.74 million × growth in the CAA count.** The March 2027 file should be run between about 21 May and 2 June 2027. Results should come around 7 to 9 July 2027; no date was seen.

- Only October 2026 is in so far: up 9.7% on the year. One month is not a forecast.
- Jet2 has since cut 240,000 winter seats.
- **The lead may shrink.** Jet2 now plans a third-quarter statement in February 2027. If that prints October to December passengers, only three months will be left to forecast. The test should then be redone against that harder rival.

## Order of work

| Step | Commit | UTC, 26 December 2026 |
|---|---|---|
| Rules and scorer | 7d21c2c | 14:52 |
| Company figures | 3042afc | 15:08 |
| CAA sums (last change) | b5be74b | 15:40:06 |
| First score | 2f75606 | 15:42:28 |

Only the list of notices (titles and dates) had been read before the rules were fixed. Changes made after the rules, all before the score, are in `frozen_amendment.json`. The scorer was not changed.

## Sources and terms

- **CAA**, "UK airline data", Table 03, All Services: [caa.co.uk](https://www.caa.co.uk/data-and-analysis/uk-aviation-market/airlines/uk-airline-data/). Credit: UK Civil Aviation Authority. No robots file. We looked again, including its site map, and found no licence, no terms of reuse and no ban. Its tables stay on our computer; so does `signal.csv`, our own sums.
- **Investegate**, for Jet2's and Dart Group's own notices: **permission reported by the owner, 26 December 2026**, from the operator, Investor Meet Company (IMC). We have not seen it. It is needed, because the terms forbid using "any robot, spider, scraper, data mining tool, automated system, or other manual or automatic device to access, monitor, copy, or harvest data from the Platform without IMC's express prior written permission". We stopped on reading that and went on only after the permission was reported. Pages stay local; only figures, dates and links are used. The site never refused us.
- **Quartr:** annual reports, for passengers in the years to March 2009 and 2011.

**Slips:** one commit called "CAA inputs" (1b4f05a) did not yet hold the sums, because the script had stopped on the month with no Jet2 row. The last input commit and the score are only about two minutes apart.

Versions using the signal: 9 (the main formula, one side version, seven other forms), all fixed beforehand, on two sets of company figures. `checks.py` came after the score and changes nothing.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
