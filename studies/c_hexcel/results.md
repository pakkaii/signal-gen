# Hexcel: do Airbus and Boeing deliveries forecast Hexcel's commercial aerospace sales? (18 December 2026)

**Question.** Hexcel makes the carbon fibre and composite materials in the Airbus A350, the A320 family and the Boeing 787. Airbus and Boeing publish their deliveries about 8 to 14 days after each quarter; Hexcel reports 6 to 20 days after that. Do the deliveries forecast Hexcel's quarterly Commercial Aerospace sales?

**Short answer: skip.** The forecast lost to simple forecasts almost every time. These are forecasts of a reported figure, not investment advice.

| Quarters | Won against the hardest simple forecast | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| All, 2019 Q2 to 2026 Q3 | 5 of 30 | 40.5% | 11.2% |
| Outside 2020 to 2023 | 3 of 14 | 15.8% | 5.8% |
| Last 8 quarters | 2 of 8 | 18.1% | 5.7% |

Method fixed before any Hexcel figure was read (`frozen_choices.json`): Hexcel's sales a year earlier x growth in deliveries weighted by rough material content per aircraft (A350 x 5, 787 x 1.3, A320 family x 0.3) x the recent drift between the two. Deliveries growth without the drift, the A350 alone and the unweighted count all did as badly (2 to 7 wins in 30 to 34 quarters).

**Why it fails.**
- Hexcel sells material months before an aircraft is finished and delivered, and its customers build up or run down their stocks. In 2024 to 2026 deliveries and Hexcel's sales often moved in opposite directions: in Q2 2024 weighted deliveries fell 17% while Hexcel's commercial sales rose 21%. Hexcel itself blamed "channel destocking" for its weak 2025.
- Outside 2020 to 2023 the growth in deliveries in the same quarter has no link to Hexcel's sales growth (correlation -0.09). Deliveries a quarter or two earlier link only weakly (0.3 to 0.4).
- Boeing held back 787 deliveries for most of 2021 and 2022 while still building them, so deliveries were zero while Hexcel was still shipping.

A better signal would track production, not delivery: Airbus's and Boeing's announced production rates, or the A350 parts flow. None was tested here.

**Checks.** Hexcel's figures were read from its own results releases (52 filings on SEC EDGAR, 2014 to 2026). The figures for 2017 to 2026 were never restated a year later; 2016 was restated in 2017, before the test window. Airbus's split by aircraft family starts in mid-2017, so scoring starts in 2019. Airbus's public date for the quarter's deliveries is assumed to be 10 days after quarter end (seen as 8 to 9 days in 2026; earlier years unverified). Because the failure is large and plain, this test was not given an independent review.

**Files.** `frozen_choices.json`, `get_data.py` (SEC EDGAR, 7 seconds apart), `parse.py` -> `reported.csv`, `score.py` -> `quarters.csv`, `scores.csv`. Delivery counts come from `../c_airbus` and `../c_boeing`.

## Corrections after the 18 December 2026 audit
- No Hexcel year was restated: the reader took 'were 0.9% lower' as an increase, which produced false 'differs' lines for 2017. The verdict is unchanged.
