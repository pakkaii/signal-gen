# Review of the Investors Title study (2 January 2027)

**I agree: skip.** The word does not depend on Redfin's file. Everything was rebuilt with separate code (`review.py`, results in `out_review.txt`).

## What was rebuilt

- All 46 forecasts, every premium and all 128 rows of the rivals' revenue and results days agree with the study. One first day differs by a day (October to December 2020, not counted).
- Both measures come out the same: 9.1% against 7.4% (closer in 12 of 31, 1 of the last 8), and 9.6% against 6.8% (11 of 30, 2 of the last 8).
- Skip stays skip whichever quarter is left out, with and without Redfin.

## 1. Redfin

- **Where the file came from:** `c_dr_horton/get_data.py` fetched it by script on 20 November 2026, about 22:40 Hong Kong time. The two files here are exact copies. That study kept no request log; the time is the file's own.
- **What the terms were read to say** (that study's results.md): personal, non-commercial use only, no redistribution, and no automated downloading without written permission. The download line was taken out of the script the same evening. Redfin is on the project's barred list.
- **What this study said:** only "personal, non-commercial use" and the owner's private-use ruling. It left out the ban on scripts and that the file had been fetched by one. The ruling of 25 December does not lift script bans. Corrected in results.md.
- I read no terms again and asked Redfin for nothing. The file should not be used in new tests unless the owner decides so.

**Score with every forecast that uses Redfin taken out (147 simple forecasts left):**

| | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Our average miss | 9.1% | 9.4% |
| Hardest simple forecast | 7.8% | 6.7% |
| We were closer | 16 of 31 | 9 of 31 |
| Last 8 | 2 | 2 |
| Word | skip | skip |

- On the second measure the bar is slightly harder than with Redfin (6.7% against 6.8%). The written rule adds the average of the two hardest forecasts, and that pair changes.
- Two fitted rules that need home sales were replaced by the same rules on the bond rate alone. Nothing changes.

## 2. The side version: last quarter x the rivals' step since last quarter

| Simple side | Share of the quarter itself | Share of the average quarter | Word |
|---|---|---|---|
| With Redfin | 6.4% v 7.4%, 18 of 31 | 6.3% v 6.8%, 16 of 30 | skip |
| Without Redfin | 6.4% v 7.8%, 19 of 31 | 6.3% v 6.7%, 13 of 31 | skip |
| Without Redfin, single forecasts only | 6.4% v 7.8%, 19 of 31 | 6.3% v 7.8%, 19 of 31 | caution |
| Own past only | 6.4% v 8.0%, 21 of 31 | 6.3% v 8.0%, 21 of 31 | caution |

- **Last 8:** 4 won, with and without Redfin.
- **One quarter left out, without Redfin:** skip 27 times, caution 4 times.
- **Its own seasonal rivals** (mine, added later) do worse than it does. Last quarter x the company's usual step misses by 8.5%, x the rivals' usual step 7.8%, the latter also moved by the bond rate 7.5%, x the rivals' step of last year 8.5%. So this quarter's rival results add something beyond the season.
- **But the lead is not clear of luck:** 1.4 points over the hardest without Redfin, with a 90% range from -1.2 to +3.9.
- **Uneven over time:** up to 2019 it loses to the hardest simple forecast (6.6% against 6.3%), and without the last quarters of the year it is level (6.6% each).

**Does it deserve a fresh test?** Only as a cheap log, one line a quarter, not a new study. It won about 60% of quarters, and "worth building" needs 70%, so a repeat of the past would give caution at best. The rule would have to be committed before Stewart reports in early February 2027. October to December 2026 would then be the first quarter and July to September 2029 the twelfth, printed in November 2029. That holds only if a rival is out in time every quarter. In last quarters of the year this happened in 6 of 13, so 2030 is more likely. It does not raise the word.

## 3. Lines, last quarters and days

- **The same line throughout:** all 31 quarters carry "net premiums written" in the report of the quarter itself. The annual report for 2018 and the notices for the last quarters of 2024 and 2025 show the same figures on the income statement.
- **Last quarters:** none is printed directly in the data; each is the year less nine months. The two notices agree to the thousand (57.813 and 55.399 million).
- **2017 is the weak spot.** Its four first prints add up to 139.4 million, but the year was filed as 138.6, and later reprinted as 140.5. Using the reprinted 2017 for the 2018 forecasts gives 8.8% against 7.7% and 9.1% against 6.6%: skip.
- **Days:** a rival's results notice was out at least 5 days before in every counted quarter. But in 23 of 55 cases the rival's money comes from the full report, filed later than that. The study assumes the notice showed the same numbers. I could not check this: one search at Quartr for Stewart's notice found nothing.

## 4. Was anything chosen after a score?

- **No sign of it.** The scorer and the rules have not changed since their commit, and running the scorer again gives `out_first.txt` exactly. I found no left-over code for another version, and the chosen formula lost.
- **It cannot be ruled out.** The company files were on disk 6 minutes before the rules were committed, and the scorer could have been run in that time. Rules and scorer were saved in the same second; rules, inputs and score were committed within 20 seconds.
- **The freeze says the formula is "kept as in the scout's note".** That is not exact: the scout used total revenue as it stands, the study takes out investment gains and income. The scout's form is shown in the study (9.8%) and is also worse than the simple side.

## Mistakes corrected in results.md

1. Redfin: the script ban and the origin of the file were missing.
2. The extent of rivals' figures taken from later reports was not given.
3. The bond rate is part of the hardest forecast once Redfin is out.
4. The jump of October to December 2024 was put down to the company's expansion. A year later the company said that an accrual for premiums not yet reported had helped that quarter.

## Doubts left

- Rivals' notices against their filings (above).
- "Average of the two hardest" is picked after the score from 147 or 217 forecasts. For the main formula this does not matter: single forecasts also beat it. For the side version it decides between skip and caution.

## Requests

Six Quartr calls, all used, no refusal: list of [results notices](https://web.quartr.com/m/documents/2856464), the notices for the last quarters of [2025](https://web.quartr.com/m/sources/s49799653682) and [2024](https://web.quartr.com/m/sources/s68218848120), a search in the [annual report for 2018](https://web.quartr.com/m/sources/s66362758996), and two searches for Stewart's notices (one failed, one empty). Three were sent in the same message as commands of my own, not alone as asked. No other web request. No forecast for October to December 2026 was worked out.
