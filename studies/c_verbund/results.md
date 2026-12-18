# Verbund: does Austria's hydropower output forecast Verbund's? (17-18 December 2026)

**Question.** Verbund, Austria's largest power company, reports its hydropower generation 5 to 11 weeks after each quarter. Energy-Charts publishes Austria's hydropower output every 15 minutes, free and without a key. Does Austria's total forecast Verbund's figure?

**Short answer: build with caution.** The forecast misses Verbund's quarterly hydropower output by about 5% on average, against 12% to 14% for the best simple forecasts, and the whole quarter is known the day after it ends. But it wins only about 60% to 70% of quarters in years with normal water. Its big margin comes from very dry or very wet quarters, such as the 2025-26 drought. Three independent reviewers reproduced every number and all three chose "build with caution". These are forecasts of a reported figure, not investment advice.

## Results

Method fixed before any Verbund figure was read (`frozen_choices.json`): Verbund's output a year earlier x growth in Austria's hydro output x the recent drift between the two (average of the last three reported quarters). "Simple forecast" = a forecast from Verbund's own past figures only, such as "same as a year ago" or "a normal year". Nine were tried. The result is shown against the one with the smallest average miss, and against all of them.

| Quarters scored | Won against the hardest | Our average miss | Hardest simple forecast's miss | Fewest wins against any of the nine |
|---|---|---|---|---|
| All, 2016 Q4 to 2026 Q3 | 31 of 40 | 4.9% | 12.4% | 30 of 40 |
| Outside 2020 to 2023 | 18 of 24 | 6.0% | 13.7% | 16 of 24 |
| From 2017 Q4 (avoids the bad 2015 data) | 30 of 36 | 3.7% | 12.7% | 28 of 36 |
| Outside 2020 to 2023, before 2025 | 10 of 17 | 6.3% | 11.4% | 10 of 17 |
| Last 8 quarters | 6 of 8 | 4.6% | 14.3% | 6 of 8 |

- **The link is real.** Growth in Austria's output and in Verbund's has a correlation of 0.97. The rebuilt numbers match exactly, and no forecast used anything published after its date.
- **Why "caution":** outside 2020 to 2023 the result is 18 of 24 against the hardest forecast, but 16 of 24 (67%) against "average of the last four quarters". Leaving out almost any one quarter tips it below 70%. Before the 2025-26 drought it won 10 of 17.
- **Using only the first two months** of the quarter it is much weaker (24 of 40, miss 9.5%).
- **Run-of-river plants alone** do worse than all hydro (miss 7.1%).

## The lead
- Austria's output for the whole quarter is on Energy-Charts the next day. Verbund reports 36 to 79 days after quarter end.
- Verbund publishes no monthly or quarterly hydro figure before its results. In 2018 and 2021 three of its insider notices said in words that water supply had been above average (Q4 2017, Q2 2018, Q3 2021), with no figure. In 2014 and 2015 two notices gave the quarter's water coefficient before results.
- Anyone can read this data, so being accurate is not the same as having an edge over the market (unverified either way).

## Does the figure matter?
Hydropower is most of Verbund's own output. The 2025 annual report says a 1% change in hydro output moves the year's group result by about EUR 14m, roughly 1.3% of 2026 guidance. In the first nine months of 2026 hydro output fell 20%, and the price Verbund got for it fell by EUR 33.8 per MWh. Volume and price each explain about half of the drop in result.

## Limits
- **Energy-Charts' 2015 data is incomplete** (about 25% low all year), which spoiled the forecasts for 2016 Q4 to 2017 Q3 (misses of up to 28%). It hurt the result rather than flattered it.
- **History is today's revised version.** Whether the numbers looked the same at the time is unverified. Saving the live figures from now on will show it.
- **Different coverage.** Verbund's figure includes its Bavarian plants on the river Inn and power it has rights to buy from partners' plants. The Austrian signal includes other owners' plants. Verbund's output was 74% to 87% of Austria's hydro in every quarter from 2016.
- **Release dates** come from Verbund's publication list, which is one day earlier than the press releases for 2014 to 2024. That is the stricter choice, and no score changes.

## Files
`frozen_choices.json`; `get_data.py` (Energy-Charts and press releases); `get_reports.py` (Verbund's 52 reports, from its own publication list); `parse.py` -> `reported.csv`, `reported_running_totals.csv`; `score.py` -> `quarters.csv`, `scores.csv`. Downloaded files stay out of the repository.

## Corrections after the 18 December 2026 audit
- **Why caution, precisely.** The result meets every written bar. It is held at caution under two written protocol rules: the record before the last 8 quarters fell short (10 of 17 outside 2020 to 2023 before 2025: 'record caution and re-score after four more periods'), and against the near-equal 'last four quarters x seasonal share' forecast it wins 16 of 24. 'Leaving out almost any one quarter' overstated it: leaving out one quarter changes the hardest forecast in 7 of 24 cases.
- Two of the nine simple forecasts (seasonal share, anomaly) were added after the first review; against the seven fixed in advance the results are 31 of 40, 19 of 24 and 6 of 8.
- Verbund reports 24 to 79 days after quarter end (half-year results come sooner). The growth correlation is 0.98 from 2017, 0.86 including 2016, which the 2015 data gap distorts.
