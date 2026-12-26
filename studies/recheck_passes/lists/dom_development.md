# Dom Development: what will be scored (written before scoring, 26 December 2026)

**Main formula:** flats handed over in the quarter x (revenue of the last four quarters / flats handed over in them) x (flat prices six quarters ago / their average seven to ten quarters ago).

**Counted:** 31 quarters outside 2020 to 2023, last 8 = October 2024 to September 2026. Inputs, dates and formula as in `c_dom_tvs_hypoport`.

## Shorter forms that still use the flat count (grade B)

| Code | Step taken out |
|---|---|
| B1 | No price step |
| B2 | No four-quarter average: last quarter's revenue per flat, with the price step |
| B3 | Neither of the two: last quarter's revenue per flat, no price step |
| B4 | Revenue per flat of the same quarter a year ago instead of the average, no price step (last year's revenue x growth in flats) |
| B5 | B4 with the price step |

The study's own side form "year-ago revenue per flat x its latest yearly change" is longer, not shorter. Shown, not counted.

## Forecasts that do not use the flat count (grade A)

The study's four: last quarter; year ago; year ago x latest growth; average of the same quarter one and two years ago.

| Code | Forecast | Free step added |
|---|---|---|
| A1 | Last quarter | Flat prices |
| A2 | Last quarter | Usual step between these two quarters (average of the last two years); with and without prices |
| A3 | Year ago | Flat prices |
| A4 | Year ago x latest growth | Flat prices |
| A5 | Average of one and two years ago | Flat prices |
| A6 | Average of the last four quarters (our formula with the count taken out) | with and without prices |
| A7 | Last four quarters added up x this quarter's usual share of a year (last two years) | with and without prices |

Left out: working days. Flats are handed over when buildings are finished, so a day more or less has no fixed effect.

## Numbers already seen

- Main: 28 of 31, miss 8.04 against 31.04; last 8: 6 of 8, 10.00 against 18.35.
- B1: miss 7.56 (last 8: 6.42). B3: 11.06 (11.91). B4: 9.42 (5.37); main wins 17 of 31 and 3 of the last 8 against it.
- The four simple forecasts: 78.06, 31.04, 50.57, 31.64.
- **So grade B is known to be below "worth building" before scoring** (B1 has the smaller miss). B2, B5 and A1 to A7 had not been seen.

## How the grades are worked out

- **Hardest** = smallest average miss over all counted periods. The study's own way (smallest miss on counted periods before the last 8) is shown too. If the two pick different forecasts, the lower grade counts.
- **Won** = our miss is strictly smaller. An exact tie is not a win; where two forms are the same in some periods, the count without ties is shown beside it.
- **Worth building:** at least 70% won, at least 5 of the last 8, and a smaller miss both overall and in the last 8. **Caution:** miss at least 10% smaller and at least half won. **Otherwise skip.** Fewer than 12 periods: too few.
- **Fragility:** leave out each counted period in turn, pick the hardest forecast again, and grade again (last 8 = the last 8 that remain).
