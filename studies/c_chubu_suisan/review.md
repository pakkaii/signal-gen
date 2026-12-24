# Independent review: Chubu Suisan, net sales

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023 unless stated. City counts were read from the local files only; none is printed here.

## Verdict: skip. Agreed.

| | Won | Miss, ours v average of one and two years ago | Last 8 |
|---|---|---|---|
| Main form | 14 of 28 | 2.54 v 2.54 | 4 of 8, 4.74 v 4.65 |

## 1. Rescoring

All 44 quarters give the same forecasts, simple forecasts, company forecasts and actuals as `out/periods.csv`, apart from rounding. The side forms agree too (13, 11 and 13 of 28). The hardest simple forecast is the same before the last 8 and over all 28.

## 2. Inputs against the documents

- **City files:** all 52 fingerprints match. I read the raw files again with my own code, and all 155 months equal the working table.
- **Company figures:** 120 of 129 were found by script in the document they are credited to. The other nine are company forecasts on pages that are pictures. I read those pages, and all nine are right.
- **7 May 2019 notice:** read; it gives 40,956 for the year, the same as the results six days later.
- **Not checked:** whether the city changed old files before saving them all again in March 2025.

## 3. Was everything public on the forecast date?

- **Dates are assumed for 40 of 44 quarters, and it does not matter.** With every forecast made 15, 20, 30, 35 or 36 days after the quarter the score is the same, 14 of 28, 2.54 v 2.54.
- The corrected company figures of April 2024 are used only from the day they came out.

## 4. Order of work

- Rules and scorer at 19:52:14, inputs at 20:18:37, first score at 20:18:49, side runs after that. Later variants were kept out of the verdict.
- Four quarters were known beforehand from search summaries, and this is disclosed. Three count. Without them: 12 of 25, 2.37 v 2.08, still skip.

## 5. The form and the April 2021 break

- **The form is a fair first choice.** It keeps last year's sales per yen of the count. The link drifts by 3% to 5% a year lately, more than sales move, so no simple ratio does better. None of the side forms passes or reaches caution.
- **The break touches only 2020 to 2023,** outside the verdict. The link between old and new rules uses only figures public on each date. Without it that period would be far worse for both sides (7 of 16, 6.91 v 7.20, instead of 9 of 16, 3.83 v 4.42).

## 6. Fragility

| Test | Won | Miss |
|---|---|---|
| One, two, three more wins | 15, 16, 17 of 28 | still skip: the miss is not 10% smaller |
| Without January to March 2024 | 14 of 27 against the two-year average | 2.34 v 2.60 |
| The same, against a year ago (harder there by a hair) | 15 of 27 | 2.34 v 2.59 |
| Without our three worst misses (picked after scoring) | 13 of 25 | 1.98 v 2.32 |
| Every forecast 1% higher | 16 of 28 | 2.58 v 2.54 |
| Every forecast 1% lower | 11 of 28 | 2.95 v 2.54 |

- **A pass is out of reach** (20 wins needed).
- **Caution is nearer than the study says.** January to March 2024 followed the inquiry into false sales. Without that one quarter our miss is 9.7% smaller than the hardest rival's, and caution needs 10%, with half won. That test was planned beforehand but is not the verdict, and it still falls short.

## 7. Sentences in results.md to correct

- "One win more or less changes nothing. ... the miss is not smaller." Add: leaving out January to March 2024 alone makes the miss 9.7% smaller, just under the 10% needed for caution.
- "Past publication dates are assumed for 40 of 44 quarters." Add: any day from 15 to 36 days after the quarter gives the same score.
- "Without the two quarters around the 2024 inquiry: 14 of 27." Only one of the two counts in the 28; the other is in 2023.
- "They agree with the next year's comparatives" is true of the sales figures. The company forecasts on those pages have no such check, but I read them and they are right.
- I found no wrong number among those I checked.

## 8. Caveats that must be printed

- The city's count carries some news (direction right in 19 of 28), but not enough to beat an average of past years.
- The link between count and sales has drifted more since 2020, so older results say little about today.
- Three of the 28 quarters were partly known beforehand.
