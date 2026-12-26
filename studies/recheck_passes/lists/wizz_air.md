# Wizz Air, monthly seats: list written before scoring (26 December 2026)

**Main formula.** Flights this month times last month's seats per flight.

**What is counted.** Months from January 2024 to November 2026 (35), with the last three days of flights left out and filled in from the same weekdays a year earlier times the growth of the last 14 counted days. Recorded: closer in 30 of 35, average miss 0.63% against 3.17%; last 12 months 11 of 12, 0.56% against 3.44%. The script must reproduce this first.

## Shorter forms (grade B)

| | Step taken out | What is left |
|---|---|---|
| B1 | using last month's seats per flight | seats a year ago times flight growth |
| B2 | ever updating seats per flight | flights times the seats per flight of December 2023, never changed |
| B3 | the growth of the last 14 days in the fill-in | missing days filled with last year's flights as they were |
| B4 | the year-ago weekdays in the fill-in | the counted days scaled up to the full month |
| B5 | the fill-in altogether | seats a year ago times flight growth over the counted days, same dates a year earlier |
| B6 | the special fill-in for months whose year-ago flights were under half of 2019's | only matters in 2020 to 2023; printed for all months since 2020 |

"Last month's seats times the change in flights since last month" is the main formula written another way. The Ryanair formula (a year ago, flight growth, average change in seats per flight) is longer than this one, so it is printed for information and not graded.

## Forecasts without the signal (grade A)

The same as in [ryanair.md](ryanair.md): six named in the study, three new ones, each scored plain; with days; with days and Easter; with days, Easter and weekdays. The same harder check is printed, with sizes chosen afterwards.

One difference: Wizz Air's figures on file start in 2019 and most of its comparisons before 2024 touch the pandemic, so the size of the Easter and weekday effects is learned from Ryanair's longer record, again only from months already reported.

The hardest is the one with the smallest average miss over the 35 months, as in the study. If the main formula fails the bar against any other, that is said.

**Not covered.** Wizz Air's comments on seat growth in the coming months ("high twenties" percent) exist for only three months on file, where they missed by 1.8% to 2.6% against 0.0% to 0.6% for the count. Its timetable: nothing on file.

## Numbers already seen before writing this

- The recorded scores, and the table of the main formula by days left out.
- In November, with whole months of flights, the longer Ryanair-style formula missed by 0.82% against 0.47% for the main one.
- Seats per flight moved only between 222 and 230, about 0.5% a month and 0.8% a year.
- I had not seen a score for B1 to B5 on these months, or for any forecast with a calendar step.
