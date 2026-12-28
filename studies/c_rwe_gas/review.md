# Review: RWE, electricity from its British gas plants (28 December 2026)

**Verdict: agreed, build with caution.** Not investment advice. Numbers: `out_review.txt`.

**1. Rebuild.** Own code from the raw Elexon files gives the same 16 forecasts and 25 rivals (largest difference 0.06 GWh).

| 16 periods | Won | Miss | Hardest rival | Last 8 |
|---|---|---|---|---|
| Share of the period | 12 | 2.5% | 7.2%; with added rivals 6.9% | 5; with added rivals 6 |
| Share of the average period | 12 | 2.5% | 6.5%; with added rivals 6.2% | 5 |

Both measures pass the bar, and both fail with one win flipped. That means caution.

**2. Periods.** Half-years, planned output and its test were fixed at 18:13, before the 19:16 score. That is allowed, but the total reaches 12 periods only through them. The 11 quarters alone won 8 (9 against the added rivals): too few. The 5 half-years won 2 (3): too few. The first half of 2019 was dropped as incomplete, yet its short count still sets the ratio for the second half. This hurts the formula, so nothing was gained.

**3. Lead.** Eight periods have a sheet date, 11 to 32 days after the forecast. They won 6 of 8 (7 against the added rivals), miss 2.1% and 2.4%: too few alone. The frozen rule falls back on the report date, 30 to 61 days, so all 16 count. Quartr holds no such sheet, and its search did not show when they began. No sheet was opened, so that it prints this row is **unverified**. The fastest known sheet came 23 days after the period's end, 11 days after our date.

**4. The break: cause not found, but it is probably on the printed side.**
- The plant list is complete. RWE prints 6,969 MW of British gas plants at the end of both 2024 and 2025. Nothing was sold or added by then.
- A new definition is unlikely. The 2026 half-year report, with the new note, repeats the old figure for the first half of 2025 (10,539).
- The meter fits the plants' plans. In October 2025 it was 1,998 GWh against 1,858 planned, in December 1,776 against 1,764.
- Carbon per printed GWh rose 1.3% to 4.2% in 2025, allowing for rounding. Per counted GWh it was flat.
- I read the 2025 total and the first half of 2026 in the reports. Both are typed correctly.

Since October 2025 the formula won 1 of 4 and missed by 7.2%. The best rival missed by 2.7%. Before that it won 11 of 12.

**5. Rivals.** Eleven more were committed before scoring (b582aff), all British gas output times some RWE share. The hardest takes the last share times its usual seasonal step. The word stays. Plant outage notices and power and gas prices were not scored: the data are not saved and need too many requests.

The bare count's 2.4% flatters it: before 2019 it uses a factor known only in mid-2019. On the 11 quarters it missed by 3.1%, the formula by 2.9%. Since the break it lost all four. So the formula stays the live line, with the bare count beside it.

**6. Before a push.** All seven commits and every file were searched. No personal details, headlines or closed tables were found. Nothing needs to go. RWE's web pages sit only in `data/`, which git ignores.

**7. Live, October to December 2026.** Formula: metered output of the 14 units (negative half-hours as zero) x printed / counted, both summed over October 2025 to September 2026. Rival: British gas output x RWE's July to September share x the mean past step in share from that quarter to the next. Save on 12 January 2027, once 31 December is in the file; Elexon ran 11 days behind on 28 December, and holidays may add days. Last sensible day: 22 January. Expect errors of 4% to 11%.

**Corrected in results.md:** the sheet's content, the advice to use the bare count, the live dates and rival, and the evidence on the break.

**Not checked:** plants left out one by one, the group total, the web dates of the sheets, how far Elexon's first run differs from today's, and the 2024 to 2026 quarterly figures other than those named.

**Used:** 5 Quartr calls and 2 Elexon requests. Nothing was sent to RWE.
