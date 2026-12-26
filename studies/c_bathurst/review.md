# Independent review: Bathurst Resources (26 December 2026)

**Agree: skip.** The frozen formula, rebuilt from the raw customs files, gives the same score: 9 of 15, 17.4% against 17.9%.

**The line found afterwards is real.** Bituminous coal plus the large confidential rows equals reported export sales within 1 thousand tonnes in **24 of 24 quarters since September 2020**. Five of those (2020 and 2021) had never been tabled by the tester. It is an exact count of the same ships, so its worth is only the days it comes early.

## 1. The verdict

- Point 19 is applied correctly: main formula against the hardest forecast that does not use customs data. Skip there; the second grade is skip too.
- Leaving out one quarter: skip 13 times, caution twice. March 2024 on two months: skip.
- I added three rivals. A third each of year ago, last quarter and the yearly-forecast share misses by 16.9%, so the tester's bar was not too hard.
- "Three months in print" (10 quarters) is under 12: too few for a verdict. If the rival is picked again there, it is 6 of 10, 7.7% against 13.7%.

## 2. The match

**Plain rule:** gross weight at "Christchurch Seaport (Lyttelton)", three months of the quarter, code 2701.12 (bituminous coal), plus every row "Confidential items" (9809000000) above 5,000 tonnes. Nothing else, no ratio.

| Quarters | How many | Within 1 kt | Average gap |
|---|---|---|---|
| Sep 2018 to Jun 2020 | 8 | 3 | 16.3% |
| Sep 2020 to Dec 2021 (new; June 2021 report not on file) | 5 | 5 | 0.1% |
| 2022 and 2023 | 8 | 8 | 0.1% |
| Mar 2024 to Jun 2025 | 6 | 6 | 0.1% |
| Sep 2025 to Sep 2026 (confidential rows) | 5 | 5 | 0.1% |

- **Built in? No.** The 5,000 tonne line was committed (e9e4f00) before any tonnage was tabled. Any line from 1 to 36 thousand tonnes picks the same 28 rows. Leaving out "other coal" was chosen after the results, but there are only two coal lines, and 13 of the 24 quarters lie outside the ones it was found in.
- **Why the early quarters are poor:** mostly cut-off dates. In two pairs of neighbouring quarters (Sep/Dec 2019, Mar/Jun 2020) the whole gap is one listed cargo that the company counted in the other quarter. The pair sums agree. March 2019 stays unexplained: nothing comes back in the next quarter. Two cargoes of the other exporter under the wrong code would fit, but that is a guess.
- **The risk that remains:** a cargo loaded at a quarter end can fall on the other side. It has not happened in the 24 quarters since, but one such ship is about a fifth of a quarter.

## 3. Timing decides its worth

| Third month out 5 or more days before the report | Quarters |
|---|---|
| December quarters | 0 of 6 |
| Other quarters, 2018 to 2023 | 4 of 9 |
| Other quarters, 2024 on | 9 of 9 (5 to 10 days) |

If this holds, three coming quarters in four have the full count. December never does.

**Filling the missing month** (customs data only, 43 quarters since 2016, miss on the whole quarter):

| Fill | All | December |
|---|---|---|
| Average of 12 months (frozen) | 16.2% | 16.6% |
| Last quarter / 3 | 17.0% | 13.8% |
| Same month last year | 20.9% | 16.3% |
| Month before | 23.6% | 22.3% |
| Number of cargoes known, x 52 kt | 3.7% | 2.8% |

Simple fills are no better than the simple forecasts of sales. **Counting coal ships would solve it**, if the ships could be told apart: 17 of 58 months since 2022 also had a cargo of the other coal line. The last row uses the customs rows themselves as the count, so it is a best case. No port-call source was opened or checked.

**First prints: not tested.** The files were saved on 21 November 2026. Dates inside them show that a month is written again until about three and a half months after it ends. Everything to July 2026 is final. Only September 2026 rests partly on provisional data (August and September), and it matches. How much a first print moves is unknown. Nor is it proven that the port file appears on release day: the saved release pages list other files only. The October file was up within two days.

**Value side: no fresh idea with longer lead.**
- By title and date, the list has 16 half-year and full-year results (February 2019 to August 2026), 23 to 40 days after the customs release. Only 8 lie outside 2020 to 2023: too few.
- The quarterly report prints export tonnes and revenue first, about four weeks before those accounts.
- Since July 2025 customs hides the value of these cargoes. No accounts were opened.
- Tonnes x coal price for quarterly revenue is possible, with the same 5 to 10 days. Revenue is already in the tester's table, so it could only be tested on new quarters.

## 4. next_frozen.json

Sound in its main rule. It should be read with these points, written before any new data. The file itself is unchanged.

1. **Save the customs file on the day it appears** and score that copy. Without this the live test repeats the main doubt.
2. **"Out" means the port file could be downloaded**, not the release date.
3. **A quarter that breaks the match still counts.** The stop rule applies from the quarter after.
4. **The 12 quarters start with December 2026** and include the December ones, so the last report is due around October 2029.
5. **Keep the 12-month average for a missing month.** Last quarter / 3 looks better for December, but only after looking.
6. **Print the three-month quarters apart**, as a second line, not as the verdict.
7. If a coal ship can only be guessed to be Bathurst's, do not use it.

## 5. Seen beforehand

The tester lists ship counts in words for 11 quarters, 7 of them in the last 8. Those counts x 52 thousand tonnes miss reported sales by only 9.1%, so treating these quarters as partly seen, and the cap at caution, is right. The formula does not use them.

**Missed by the tester:** `inputs_notes.json` says no outlook for a single quarter was found in the reports. The report of April 2022 gives one for the next quarter. That quarter is not counted, so no score changes. I found no other in a keyword search of the reports and presentations.

## 6. What gives the company's table away

Nothing was rewritten.

- **History, 2604550, `out_first.txt`:** signed misses for all 15 quarters. With `signal.csv` they give reported tonnes almost exactly. **Settle before any push.**
- **Now and in history, `out_first.txt`:** the "leave one out" lines. Subtraction gives the size of each quarter's miss to about 1.5 points, without the sign. Cut these too if the owner wants none.
- **`inputs_notes.json`:** two average cargo sizes (December 2018 and December 2023), which with a ship count give a rough quarter.
- **`results.md`:** "about 260 thousand tonnes" mixes one past figure with the yearly forecast; not solvable alone.
- **The finding itself:** anyone can now add up the public rows and get sales since late 2020. Those are Stats NZ's figures under an open licence.
- Commit messages, `out_checks.txt`, `requests_log.csv` and the fixed hashes give nothing away.

## 7. Source check

Export tonnes read by me in the reports for all 15 counted quarters and four earlier ones: all agree with the tester's table. Four quarters add up to the printed year for the years to June 2019 and June 2025.

I saw the tester's local tables, and compared customs value with reported revenue in my head for two quarters of 2022. The five new quarters come from reports already on disk. No web page and no Quartr call was used.

Forecasts of a reported figure, not investment advice.
