# Meridian Energy: half-year energy margin from its own monthly reports (26 December 2026)

**Later note (26 December 2026): the pass stands on the signal.** The plain sum of the monthly table does nearly as well as our formula. See the [recheck](../recheck_passes/findings/meridian.md).

**Verdict: worth building** against the simple forecasts (14 counted half-years; 12 won, or 11 with the company's own 2013 forecast put in; 7 of the last 8). **Against the plain sum of the same table: caution** (7 of 14, 0.78% against 1.08%). The value is in the table, not in our formula: its last step is not proven to help. Independently reviewed: see `review.md`.

**Question.** Meridian runs most of New Zealand's large hydro stations. Each month it prints volumes and average prices for everything it generates, buys and sells. Do the December and June reports give the half-year energy margin before the results?

**Short answer: yes, to within 0.8% on average (about NZ$4m), some 40 days early.** This is mostly bookkeeping, not prediction. The monthly table holds every part of the margin except two small ones: the margin on swaps with other generators, and market levies. Multiplying volumes by prices and adding up gives the figure to 1.1% with nothing else. The test shows that the sum works and is in print early. It does not show that anything about Meridian can be foreseen.

| Half-years | Our miss | Hardest simple forecast (last half) | Won |
|---|---|---|---|
| **Counted (14)** | **0.78%** | **7.04%** | **12 of 14** |
| Last 8 counted | 0.83% | 9.73% | 7 of 8 |
| January 2015 to December 2019 (10) | 0.84% | 4.72% | 8 of 10 |
| 2024 on (4) | 0.62% | 12.87% | 4 of 4 |
| Without July to December 2025 (seen beforehand) | 0.81% | 5.74% | 11 of 13 |
| With July to December 2024 added (excluded, below) | 0.76% | 9.62% | 13 of 15 |
| 2020 to 2023, not counted (8) | 0.52% | 13.52% | 8 of 8 |

**Other simple forecasts on the counted halves:**

| Simple forecast | Miss | We won |
|---|---|---|
| Customer sales x latest ratio (added by the reviewer) | 5.94% | 14 |
| Generation volume: year ago x growth in volume | 9.11% | 13 of 14 |
| Year ago x latest growth | 10.16% | 14 |
| Average of the same half one and two years ago | 10.90% | 12 |
| Same half a year ago | 12.69% | 14 |
| One line: generation volume x average price, latest ratio | 27.57% | 14 |
| The same, year-ago ratio | 36.39% | 14 |

- **The one-line version fails** because a dry half means high prices but costly purchases. The buying side of the table is needed.
- **Company guidance:** one number applies. The 2013 share prospectus forecast the margin for the year to June 2015, and it beat us for January to June 2015 (0.8% against 1.5%). With it put in, we won 11 of 14. We found no other before August 2026.
- **Losses:** July to December 2017 (1.1% against 0.7%) and July to December 2019 (1.5% against 0.0%, two equal halves in a row).

Forecasts of a reported figure, not investment advice.

## The method

**Forecast = sum of the monthly table for the half + (reported margin less that sum) in the latest reported half.** Nothing is fitted. January to June is the year less the first half, for both the table and the reported margin. The figure is the New Zealand margin as first printed; the Australian business, sold in 2022, is left out.

Four versions were tried, all fixed beforehand. Only the first decides.

| Version | Miss | Won |
|---|---|---|
| **Main** | 0.78% | 12 of 14 |
| Difference of the same half a year ago | 0.76% | 12 |
| Ratio in place of difference | 0.81% | 12 |
| Plain sum, nothing carried forward | 1.08% | 11 |

**Order:** rules and scorer were committed first (928fb35), then the margins (2350a22), then one run, unchanged (`out_first.txt`, 92c737b). Later looks are in `checks.py`.

## The early margin page

**No monthly report prints Meridian's own energy margin or a half-year total for it.** But the reports for August, October, November and December 2024 carry a page headed "Meridian Electricity Authority reported margin". It gives a weekly margin since July 2024, as collected by the regulator. Meridian says it is unaudited and "is different to and not intended to replace" its reported figures. The page is absent from every later report read.

- **Our rule, fixed before scoring:** leave out only the half that page covers, July to December 2024.
- **Strict reading:** if nothing counted after the first such page, 11 half-years would be left, too few. The project's rules do not ask for that.
- **The regulator's own page, checked on 26 December 2026.** The page stops at 8 December 2024 in Meridian's report. Carried on at its last four weeks' pace it lands 1.2% under the reported margin; we were 0.6% over. The [Electricity Authority](https://www.ea.govt.nz/data-and-insights/charts-and-dashboards/energy-margin/) says its company data cover "July to December 2024" only. From July 2026 it collects them again, but says it will publish [totals for all generators](https://www.ea.govt.nz/news/general-news/energy-margin-data-to-be-published-monthly/), monthly. So there was no such rival in the later half-years we count. If company figures come back, they must be added.

## Doubts

1. **The early margin page,** above.
2. **Little surprise.** Anyone can do this sum, and analysts very likely do. We did not compare with their forecasts.
3. **It stops at energy margin.** Operating costs, value changes on contracts and profit are not covered.
4. **The table changes.** Supply costs were split in three in 2019, and smelter payments and a battery were added since 2024. A new line has to be understood before the next forecast.
5. **January to June 2015 used stand-ins** for lines not yet printed. Without it: 0.72% against 7.42%, 11 of 13.

**One unusual half.** July to December 2025 rose 59% on a year earlier. We missed by 0.3%, last half by 24.0%. Leaving out any single half keeps our miss between 0.72% and 0.83%, and the rival's between 5.74% and 7.59%. One flipped win still gives 11 of 14 and 6 of the last 8. The pass is lost after three flipped wins, or two with the 2013 forecast put in. With 1% random error in our forecast, wins stay at 12 in the middle trial.

## Timing

The forecast is dated the day after the date printed on the report. **Middle lead 40 days, shortest 29.** The PDF's own stamp is never later than the printed day. Both come from the company; we have no outside record of the day of posting.

| Half ending | Report printed | PDF last saved | Results | Days |
|---|---|---|---|---|
| June 2015 | 14 Jul 2015 | 13 Jul | 19 Aug 2015 | 35 |
| Dec 2015 | 14 Jan 2016 | 14 Jan | 24 Feb 2016 | 40 |
| June 2016 | 14 Jul 2016 | 14 Jul | 24 Aug 2016 | 40 |
| Dec 2016 | 19 Jan 2017 | 19 Jan | 22 Feb 2017 | 33 |
| June 2017 | 12 Jul 2017 | 11 Jul | 24 Aug 2017 | 42 |
| Dec 2017 | 22 Jan 2018 | 19 Jan | 21 Feb 2018 | 29 |
| June 2018 | 12 Jul 2018 | 12 Jul | 22 Aug 2018 | 40 |
| Dec 2018 | 16 Jan 2019 | 16 Jan | 20 Feb 2019 | 34 |
| June 2019 | 11 Jul 2019 | 10 Jul | 26 Aug 2019 | 45 |
| Dec 2019 | 15 Jan 2020 | 15 Jan | 26 Feb 2020 | 41 |
| June 2024 | 12 Jul 2024 | 11 Jul | 28 Aug 2024 | 46 |
| June 2025 | 16 Jul 2025 | 16 Jul | 27 Aug 2025 | 41 |
| Dec 2025 | 21 Jan 2026 | 20 Jan | 25 Feb 2026 | 34 |
| June 2026 | 16 Jul 2026 | 16 Jul | 26 Aug 2026 | 40 |

**Revisions:** a year later most lines are reprinted unchanged. The exceptions are small. We used first prints only.

## Next

**Live forecast set up on 26 December 2026** (`forecast_live.py`), before the December report. Results for July to December 2026 are expected on 24 February 2027 ([Quartr's calendar](https://web.quartr.com/m/events/738787)); the report is due about 20 January.

- **To beat:** last half's margin, NZ$763m. This is the line that counts.
- **Shown beside it:** the plain sum of the same table, and NZ$722m from the company's [first earnings guidance](https://web.quartr.com/m/sources/s46393713274) we found since the 2013 prospectus. Guidance is EBITDAF (operating profit) of NZ$1,040m to 1,120m for the whole year to June 2027. We took the middle and split it as last year, so NZ$722m is our reading, not the company's figure.
- **Checks before saving:** the script stops if the table has a row that was not in the last reports, if the months do not add up, or if last year's column no longer matches last year's report. None of the rows up to November 2026 is new to the method.
- **Rehearsed** on five past reports, and once from start to finish with the download replaced by a saved file. Every past forecast came out as in the test.

## Sources and terms

- **Source: Meridian Energy,** www.meridianenergy.co.nz: monthly operating reports, results presentations and the 2013 offer document. Named, not linked, because its terms forbid direct links to files. Pages are in `margin.csv`.
- **Its terms** do not mention scripts. Copying is allowed "for your personal, non-commercial use" or "for research or private study", "no more than one copy", with nothing redistributed. The owner ruled this is private use. The monthly table and the documents stay on our computer; `lines_sha256.txt` fixes the table used. Its robots file allows these pages. Nothing was refused.
- **[Quartr](https://web.quartr.com/m/documents/3333199):** the year to June 2014, and the search for guidance.
- **How the table was read:** eight of the reports up to 2018 are pictures. Those and four later ones were typed by eye. The reports for 143 of the 145 months from November 2014 to November 2026 were searched for an early margin. September 2024 is missing from the company's list, and the file for November 2021 no longer exists (404).
- **Seen before the rules were fixed:** the margins of July to December 2025 and 2024, and EBITDAF for July to December 2025. Four results documents had been downloaded, and were read with every digit hidden. Readable copies were on the disk.
- **Rule slips:** one news page was opened before the terms were read. No document was downloaded before that.
- **Regulator:** Electricity Authority Te Mana Hiko, www.ea.govt.nz, CC BY 4.0. Read for dates and coverage only; no figures taken.
