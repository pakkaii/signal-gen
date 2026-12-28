# Review: RWE, electricity from its British gas plants (28 December 2026)

**Agreed: build with caution.** Not investment advice. Numbers: `out_review.txt`.

**1. Rebuild.** Own code from the raw Elexon files gives the same 16 forecasts and 25 rivals (within 0.06 GWh).

| Miss as share of | Won | Ours | Hardest rival (with added rivals) | Last 8 |
|---|---|---|---|---|
| the period | 12 of 16 | 2.5% | 7.2% (6.9%) | 5 (6) |
| the average period | 12 of 16 | 2.5% | 6.5% (6.2%) | 5 (5) |

Both pass the bar and both fail with one win flipped: caution.

**2. Periods.** Half-years and planned output were fixed at 18:13, before the 19:16 score. Allowed, but only they lift the count past 12. The 11 quarters alone won 8, the 5 half-years 2: each too few. The first half of 2019 was dropped as incomplete, yet its short count still sets the next ratio. That hurts the formula.

**3. Lead.** Eight periods have a sheet date, 11 to 32 days after the forecast. They won 6 of 8, miss 2.1% and 2.4%: too few alone. The frozen rule falls back on the report date (30 to 61 days), so all 16 count. Quartr showed no such sheet and not when they began. No sheet was opened, so that it prints this row is **unverified**.

**4. The break: cause not found, probably on the printed side.**
- RWE prints 6,969 MW of British gas plants at the end of both 2024 and 2025: no plant sold, added or missed by then.
- The 2026 half-year report, with the new note, repeats the old figure for the first half of 2025. A new definition is unlikely.
- The meter fits the plants' plans: 1,998 GWh against 1,858 in October 2025, 1,776 against 1,764 in December.
- Carbon per printed GWh rose 1.3% to 4.2% in 2025; per counted GWh it was flat.
- I read the 2025 total and the first half of 2026 in the reports: typed correctly.

Since October 2025 the formula won 1 of 4 against the draft's rivals and missed by 7.2%; the best added rival missed by 2.7%. Before that it won 11 of 12.

**5. Rivals.** Eleven more were committed before scoring (b582aff): British gas output times some RWE share. The word stays. Outage notices and power and gas prices were not scored: not saved, too many requests.

The bare count's 2.4% flatters it: before 2019 it uses a factor known only in mid-2019. On the 11 quarters it missed by 3.1%, the formula by 2.9%. Since the break it lost all four. The formula stays the live line, the bare count beside it.

**6. Before a push.** Every file and commit was searched: no personal details, headlines or closed tables. Nothing needs to go. RWE's web pages sit only in `data/`, which git ignores.

**7. Live, October to December 2026.** Formula: metered output of the 14 units (negative half-hours as zero) x printed / counted, both summed over October 2025 to September 2026. Rival: British gas output x RWE's July to September share x the mean past step in share from that quarter to the next. Save on 12 January 2027, once 31 December is in the file; holidays may add days. Last sensible day: 22 January, as the fastest known sheet came 23 days after the period's end. Expect errors of 4% to 11%.

**Changed in results.md:** the sheet's content, the bare-count advice, live dates and rival; evidence on the break added.

**Not checked:** plants left out one by one, the group total, the sheets' web dates, Elexon's first run against today's, other 2024 to 2026 figures.

**Used:** 5 Quartr calls, 2 Elexon requests, none to RWE.
