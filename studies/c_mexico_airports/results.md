# Mexican airports: airport-charge revenue from passengers and the peso (23 December 2026)

**Question.** OMA, GAP and ASUR are three listed companies that run many of Mexico's airports. Most of their income is **aeronautical revenue**: the charges airlines and passengers pay to use the airport. Do passenger counts and the peso-dollar rate give that figure before the results?

**Short answer: too few quarters for a verdict, for all three.** Outside 2020 to 2023 each has only 11 usable quarters, and our rules need 12. The twelfth arrives in late February 2027, and one re-score is scheduled for 26 February.

| Company | Won, 2024Q1 to 2026Q3 | Last 8 | Our miss | Simple forecast's miss | What February can bring |
|---|---|---|---|---|---|
| **OMA** | 8 of 11 | 6 of 8 | 2.3% | 4.5% | A win could make it worth building; a loss leaves it at caution or lower |
| **GAP** | 7 of 11 | 5 of 8 | 4.3% | 7.0% | Caution at best |
| **ASUR** | 3 of 11 | 2 of 8 | 6.5% | 5.3% | Skip, whatever happens |

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue was read. Nothing is fitted.

- Start from revenue in the same quarter a year ago.
- Multiply by the yearly growth in passengers.
- Multiply by last quarter's yearly change in revenue per passenger. This carries price rises forward.
- Adjust the international passengers' share for the change in the dollar rate.

The simple forecast to beat is "same quarter a year ago times latest growth", one choice for all three. A **win** means our miss was smaller.

**All three together, 2024 on:** 18 of 33, miss 4.3% against 5.6%. They share one economy and one exchange rate, so these are not 33 separate tests. In 2022 and 2023, shown but not counted: 16 of 21, 3.0% against 10.3%.

**Side versions, shown and never chosen:** without the dollar step the three together won 23 of 33, so that step did not help. For ASUR, last quarter's revenue times passenger growth won 7 of 11 with half the miss (3.3%).

## Weak points

- **ASUR's prices jump.** New charges started in January 2024, and the method missed badly in the first quarters of 2024 and 2025.
- **GAP's figure is partly worked out.** GAP prints a total that includes Jamaica. We derived the Mexican part from the yearly changes it prints. With Jamaica added back it matches the printed total within 0.1 million pesos every quarter (reviewer's check).
- **Passengers come from the quarterly reports**, not the monthly notices that came out first. ASUR's monthly file gives identical counts in all 23 quarters. GAP's reprints differ by 0.02% at most. OMA's monthly tables are pictures and were not checked; its April to June 2024 quarter was lost by only 0.03 points and could flip.
- **Some forecast dates are assumed** (the 7th after quarter end): all of ASUR's and two of OMA's. The results come at least 15 days later.
- Some OMA figures had been seen by our idea scout before the method was fixed.

## Checks (independent reviewer)

Rebuilt with separate code: forecasts, scores and the choice of simple forecast all match. At least five revenue and five passenger figures per company match the reports.

## For the February re-score (changes made after the review)

- `score.py` now **stops if any figure is blank**. Before, a missing GAP figure would have counted as a twelfth quarter and a loss. With no argument it still gives exactly `out.txt`.
- **The simple forecast is chosen again with the new quarter included**, as the frozen file says ("over all scored quarters"). In December it was "same quarter a year ago times latest growth" (5.6% average miss). If the choice changes, show both.
- Traffic-report dates for 2026Q4 will be taken as 7 January 2027 unless the pages are fetched again. Results come in late February, so this cannot decide a win.
- It will be worked out after the results, with rules fixed beforehand. It is not a forecast saved in advance.

## Sources

- Revenue and passengers: each company's quarterly reports, read through [Quartr](https://quartr.com/). The link for each revenue figure is in `reported.csv`.
- Dollar rate: European Central Bank reference rates.
- Traffic-report dates: OMA's and GAP's own pages. The passenger table stays on our computer because the airports' site terms allow personal use only.
