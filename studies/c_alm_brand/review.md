# Review of the Alm. Brand weather claims test

*Being written, 28 December 2026. So far done: the score was rebuilt with my own code and agrees. The list below was written and committed before any of its forecasts was scored.*

## Further simple forecasts (none uses weather)

"Past" means every quarter printed before the forecast date, January 2016 onwards. Fewer years than asked: use those there are.

1. Same quarter, last 2, 3, 5 and all years; each also without the single dearest quarter among all past ones ("no top").
2. All past quarters: average, average without the dearest, middle value; last 5, 10, 12 and 16 quarters. Same quarter, middle value of all years.
3. Smoothed average (new = old + a x miss, a = 0.1, 0.2, 0.3), started at the first figure.
4. Half and half: same quarter of all years with each of: all quarters, last 4, last 8, last 12, a year ago, last quarter. Same quarter of 5 years with all quarters.
5. Season as a ratio: last 8 (and last 4) x same-quarter average / average of all past.
6. Winter (October to March) and summer (April to September) averages, all years.
7. Printed normal, newest by date, with the quarter's own normal once printed: half and half with same quarter of all years, and with all quarters.
8. Yearly guidance left over: 4 x printed yearly normal less what the year has already brought, divided by the quarters left, not below zero. Also half and half with same quarter of all years. (For January to March it equals the normal.)
9. Normal corrected for past error: printed normal x (average of all past / average of the printed normals in force then).
10. A notice of storm costs by the company, or an estimate by the Danish insurance association, printed before the forecast date: the association's sum in kroner is not a percentage of this company's premiums, so it counts only if the company's own share was in print too. Otherwise it is reported in words.
11. Tryg's report: only if printed before our date.

Shown but not rivals: the yearly normal with a split printed only in October 2025; a level picked by looking back.
