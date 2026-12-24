# Cross-Harbour: driving school fees from the government's count of driving tests (24 December 2026)

Checked by one independent reviewer, who rebuilt every forecast with separate code and agreed with the verdict ([review.md](review.md)). They call it a borderline caution. Sentences they found wrong are corrected here.

**Question.** The Cross-Harbour (Holdings) (0032, Hong Kong) owns 70% of the Hong Kong School of Motoring and counts all of its fees as revenue. The Transport Department publishes how many driving tests are held at that school each month. Does that count give the half-year's course fees before the results?

**Short answer: skip, one win short of caution.** The count beat "same as last half" in only 8 of 17 half-years outside 2020 to 2023. A pass needs 12; caution needs 9.

| Half-years | Won | Our miss | "Same as last half" misses by |
|---|---|---|---|
| **Outside 2020 to 2023** | **8 of 17 (47%)** | **4.7%** | **5.7%** |
| 2014 to 2019 | 4 of 12 | 5.6% | 5.6% |
| 2024 on | 4 of 5 | 2.7% | 5.8% |
| Last 8 (three are pandemic halves) | 6 of 8 | 5.0% | 7.9% |
| Last 8 outside 2020 to 2023 | 5 of 8 | 3.4% | 6.0% |
| 2020 to 2023, shown apart | 3 of 8 | 13.7% | 13.1% |

- **The count does follow the business.** Yearly growth in tests and in fees move together (correlation 0.7). We won five of the six halves in which fees moved most, but those halves were picked after seeing the results.
- **It is too rough for a figure this steady.** Fees usually move 5% or 6% in a half, and fees per test move 7%.
- **It has done well since 2024,** but five half-years cannot show a real change.

## The method

Fixed in `frozen_choices.json` before any table of fees or tests was read. Nothing is fitted.

- **Forecast** = tests in the half x average fees per test over the last two halves.
- **Tests** are weighted by rough course price: each part of a car or van test counts 1, a bus or lorry test 2, each part of a motorcycle test 0.4, a written test 0.
- **The company's schools:** the Hong Kong School of Motoring, plus the New Kwun Tong Driving School it opened in August 2019. The older Kwun Tong school was a rival's and is left out.
- **June half:** January to May only, scaled up by the year before. **December half:** all six months.
- **Hardest simple forecast:** "same as last half". It was hardest both before the last 8 and on all halves outside 2020 to 2023. The others missed by 9% to 13%.
- **Lead:** usually 22 days, shortest 17.

**2024 and the pandemic.** Our form takes only fees per test from 2023, when testing was normal. Simple forecasts that look back a year or two lean on 2022 and 2023, but "same as last half" barely does, so the bar is fair.

## Other versions

The first three were fixed in advance. The rest were tried after the score, so they are hints only.

| Version | Won outside 2020 to 2023 | Our miss |
|---|---|---|
| Every practical test counts 1 | 9 of 17 | 5.6% |
| Last year's fees x growth in tests x latest change in fees per test | 8 of 16 | 8.5% |
| Last year's fees x growth in new learner licences, all Hong Kong | 0 of 16 | 18.3% |
| Fees per test from the last half only | 9 of 17 | 4.4% |
| One month less of tests | 10 of 17 | 4.3% |
| Combined tests count 1, not 2 | 11 of 17 | 5.0% |
| Bus and lorry tests count 1, not 2 | 9 of 17 | 4.7% |
| New Kwun Tong school left out | 8 of 17 | 5.2% |
| No tests: average of the last two halves | 9 of 17 | 7.1% |

- **No version reaches 12 wins.** Some would earn caution, so the exact verdict depends on small choices. The June half of 2017 was lost by 0.07 points; winning it would have made this caution. That is HK$127 thousand, or a test count 0.07% higher, and the count comes from today's file.
- **Learner licences do not work at all.** They cover every school and move far more than fees.
- **Motorcycle weights from 0 to 1** all give 8 of 17.

## Weak points

- **Forecasts run low:** 13 of 17, by 2% on average. The company often credits a higher "lesson income unit rate", and a two-half average lags behind fee rises. We found no list of fee rises to correct for this.
- **Publication dates before October 2019 are assumed:** 62 days after the month ends. Three late-2017 files were stamped 56 to 59 days after. From 2020 the dates come from the government's own archive of the file.
- **Test counts for 2013 to mid-2019 are read from today's file.** From 2020 we used the copy that was public before each results date. Between those copies and today's file, no month before 2024 changed, and later months by under 1%.
- **The June half of 2026 is partly assumed.** The archive holds no copy from July to September 2026, so May's public date is the 62-day rule and its value comes from the October copy.
- **A new rival school** (Ankor) appears in the tables from December 2025.

## Other early news looked for

- **Profit warnings:** 17 notices from 2016 to 2026 read. All concern investments and tunnels; none mentions school fees.
- **The 2020 takeover document** gives school revenue only for periods already reported.
- **Ownership:** 70% in every results document whose text could be searched, and no purchase or sale of a school was found. Later reports never changed an earlier fee figure.
- Press interviews and analysts' forecasts were not checked.

## Worth keeping?

Not as a forecast now. It costs almost nothing to follow: one open file, updated monthly. If someone wants to look again, score the same form unchanged after the December 2027 half, when there will be three more results.

## Checks

- December halves are the year less the June half. Every June and year figure matches the comparison printed a year later.
- The June halves of 2012 to 2015 were read from page images; each adds up to the printed total of its row.
- In the tests file, conducted tests equal passes plus fails for every type (combined tests also have "one part passed").
- One slip in a company document: the 2019 results text says HK$456.7m, its table HK$454.7m. We used the table.
- First output: `out_first.txt`. It is a repeat of the first run, made about 30 seconds later with the same committed scorer and inputs. Later checks: `out_robust.txt`.

## Sources

- **Driving tests and licences:** Transport Department, Government of the Hong Kong Special Administrative Region, [Monthly Traffic and Transport Digest (CSV)](https://data.gov.hk/en-data/dataset/hk-td-tis_17-monthly-traffic-and-transport-digest-csv) and its archive, through DATA.GOV.HK, whose [terms](https://data.gov.hk/en/terms-and-conditions) allow free reuse with credit. The government owns the rights in the data.
- **The department's own site** forbids copying its pages without permission. We therefore took data only from files listed on DATA.GOV.HK, and used the site's older digests for file dates only.
- **Company results and notices:** HKEXnews. The owner reports written permission from HKEX for this academic use (21 December 2026). The documents are not republished; links are in `revenue.csv`.

Forecasts of a reported figure, not investment advice.
