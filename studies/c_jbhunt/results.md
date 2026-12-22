# J.B. Hunt: quarterly Intermodal loads from weekly rail container counts (22 December 2026)

**Question.** J.B. Hunt's Intermodal business (JBI, about half its revenue) moves freight in its own containers on BNSF, Norfolk Southern (NS) and CSX trains. Those railroads file weekly container counts with the Surface Transportation Board (STB), the US rail regulator, which publishes them free. Do the counts forecast the JBI loads (shipments) J.B. Hunt reports about 15 days after each quarter?

## Verdict: skip

- The method fixed in advance beat the hardest simple forecast in **10 of 18 quarters outside 2020 to 2023 (56%)**. The bar is 70%.
- Its average miss there was **4.1% against 3.8%** for "same quarter a year ago". It fails the lower "build with caution" bar too (miss at least 10% smaller and at least half won).
- The last 8 quarters (2024Q4 to 2026Q3) differ: **7 of 8 won, miss 2.3% against 4.9%**; all 6 quarters not seen before freezing were won. Before them it won 3 of 10 outside 2020 to 2023.
- The lead is about 8 days (6-11), assumed: counted from the assumed posting date of the STB file. With the last 1, 2 or 4 weeks of each quarter left out the record is unchanged (10 of 18 outside 2020 to 2023; 7 of 8 in the last 8; `checks_output.txt` section 1), so the result does not depend on the posting date. The method fails on accuracy, not on lead.

These are forecasts of a reported figure, not investment advice.

## What was tested

- **Figure:** JBI loads per quarter, as first printed in the earnings release, dated to the release.
- **Signal:** containers BNSF, NS and CSX originated each week (loaded onto trains on their own network), added together. Every shipper's containers count, including international boxes from ports.
- **Method** (frozen before any load figure was collected, `frozen_choices.json`): loads = this quarter's average weekly containers × (loads a year ago ÷ average weekly containers a year ago). Nothing is fitted.
- **Simple forecasts:** same as last quarter; same quarter a year ago; a year ago grown at last quarter's year-on-year rate; average of the same quarter one and two years ago. Each uses only figures already published. The hardest, fixed on the 10 quarters before the last 8 outside 2020 to 2023, is **same quarter a year ago** (miss 2.9% there).
- **A win:** closer to the reported figure than the hardest simple forecast, with a lead above 0 days.

## Data

- **J.B. Hunt:** 43 releases, 2016Q1 to 2026Q3, read through the owner's Quartr connection; `reported.csv` links each value.
  - Two independent extractions (A and B) agree on every value and date; one question about four dates was settled by a re-read.
  - For 2024Q3 and 2024Q4, Quartr's text holds a duplicate table with wrong numbers; use the first table on the linked page (a reviewer's finding, unverified here).
  - No load figure was restated (checked 2016Q1 to 2025Q3).
- **Signal:** STB EP 724 consolidated weekly file (source page https://www.stb.gov/reports-data/rail-service-data/, from `open-signal-sources.csv`), report dates 29 March 2017 to 16 December 2026, already on disk.
  - Row: "Weekly Carloads By 22 Commodity Categories", Containers, Originated.
  - The frozen rule takes each week to end 5 days before its report date (unverified: the STB file does not state it) and assigns it to the quarter it ends in.
- **Scored:** 2018Q2 to 2026Q3, 34 quarters, 18 outside 2020 to 2023.

## Results

| Against "same quarter a year ago" | Won | Method's miss | Simple's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **10 of 18** | **4.1%** | **3.8%** |
| Before the last 8, outside 2020 to 2023 | 3 of 10 | 5.6% | 2.9% |
| **Last 8** | **7 of 8** | **2.3%** | **4.9%** |
| Last 8 without 2026Q3 (seen) | 6 of 7 | 2.1% | 4.5% |
| 2020 to 2023 | 2 of 16 | 7.8% | 4.2% |

- **Other simple forecasts:** outside 2020 to 2023 the method won 9 to 10 of 18 and lost on miss to "grown at last quarter's rate" (3.4%). In the last 8 it won 5 of 8 against that one, and **4 of 8 against "same as last quarter" (miss 2.28% against 3.26%,** `checks2_output.txt` section 3).
- **The skip hangs on 2024Q1 and 2024Q2.** The method was 14.5% and 12.1% too high while "a year ago" was almost exact: containers rose, J.B. Hunt's loads did not (import boxes a likely cause, unverified). Without them the outside record is **10 of 16, miss 2.96% against 4.21%** (30% smaller), a caution-level record (`checks2_output.txt` section 2). Dropping them would be hindsight; the scored record stands.

## Lead

- J.B. Hunt reported about 8 days (6-11), assumed, after the forecast date (quarter end + 8 days).
- The posting date rests on one observation (the week to 11 December 2026, posted 17 December). If the last week is posted 7 days later than assumed, 15 of 34 quarters lose their lead; at 14 days, all do. This sweep applies only to the full-quarter forecast. Forecasts that leave out the last 1, 2 or 4 weeks are made 7, 14 or 28 days earlier and score the same.

## Checks (`checks.py`, `checks2.py`)

- **Ratio drift (main weakness):** loads per container changed 4.8% a year (standard deviation) outside 2020 to 2023, as much as loads themselves, so the ratio adds as much noise as it removes.
- **Two odd CSX weeks:** 1,862 containers (30 June 2017) and 0 (18 September 2020), against a weekly median of 45,448 (`checks2_output.txt` section 4); likely filing errors. Kept by the frozen rule; dropping them leaves 10 of 18.
- **Versions tried:** 8 forecast versions (`checks2_output.txt` section 5): the frozen main form, side forms (a) to (c), the main form with the last 1, 2 or 4 weeks left out, and the main form without the odd CSX weeks, each in up to 9 views (subsets of quarters). Only the frozen main form counts.
- **Side forms (never chosen):** (a) last quarter's loads per container: 11 of 18, miss 3.26% against 3.80%, a caution-level record that would need a fresh freeze to count. (b) BNSF alone: 8 of 18. (c) JBI revenue: 5 of 18.

## Why the "flipped record" rule does not apply

The protocol records caution, with a re-score after four more quarters, when a method lost before the last 8 and won on them, since the outside record then counts the last 8 twice. That rule caps a result that would otherwise pass. Here the outside record, with the last 8 counted, fails even the caution bar (miss 8% larger, not 10% smaller), so the verdict is skip. The method is still listed for a re-score after four more quarters.

## Limits

- **The containers are not J.B. Hunt's.** Import surges, other companies and J.B. Hunt's shifting share move the count; the year-ago ratio absorbs these only if they move slowly.
- **Side form (a) is the drift-adjusted version of the ratio.** No four-quarter smoothed ratio was frozen, and none was added after the fact.
- **Mid-quarter volume remarks before mid-2025 were not searched.** They could only make the benchmark harder.
- **Values are from the December 2026 file**, so later railroad corrections are included.
- **From 2027 the STB file must be downloaded by hand** (opendata.stb.gov's robots file bars scripts).
- **Two quarters were seen before freezing.** The frozen bar names only 2026Q3, but 2025Q3 loads were also seen as its year-ago figure. Leaving both out: 9 of 16 outside 2020 to 2023, 6 of 6 in the last 8; same verdict.

## What would change it

- A re-score after four more quarters (2026Q4 to 2027Q3) with the frozen method; even four more wins would leave the outside record under 70%.
- Side form (a) frozen now as a new test, scored on future quarters only.

## Review

Two reviewers found the lead wording overstated the posting-date risk (reworded; the sweep covers only the full-quarter forecast), the 5-day week rule lacked an "unverified" mark, and "two people" should read "two independent extractions". Added: the dependence on 2024Q1 and 2024Q2, the last 8 against "same as last quarter", versions tried, the flipped-record rule, the CSX median, the STB source page, the Quartr table note and two limits. The verdict is unchanged.

## Files

`score.py` → `periods.csv`, `scores.csv`, `score_first_run.txt` (only run); `checks.py`, `checks2.py` → `*_output.txt`; `frozen_choices.json`, `extraction/`, `reported.csv`. Signal: `studies/c_rail_panel/data/ep724_consolidated_through_2026-12-16.xlsx`.
