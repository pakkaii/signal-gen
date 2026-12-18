# More airlines on Eurocontrol's daily flight counts (17 December 2026)

**Question.** Eurocontrol's free daily file forecasts Ryanair's guests and Wizz Air's seats. Does the same method work for other listed European airlines?

**Short answer.** Only for Icelandair, and only just. Three independent reviewers checked the work; the numbers below include their corrections. These are forecasts of reported figures, not investment advice.

| Airline | Figure | Won / scored | Our average miss | Hardest simple forecast | Recent months | Verdict |
|---|---|---|---|---|---|---|
| Icelandair | Monthly passengers | 15 of 20 | 1.58% | 4.34% | 8 of 12 | Build with caution |
| Finnair | Monthly passengers | 17 of 35 | 3.02% | 2.98% | 8 of 12 | Skip |
| Norwegian | Monthly passengers, without Wideroe | 13 of 33 | 2.65% | 2.71% | 5 of 11 | Skip |
| TUI | Quarterly tour-operator customers | 7 of 11 | 2.57% | 3.43% | all 11 are recent | Too few quarters |
| Jet2 | Half-year passengers | 3 comparisons | not scored | not scored | none | Not testable yet |

All rows are outside 2020 to 2023 and use what was public the day before the release. "Won" means closer than the hardest of six simple forecasts, such as "same as a year ago" or "same growth as last month". The bar is 70% of at least 12 periods and 8 of the last 12 months.

**Method.** Passengers a year ago x growth in flights x recent drift in passengers per flight. For Icelandair, Finnair and Norwegian this was fixed in `frozen_choices.json` before any figure was parsed (by local file times only: the folder was not committed at that point).

## Icelandair
- With the last three days left out it won 16 of 20 (miss 1.95%) and 8 of the last 12. With five days left out, 15 of 20 but 7 of 12.
- Releases come 6 to 8 days after month end, so the whole month's flights are known 5 to 7 days before.
- **Real link:** in 5,000 random reorderings of the flight growth, none did as well. The chance of 15 or more wins in 20 by coin toss is 2%.
- **Fragile result:** 8 of 12 is the minimum. The other two formulas fail (12 and 9 of 20). To May 2026 it won 12 of 14; from June to November it won 3 of 6, with a miss of 2.78% against 2.62%.
- **Revenue is a different matter.** In July to September 2026 passengers fell about 3% and passenger revenue rose 11%, because fares rose.
- The count includes domestic flights, as does the reported figure, and possibly some cargo and charter flights (unverified).
- Seven early figures were read by eye from tables that a script could not read, or that use points as thousands separators; they are in `score.py`. Three release dates (January to March 2024) are assumed.

## Finnair and Norwegian
Both lose because the share of seats filled, and the mix of short and long flights, move more than the number of flights. Finnair added 59,100 passengers to its January to November 2024 figures in December 2024; a reviewer re-scored with the corrected base and it still fails (17 of 35, 3.14% against 3.08%). Two Norwegian months (January 2025, May 2026) and some of 2021 to 2023 could not be read from the reports; they cannot change the verdict.

## TUI
- The first version compared with two simple forecasts only and looked like 2.6% against 4.8%. With all six, the gap is 2.57% against 3.43%. Against average growth over four quarters (3.46%) it won 6 of 11.
- Flight growth alone was not fixed in advance. The formula fixed for the other airlines missed by 2.94% and won 5 of 11.
- Figures for July to September are only printed to 0.1 million, so they are good to about 0.7%. Two early 2024 quarters are midpoints of what rounding allows.
- Eurocontrol changed which airlines count as TUI during 2026. Growth is taken inside one file, but January to March 2026 could not have been forecast exactly this way at the time.

## Jet2
Flown passengers are published for half years only, and flight counts start in January 2023. Flights rose 13%, 7% and 6% in the last three summers, passengers 11%, 6% and 9%. The passenger figures come from search results (unverified).

## Files
`frozen_choices.json`, `get_data.py`, `get_fin.py`, `get_nor2.py`, `get_tui.py` (downloads), `parse.py` -> `reported.csv`, `check_figures.py`, `score.py` -> `scores.csv` and `forecasts_*.csv`, `tui.py` -> `tui_quarters.csv`. Downloaded releases stay out of the repository.

## Corrections after the 18 December 2026 audit
- **TUI changed from promising but too few quarters to not testable.** No form was fixed for TUI before scoring. The form fixed for the other airlines wins 5 of 11 quarters (2.94% against 3.43%); flight growth alone (7 of 11, 2.57%) was picked after the fact. Seven simple forecasts were scored, not six.
- **Icelandair stays build with caution** under the written protocol rule that one flipped period failing a bar holds a result at caution (8 of the last 12 becomes 7 of 12).
- Norwegian January 2025 is scored, taken from the year-ago column of the January 2026 release; only May 2026 is missing among recent months.
