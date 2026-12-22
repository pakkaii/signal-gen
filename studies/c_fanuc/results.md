# Fanuc: quarterly FA orders from Japan's monthly machine tool orders (22 December 2026)

**Question.** Fanuc's FA (factory automation) division sells CNCs (the computers that steer a machine tool), motors and lasers to machine tool builders. JMTBA, the Japan Machine Tool Builders' Association, publishes its members' total orders every month: a quick preliminary report 9 to 17 days after the month ends, then a final report weeks later. Fanuc reports FA orders 23 to 31 days after each quarter. Do JMTBA's orders forecast Fanuc's FA orders before Fanuc reports?

**Short answer: skip.**
- The method fixed in advance beat the hardest simple forecast ("same as last quarter") in **8 of 17 quarters outside 2020 to 2023 (47%)**, with an average miss of **14.1% against 14.8%**.
- The bar needs at least 70% wins. The fallback, "build with caution", needs a miss at least 10% smaller and at least half the quarters won. Here the miss is only 4.7% smaller and 8 of 17 is under half.
- It won 6 of the last 8, but 5 of those 8 quarters (4 of the wins) had been seen before freezing; before the last 8 it won 2 of 9. On the only quarters nobody had glimpsed (2024Q1 to 2025Q2) it won 2 of 6.
- The method assumes Fanuc's share of the JMTBA total matches a year earlier; that share swung between 9% and 21%, moving about 23% a year on average.

Forecasts of a reported figure, not investment advice.

**The method** (frozen before any Fanuc figure was collected; `frozen_choices.json`): FA orders this quarter = JMTBA orders this quarter × (FA orders a year earlier ÷ JMTBA orders a year earlier). Nothing is fitted. FA orders are as first printed in Fanuc's results deck.

| Against "same as last quarter" | Won | Our average miss | Simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023 (2018-19, 2024-26)** | **8 of 17** | **14.1%** | **14.8%** |
| Before the last 8, outside 2020 to 2023 | 2 of 9 | 16.6% | 16.2% |
| Last 8 (2024Q4 to 2026Q3) | 6 of 8 | 11.3% | 13.3% |
| Never glimpsed before freezing (2024Q1 to 2025Q2) | 2 of 6 | 16.2% | 11.5% |
| All 33 quarters, 2018Q3 to 2026Q3 | 13 of 33 | 22.2% | 14.3% |

Quarters are calendar quarters. A **miss** is the gap between forecast and reported figure, as a percentage of the reported figure. A **win** means our miss was smaller and the forecast was ready before Fanuc reported.

**Other simple forecasts**, outside 2020 to 2023: "same as a year ago" won 10 of 17 (14.1% against 28.1%); "a year ago × last quarter's year-on-year growth" 8 of 17 (14.1% against 15.4%); the average of the same quarter 1 and 2 years earlier 9 of 14 (13.5% against 30.5% on those 14 quarters).

**Which simple forecast is hardest.** The frozen rule picks it on quarters before the last 8 (all years, as only 6 fell outside 2020 to 2023): "same as last quarter" (14.8%, against 19.9% to 41.7%). In hindsight, on those 6 quarters the growth forecast was hardest (16.7% against 17.4%). Against it the method wins 8 of 17 with a miss 8.4% smaller (14.1% against 15.4%): still skip.

## Data

- **Fanuc:** 34 results decks in Quartr (25 Jul 2018 to 23 Oct 2026). Two independent readings agreed on every value and date. Each value in `reported.csv` has its Quartr links (four text-page links added at review are unverified). Apr 2017 to Mar 2018 come from the first deck's comparison columns. Two later restatements are kept beside the first prints. The Jan-Mar 2024 results date (24 Apr on the deck, 25 Apr in Quartr) is unverified; the deck date is used.
- **JMTBA:** reused from the Okuma study (`../c_okuma/data/`), final and preliminary reports, many preliminaries from Internet Archive copies. No new web requests. That file's year-to-date column repeats the previous December's figure in every January row (12 of 12); this study does not use it.

## Forecast dates

- **Forecast date:** the day JMTBA posted the third month's preliminary report. Each month uses the final report if it was out by then, otherwise the preliminary.
- **Announced posting dates:** each JMTBA report prints the next report's posting date. 21 of 33 quarters (9 of 17 outside 2020 to 2023) use one.
- **Lost copies (flagged quarters):** with no surviving copy of the third month's preliminary, the date is month end plus 17 days (the longest delay on file) and the final report stands in. That final report was not public before Fanuc's results. Finals differ from preliminaries by only 0.15% on average (93 months), but 3 of the 8 wins outside 2020 to 2023 are flagged (2018Q3, 2019Q2, 2025Q3).
- **Outside 2020 to 2023,** 4 quarters have an assumed forecast date (lost preliminary copies: 2018Q3, 2019Q2, 2019Q4, 2025Q3) and 2 more (2018Q4, 2019Q3) are dated by archive copies saved years later (scored as no lead).
- The year-ago figure must be published before the forecast date, so 2018Q2 is not scored. `score.py` was run once and not edited since.

## Side views

- **Frozen form:** without flagged quarters 5 of 13 (13.5% against 13.6%); without the 5 seen quarters 4 of 12; 2018-19 2 of 6; 2020-23 5 of 16 (30.9% against 13.7%).
- **Side form (a)**, last quarter's share of the market instead of last year's, meets the bar's counts outside 2020 to 2023 only (12 of 17 = 71%; 11.3% against 14.8%; 7 of 8 in the last 8). It fails the protocol's requirement to pass with 2020 to 2023 included too (20 of 33 = 61%), wins 7 of 12 without the seen quarters and 2 of 6 in 2018-19, and is one of four versions tried. Named in advance as a side form, never to be chosen, it is at most a candidate for a new frozen forward test.
- **2-of-3 months** (first two months only): 8 of 17 (15.6% against 14.8%). **Side form (b)**, FA plus Robomachine: 3 of 17.

## Lead

- **Scheduled lead:** on announced posting dates (21 quarters) the forecast was ready 11 to 22 days before Fanuc's results (median 15); archive copies saved within weeks (4 quarters) give 3 to 15 days. Fanuc publishes no orders between results.
- **Robustness**, if the preliminary came out later than announced: 3 days, no change; 7 days, 7 of 17; 14 days, 2 of 17.

## Checks (`checks.py`, `checks2.py`)

- **Distance from the bar:** passing needs 4 more wins; "caution" needs 1 more win and a miss about 0.8 points lower.
- **Archive dates:** dating the late-saved copies like lost ones gives 9 of 17; verdict unchanged. Restated figures as inputs change nothing outside 2020 to 2023.
- **One-sided misses:** in 2024 to 2026 the forecast was too low in 9 of 11 quarters (average −12.4%) as Fanuc's share of the JMTBA total rose from 12.4% to 18.3%. In Jul-Sep 2026 JMTBA rose 58% on a year earlier, FA orders 130%.

## Limits

- **Coverage:** JMTBA covers only Japanese builders; most FA sales go to China and the rest of Asia (China 43% in Jul-Sep 2026).
- **Few quarters:** 17 outside 2020 to 2023; 6 of them have an assumed or late-archive forecast date.
- **Seen beforehand:** 5 of the last 8 quarters (2025Q3 to 2026Q3). One Quartr search by the scout also showed jumbled chart text from 7 decks covering Apr-Jun 2017 to Oct-Dec 2019 (not analysed). Without both, only 2024Q1 to 2025Q2 remain: 2 of 6 won (16.2% against 11.5%).

## Review

Two reviewers read the draft; the verdict is unchanged. Added or fixed after their findings: the 2017-19 chart-text glimpse and the strictly unseen record (2 of 6); side form (a) passing outside 2020 to 2023 only; flagged quarters using an unpublished final (3 of 8 wins); a wrong count of assumed and late-archive dates (now 4 and 2); "announced" dates and a "scheduled" lead; the hindsight growth check; the two-year average on matching quarters (13.5%); the January year-to-date quirk; text-page links for four decks in `reported.csv` (values unchanged; links unverified). New numbers: `checks2.py` → `checks2_output.txt`.

## Files

`frozen_choices.json`, `scout_note.md`; `extraction/`; `build_reported.py` → `reported.csv`; `score.py` → `periods.csv`, `scores.csv`, `score_first_run.txt`; `checks.py` → `checks_output.txt`; `checks2.py` → `checks2_output.txt`.
