# Mid-America Apartment Communities (MAA): do Zillow asking rents forecast its lease pricing? (18 December 2026)

**Question.** MAA owns about 100,000 apartments across the US Sunbelt. Each quarter it reports "blended lease rate growth": how much rent on new and renewed leases rose against the lease before. Zillow publishes a free monthly index of asking rents by city about 16 days after each month. Does Zillow's index, averaged over MAA's 12 largest cities, forecast MAA's figure?

**Short answer: skip.** It followed the 2021-22 rent boom, but has lost to simple forecasts almost every quarter since. These are forecasts of a reported figure, not investment advice.

| Quarters | Won against the hardest simple forecast | Our average miss (points) | Hardest simple forecast's miss |
|---|---|---|---|
| All, 2020 Q2 to 2026 Q3 | 14 of 26 | 1.23 | 1.85 |
| Outside 2020 to 2023 | 2 of 11 | 0.84 | 0.51 |
| Last 8 | 0 of 8 | 0.92 | 0.28 |

Method fixed before MAA's history was read (`frozen_choices.json`): MAA's blended growth fitted to the year-on-year change in Zillow's rent index, equal-weighted over Atlanta, Dallas, Charlotte, Tampa, Austin, Orlando, Raleigh, Nashville, Houston, Phoenix, Jacksonville and Charleston, using only earlier quarters. A version fitted on quarter-to-quarter changes did worse (1 of 11 outside 2020 to 2023).

**Why it fails.**
- MAA's blended figure dips every fourth quarter (few people move in winter) and about half of it is renewals, which rose 4% to 6% a year even when asking rents fell. Zillow's smoothed asking-rent index has neither pattern. "Last quarter plus the usual change between those two quarters" misses by half a point; the rent index misses by almost a point.
- In 2021 and 2022 the two moved together (both near 15% to 18%), which is where all the wins come from.
- MAA itself reports the next month's pricing in each release (for example October's in the Q3 release) and gives quarter-to-date pricing at investor conferences, so there is little left to forecast.

**Data and limits.** MAA's figures were read from 53 of its results releases on SEC EDGAR, 2014 to 2026; the measure is reported from 2018 (under the name "combined" until 2021, "effective blended" from 2025, net of concessions). The Q4 2018 figure was never given at the time and is left out. Zillow's index (all homes, smoothed, metro) was downloaded once; its history is today's revised version and its terms ask for credit to Zillow. The 12 cities are MAA's largest markets from memory (unverified), equal-weighted. Not independently reviewed, as it does not pass.

**Files.** `frozen_choices.json`, `get_data.py`, `reported.csv` (each figure with its release), `score.py` -> `quarters.csv`, `scores.csv`. Rent data from Zillow (credit: Zillow Group, Zillow Observed Rent Index).

## Corrections after the 18 December 2026 audit
- Why skip and not caution: the smaller overall miss comes entirely from 2021-22; outside 2020 to 2023 and in the last 8 quarters it misses by more. Only 11 quarters fall outside 2020 to 2023.
- MAA's figures were typed by hand from the saved releases (66 releases, 2010 to 2026; the measure exists from 2018). The new-lease side output named in frozen_choices.json was not produced.
