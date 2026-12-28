# Review of the Alm. Brand weather claims test

**Agreed: build with caution.** Tested and independently reviewed on 28 December 2026. Numbers: `out_review.txt`.

**1. Rebuild.** My own code gives the same storm and rain index for all 64 quarters and the same 19 forecasts. Against the same quarter of all earlier years:

| | Won | Last 8 | Miss | Last 8 miss |
|---|---|---|---|---|
| Points | 13 of 19 | 5 | 0.61 against 0.86 | 0.62 against 0.67 |
| Share of own figure | 12 of 16 | 5 | 26% against 35% | 28% against 31% |

Slopes use only earlier quarters. Every dated claims figure was printed 13 to 56 days after its forecast date, so before the next one.

**2. Claims figures.** Checked on Quartr, all matching `claims.csv`: July to September of 2016 to 2019, and the ten quarters from April 2024 to September 2026.

- *Derived:* yearly 2.2% and 1.5% are printed. They give 3.6 (file: 3.7) and 1.2.
- *2018:* no quarterly report of 2018 is on Quartr. But a deck of 9 January 2019 prints 1.4% for nine months of 2018 and 1.6% for 2017; the file gives the same. So no sign of restating.
- *Restated:* January to March 2024 was 4.2 first, 4.7 from 1 May 2025. With restated figures as the past from July 2025: 12 of 19, last 8: 4, still caution.

**3. Harder simple forecasts.** The list was committed first (7a2c1c1); 36 were scored, 30 of them new.

- Points: same quarter of all years without the dearest quarter ever, 0.80. Ours won 12 of 19, last 8: 4, miss 23% smaller. Caution.
- Own figure: half same quarter of all years, half last 4, 34%. Ours won 11 of 16, last 8: 5, 24% smaller. Caution.
- None gives skip. Removing any one quarter, with the hardest picked again, still gives caution.
- Company storm estimates: one found, for January 2022, not a counted quarter. My search was short. No estimate by the insurance association was found.
- Tryg's old report dates were not checked; the known 2026 one is after our date.

**4. Later recalculation.** It uses measurements, not claims, so I see no unfair help. This cannot be proved: the old values are gone. Gust values of 2018, and rain of 2018, 2019 and April to September 2026, were recalculated after the forecast dates. In 2024 and 2025 nearly all values are as calculated by then. There it won 5 of 8, but the miss is hardly smaller (0.67 against 0.69). That is the main doubt.

**5. Slips.**

- The rain file's day label is one day early. Harmless: 13 of 19, 0.61 with true days.
- results.md said one more win meant a pass. By its own rules it would have been held at caution. Corrected.
- No personal details, private tables or headlines in committed files.
- DMI's terms: "Creative Commons License CC BY 4.0". Copying and commercial use are allowed with credit, a link to the licence and a note of changes.

**6. Live forecast, October to December 2026** (date 3 January 2027, results 28 January):

2.25 + 0.3148 x (storm index - 1.9818) + 0.1461 x (rain index - 4.7627), not below zero.

- 2.25 and the two index averages are those of October 2024 to September 2026. Slopes come from all 43 quarters.
- Indexes exactly as in `build_index.py`, rain labels included. The last rain day (1 January) may be missing on the 3rd; check.
- Hardest rival: average of October to December in all earlier years, leaving out the dearest quarter ever (October to December 2023). Also show the same average with it, and half that, half last 4.
- A company notice of storm costs before 3 January must be given to the rival.

Requests: 7 Quartr calls, 1 search, 2 to DMI.
