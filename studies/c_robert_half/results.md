# Robert Half: do free job data forecast contract staffing revenue?

## Verdict

**no lead:** Robert Half's own guidance beats every free signal. Over the 22 quarters from Q2 2021, its guidance midpoint missed contract revenue growth by 1.9 points on average. The BLS signal missed by 4.2. In 2024 to 2026 the guidance missed by 1.3 and the signal by 1.5. Each call also gives contract growth for the first two weeks of the new quarter, which forecasts about as well as the guidance.

## What was tested

- **Figure:** year-on-year growth of contract staffing revenue (temporary staff placed with clients), Q1 2015 to Q3 2026, 47 quarters. Protiviti (the consulting arm) and permanent placement are excluded. Two versions were tested: growth as reported, and growth "as adjusted" (the company's own figure with billing days and currency effects removed).
- **Signals:** US temporary-help employment from the BLS, and Indeed job postings for Robert Half's kinds of work. Revelio Labs was skipped (see below).
- **Rivals:** two simple forecasts, the company's guidance, and the company's own first-weeks figure.

## Data used

| Source | What | In CSV? |
|---|---|---|
| Robert Half 8-K exhibit 99.1, [SEC EDGAR](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=315213&type=8-K) | Earnings releases, 2014 to 2026 | Yes |
| [ALFRED](https://alfred.stlouisfed.org/series?seid=TEMPHELPS) (FRED's archive of past versions), series TEMPHELPS = BLS CES 60-56132-01 | Temporary-help employment, as published on each day | Yes ("FRED", "BLS data") |
| [Indeed Hiring Lab GitHub](https://github.com/hiring-lab/job_postings_tracker), `US/job_postings_by_sector_US.csv`, CC BY 4.0 | Daily postings index by job category from Feb 2020, using the version saved just before each release (history from May 2021) | Yes |
| Earnings-call transcripts in the Quartr connector, for example [Q3 2026](https://web.quartr.com/m/events/714255) | Guidance and early-quarter trends, Q2 2021 to Q4 2026 | **Outside source** |

- **Line used each year.** In 2014 to 2019, "temporary and consultant staffing" is the sum of Accountemps, OfficeTeam, Robert Half Technology and Management Resources. In 2020 and 2021 it is the release's own "temporary and consultant staffing" row. From 2022 it is "total contract talent solutions". All three are net of work billed to Protiviti. The Q3 2020 release restates Q3 2019 at $1,118.5m, exactly the old four-division sum. No quarter's printed growth differs between releases.
- **Where the guidance comes from.** Since 2014 the guidance is not in the 8-Ks. It is in "prepared remarks" PDFs on roberthalf.com, whose terms forbid robots and systematic downloads, so they were not fetched. Quartr has no transcripts before 2021.
- **Revelio skipped:** its terms bar automated downloads, and its site refused scripted requests (HTTP 429).
- **BLS API:** the keyless daily limit had already been used up, so FRED's copy of the same series was used.

## Method

1. Growth as reported and as adjusted were taken from each release's growth table. They match the revenue levels to within 0.15 points.
2. The BLS signal is quarter-average employment against a year earlier, from the version on ALFRED the day before each release. The Indeed signals are quarter-average postings against a year earlier:
   - I1: the mean of Accounting, Administrative Assistance and Software Development.
   - I2: the same areas weighted by Robert Half's latest practice mix, with more categories.
3. Model: change in figure growth = a + b × change in signal growth, fitted on earlier quarters only and needing at least 8. A levels model was also tried.
4. Simple forecasts: (S1) last quarter's growth again; (S2) revenue the same as a year ago, which means zero growth. S1 is the harder one to beat.
5. Guidance: the midpoint of the company's adjusted Talent Solutions growth range, which covers contract and permanent placement. For the reported figure, the gap between the reported and adjusted total-revenue midpoints was added.
6. Versions tried: 26. That is 9 figure-and-signal pairs times 2 models, plus 8 "guidance + signal" versions.

## Results

Miss is the average gap between forecast and actual growth, in percentage points.

**BLS signal against "same growth as last quarter", reported figure**

| Quarters | n | Signal closer | Signal miss | S1 miss | S2 miss |
|---|---|---|---|---|---|
| All, 2017-26 | 39 | 25 | 4.0 | 5.2 | 12.2 |
| Without 2020-23 | 23 | 14 | 2.1 | 2.2 | 6.9 |
| 2017-19 | 12 | 5 | 2.7 | 2.2 | 4.3 |
| 2020-23 | 16 | 11 | 6.7 | 9.5 | 19.9 |
| Last 10 (Q2 2024-Q3 2026) | 10 | 8 | 1.6 | 2.3 | 9.0 |

For the adjusted figure, the BLS signal loses without 2020-23 (1.9 against 1.7). For the change in growth from quarter to quarter, the correlation between signal and figure is 0.84 overall, but 0.18 in 2015-19.

**Against the company's own forecasts (same quarters)**

| Forecast | Q2 2021-Q3 2026 | 2024-26 (11 q) | Last 10 |
|---|---|---|---|
| Guidance midpoint, reported | 1.9 | 1.3 | 1.4 |
| BLS signal, reported (closer than guidance) | 4.2 (7 of 22) | 1.5 (3 of 11) | 1.6 (3 of 10) |
| Guidance + BLS signal, reported | 1.4 against 1.3 (Q2 2023 on) | 1.3 against 1.3 | 1.4 against 1.4 |
| Guidance midpoint, adjusted | 1.8 | 1.1 | 1.2 |
| First weeks of the quarter, adjusted | 3.1 | 1.0 | 1.1 |
| Indeed I1, adjusted | 1.5 against guidance 1.2 (13 q) | 1.15 against 1.09 | 1.2 against 1.2 |
| Indeed I2, adjusted | 2.2 against 1.2 | 1.7 against 1.1 | 1.8 against 1.2 |
| S1 (reported / adjusted) | 5.9 / 5.6 | 2.2 / 1.7 | 2.3 / 1.7 |

- **Indeed** starts in Feb 2020, so it has 22 quarters with a year-earlier comparison (Q2 2021 on), of which 13 could be tested. It beats S1 in 7 of 11 quarters in 2024-26 (1.15 against 1.70 adjusted). It never beats the guidance.
- **"New postings"** appear only in files from 2025, so that version was not tested.

## Lead

- Robert Half reports a median of 24 days after the quarter ends (20 to 33).
- The jobs report gives the third month a median of 5 days after the quarter ends (1 to 10). That is 13 to 25 days before the release. In Q3 2025 the government shutdown delayed September's figure until after the release.
- Indeed updates GitHub weekly, with a 3 to 6 day lag.
- The company publishes first in every way that matters:
  - Guidance comes a median of 68 days before the quarter ends.
  - Each call gives the last month's and the first one to three weeks' contract growth.
  - The CEO said on the Q2 2022 call: "There's no magic external data we've found that helpful in its predictiveness."

## Limits and next steps

- Guidance could be tested only from 2021, because 2015-20 transcripts were not available. A person could copy the 2015-20 figures by hand from the prepared remarks on roberthalf.com to extend the test.
- The guidance covers contract and permanent placement together, so it is slightly mismatched to the figure, and it still wins.
- Scripts: `get_data.py`, `build_reported.py`, `guidance.py`, `analyse.py`. Output: `data/analyse_output.txt`.
