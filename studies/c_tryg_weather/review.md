# Review of the Tryg weather claims test

*Started on 2 January 2027. This first version holds only the lists below. They are committed before any of them is scored.*

## Extra simple forecasts (no weather), listed before scoring

All use only figures printed before the forecast date. "Same quarter" means the same calendar quarter of earlier years.

1. Middle value (median) of the same quarter in all earlier years.
2. Median of the last 4, and of the last 8 quarters.
3. Smoothed level: new level = old level + 0.2 (or 0.3) x (figure less old level), starting at the first figure.
4. Season times level: same quarter of all years x last 4 / all quarters; the same with the last 8.
5. Season plus level: same quarter of all years + last 4 less all quarters (and with the last 3).
6. Season plus recent surprise: same quarter of all years + half the average of (figure less its own same-quarter average) over the last 4 quarters.
7. Half the same quarter without the dearest quarter ever, half the last 3, 4, 6, 8 quarters.
8. Same quarter without its dearest and its cheapest year (from 4 earlier years on; before that, all of them).
9. Two halves of the year: average of all earlier January to March and October to December quarters, or of all earlier April to September quarters; the same over the last 4 such quarters.
10. Same quarter over the last 4 and the last 5 years.
11. One third each: same quarter of all years, last 3 quarters, all quarters.
12. Company's expected level, split by season without the dearest quarter ever; half of it with half the last 3 quarters.
13. Year ago, but never more than the same-quarter average of all years.
14. The middle value of all the simple forecasts of the frozen list.
15. For information only, hindsight: the company's split of 40, 10, 20 and 30%, given to all years.

The hardest is the one with the smallest average miss on the counted quarters, for each measure, as in the frozen rules. The average of the two hardest is added, as there.

## Forms of our side, for information only (hindsight: they cannot lift the verdict)

a. Same quarter of all years + weather measured from its own same-quarter average (the tester's afterthought, rebuilt).
b. Same quarter without the dearest quarter ever + the same weather terms.
c. Half of our main forecast, half the hardest single simple forecast.
d. Slopes learned without 2020 to 2023; slopes learned without July to September 2023.
e. Mix factor of 1, of 0.6 and of 0.9.
f. Last 4 instead of last 8 quarters.
g. Slopes learned on figures less their same-quarter average.
