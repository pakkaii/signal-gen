# Toho: do its monthly box office notices forecast the revenue of its cinemas?

*Draft, not yet independently reviewed. Tested 27 December 2026.*

## Verdict

**Worth building.** Our forecast of Toho's quarterly cinema revenue missed by 2.3% on average. The hardest simple forecast that ignores the notices missed by 11.0%. Ours was closer in 33 of 38 quarters (87%) and in 7 of the last 8. It was ready 30 to 40 days before the results.

**Most of this is arithmetic.** Toho adds up its ticket sales every month and publishes the total. Ticket money is most of cinema revenue. The rest is food, drink, advertising and similar income, which follows visitors closely. A pass therefore means the notices can be turned into the revenue line to within about 2% to 5%. It does not mean we know something other readers of the notices cannot work out. The use is practical: the figure is known a month early, and it often differs a lot from last year or from Toho's own yearly outlook. Whether the share price already reflects it was not tested.

**A shorter form does better, so our extra steps do not earn their place.** Last quarter's revenue times the change in takings since last quarter missed by 1.7%. A live forecast should use that one.

## What was tested

- **Company:** Toho (9602, Tokyo), Japan's largest film company. It owns the TOHO Cinemas chain.
- **Figure:** revenue of the cinema business, one printed line inside the film segment. It was 27% of group revenue in the year to February 2026 and 34% in the year to February 2019. It excludes sales to other parts of the group and consumption tax.
- **Running totals:** the papers print this line from 1 March onwards, so quarters 2, 3 and 4 are one paper's total less the one before.
- **Signal:** the monthly notice of box office takings at the group's cinemas. It is admission money with consumption tax and without shop sales.
- **Quarters counted:** 38. They run from December 2012-February 2013 to September-November 2019 (28), and from March-May 2024 to June-August 2026 (10).
- **Quarters left out:** any with a month in 2020 to 2023. Two straddle the line (December 2019-February 2020 and December 2023-February 2024). With them the score is 35 of 40, 2.3% against 10.8%.

**Formula, fixed before any revenue figure was read:** the same quarter's revenue a year ago, times the growth in the three months' takings without consumption tax. Growth is the rate each notice prints. That matters because the notices added two associated companies' cinemas in June 2015, and the printed rate compares like with like. Nothing is fitted.

## Results

Average miss, as a percentage of the reported figure:

| Forecast | All 38 | 2013-19 (28) | 2024-26 (10) | Last 8 | Our wins (38 / last 8) |
|---|---|---|---|---|---|
| **Our formula** | **2.3** | **1.3** | **5.0** | **3.7** | |
| Toho's yearly outlook applied to last year's quarter, blended with last quarter and year ago (hardest) | 11.0 | 11.5 | 9.8 | 11.8 | 33 / 7 |
| Average of the last four quarters x season x ticket price | 11.1 | 11.3 | 10.3 | 11.6 | 29 / 4 |
| Average of the same quarter in the last two years | 11.8 | 11.5 | 12.5 | 14.1 | 31 / 6 |
| Last quarter and year ago, averaged | 13.0 | 14.1 | 10.0 | 11.5 | 33 / 7 |
| Same quarter a year ago | 13.2 | 13.6 | 12.1 | 13.1 | 33 / 6 |
| Yearly outlook less what is done | 14.7 | 14.1 | 16.3 | 19.4 | 33 / 8 |
| Average of the last six quarters | 16.0 | 16.3 | 15.4 | 17.6 | 34 / 7 |
| Year ago x latest growth | 18.5 | 19.8 | 14.9 | 16.6 | 36 / 7 |
| Last quarter | 20.9 | 21.3 | 19.7 | 22.5 | 36 / 8 |
| Growth in Toho's other notice (films it distributes) | 27.5 | 24.4 | 36.1 | 36.6 | 36 / 8 |

All the simple forecasts are in `out_first.txt`.

**Second grade, against shorter forms of our own formula: skip.**

| Version using the notices | All 38 | 2024-26 | Last 8 | Wins against the hardest simple forecast |
|---|---|---|---|---|
| Our formula | 2.3 | 5.0 | 3.7 | 33 / 7 |
| **Last quarter's revenue x change in takings, tax ignored** | **1.7** | **2.0** | **1.6** | 33 / 7 |
| The same without tax (side version) | 1.6 | 2.0 | 1.6 | 33 / 7 |
| Average of our formula and that one (side version) | 1.5 | 3.1 | 2.1 | 33 / 7 |
| Our formula plus the latest drift (side version) | 1.7 | 2.9 | 2.7 | 33 / 6 |
| Our formula without the tax step | 2.5 | 5.0 | 3.7 | 32 / 7 |
| Our formula from the first two months only | 6.5 | 7.7 | 5.4 | 24 / 5 |

Our formula beat the second row in only 17 of 38 quarters and 3 of the last 8. The last row is known about two months before the results.

## Where it is weak

- **March 2024 to February 2025: our formula was 7% to 11% too low, and lost 3 of 4 quarters.** At the end of February 2024 Toho bought Tokyo Rakutenchi, a cinema and property company. Its cinemas were already in the notices, but their revenue was not yet in Toho's accounts. We flagged this before scoring and did not correct for it. Without those four quarters the score is 32 of 34, 1.5% against 11.9%. Whether the purchase explains the whole gap was not checked.
- **It still leans low.** Seven of the last eight forecasts were below the reported figure, by up to 8%. Revenue per yen of takings has kept rising, by about 4% to 5% on the year in the last three quarters. The version that starts from last quarter corrects itself: its last ten misses go both ways and none is above 6%.
- **2020 to 2023** is not counted. There our formula missed by as much as 9%, in the spring of 2022, just after a new accounting rule began.

## How solid it is

- **One win flipped:** still worth building.
- **Any one quarter removed:** our miss stays between 2.1% and 2.4%, the hardest simple forecast's between 10.3% and 11.3%.
- **Big moves:** in the 12 quarters that changed most on the year, we won all 12, with 1.3% against 20.5%.
- **Harder simple forecasts built afterwards:** we joined every pair and every three of them. The best pair missed by 10.0%, and we won 34 of 38 against it. The best three missed by 9.3%.
- **Size of misses:** 29 of 38 within 3%, 34 within 5%, worst 10.9%.
- **Accounting:** each paper's printed growth rate agrees with the figure first printed a year before, in every year where a rate is printed. So the cinema line was not regrouped, even when the segments changed in March 2025.

**Main doubt:** the past year's revenue per yen of takings can step when Toho buys or sells a cinema company, changes ticket prices or gains from a new accounting rule. Such a step cost 7% to 11% once.

## Timing

The third notice came out 30 to 40 days before the results, usually 36. Every date is in `timing.csv` and comes from Toho's own news list, not from a timetable. We used only what was in print five days before the results. Toho sometimes raises its company-wide outlook early. The two early notices, of 7 October 2014 and 27 September 2016, give no figure for the cinema line.

**Side score, for information:** film distribution plus cinemas together. We missed by 6.9% against 11.8%, and won 23 of 33. The year to February 2026 is left out because Toho regrouped its distribution line.

## Next live forecast

**September to November 2026.** Toho's own calendar gives the results date as **14 January 2027**. All three notices are out: 9 October, 12 November (corrected on 17 November) and 9 December. The base quarters are on file too, so everything needed is in hand. No forecast has been saved. It should be made with the shorter form, with our fixed formula shown beside it.

## Sources and terms

- **Toho** (www.toho.co.jp): the robots file is open to all. The terms are ordinary copyright wording: copying without permission is an infringement "except where the law allows it" (our translation). They do not mention scripts. The owner's ruling on private use covers this. Tables stay on this computer; only scores, dates and fingerprints are published (`fingerprints.csv`).
- **What was read:** 169 monthly notices, including one correction, 70 results papers and 47 slide decks. Every one was saved without a refusal, 10 seconds or more apart. Sixty of the notices came from the older study's folder. Quartr was not used.
- **Unverified:** the ticket prices of 1,800, 1,900 and 2,000 yen used in some simple forecasts are from memory. The dates of the 2023 and 2026 changes and the 2026 range of 2,000 to 2,200 yen are in Toho's papers. None of this enters our formula.

## Order of work and slips

- **Commits (UTC, 27 December):** rules and scorer 14:59; inputs 15:38:39; first score 15:38:43.
- **Slip:** the inputs and the first score were committed four seconds apart, where the rules ask for real time between them. The code was not touched in between, and the fingerprints show which inputs were used.
- **Before the rules were fixed,** 13 results papers and four slide decks were on disk. They were read only with every digit hidden. No revenue, growth or outlook figure was seen, so there is no score "without quarters seen before". Git cannot prove this.
- **Versions using the signal:** 9, all fixed beforehand. `extra.py` came after the score.

Forecasts of a reported figure, not investment advice.
