# Tryg: weather claims from Danish gusts and rain

**Final word: skip.** *Tested and independently reviewed on 2 January 2027.*

The reviewer rebuilt the index, every forecast and the score with separate code: same numbers. 24 more simple forecasts, listed before they were scored, make the test slightly harder: 0.78 against 0.64 points, 8 of 27 won. Still skip. See `review.md`.

**Corrections, 2 January 2027 (review):**

- **The company's split by quarter was in print earlier than stated.** "Found in full only from April 2025" is wrong. 40% for January to March was printed on [20 April 2023](https://web.quartr.com/m/sources/s72962159109), 20% for July to September on [13 October 2023](https://web.quartr.com/m/sources/s74687891741), all four shares on [23 January 2025](https://web.quartr.com/m/sources/s48918677116). With the right dates that simple forecast still misses by 0.89, and the score does not change.
- **"Stormy quarters were the worst" is true only beside the simple forecast.** Our own miss was the same, 0.82, in the 9 stormiest and the 9 calmest quarters. The simple forecast was much better in the stormy ones (0.37 against 0.88).
- **The figure for July to September 2024 holds about 59 of its 178 million kroner from earlier quarters** ([report](https://web.quartr.com/m/sources/s53947520001)). Without them: still skip.
- **Winter damage is part of the company's line** ("storm, cloudbursts, natural perils and winter"). Our index has no snow or frost. That was decided beforehand, but it is a fourth reason why the formula does less well here.
- **The first score was saved one second after the inputs were committed,** so in one go, not as a separate later step. The rules were committed about three minutes before the inputs.
- **Rain days:** the weather office's rain label is one day early (found in the Alm. Brand review), so each quarter's rain includes the first day of the next. Still before the forecast date.

## Verdict

**Skip.** Danish gusts and rain do not forecast this insurer's weather claims better than simple averages. Our average miss was 0.78 percentage points. The hardest simple forecast missed by 0.66. Ours was closer in only 9 of 27 quarters. In the last three years it did worse still.

The weather is not useless: stormy quarters do cost Tryg more. But most of that is the season, and the average of the same quarter in earlier years already holds the season.

## What was tested

Tryg is the largest insurer of this group of tests, active in Denmark, Norway and Sweden. Each quarter it prints **"Weather claims, net of reinsurance (%)"**: what storms, cloudbursts and winter damage cost it, as a percentage of premiums, after its own insurers (reinsurers) have paid their part. Large single claims have a separate line. The figure averaged 1.8% in the counted quarters and moved between 0.6% and 4.0%.

Percent was chosen over kroner before the rules were fixed, because the company about doubled in those countries in April 2022.

**The signal is not new.** It is the storm and rain index built on 28 December 2026 for Alm. Brand, another Danish insurer, where it ended in caution. Its thresholds and its weights by population were left as they were. Nothing was tuned for Tryg.

**The formula, fixed beforehand:** average claims of the last 8 quarters, plus a slope times (storm index less its average over those 8), plus the same for rain. Slopes come only from earlier quarters.

- **Norway and Sweden** are left out and carried at their average level. To my general knowledge Norway's station data need a registered key, and sign-ups are not allowed. Neither office was contacted.
- **The purchase of April 2022** (Codan Norway and Trygg-Hansa): from then on the Danish index is multiplied by 0.74, because Denmark fell from 59% to 44% of premiums. Simple forecasts also got averages of later quarters only.
- **Forecast date:** the 3rd day after the quarter. Tryg reported 6 to 23 days after that date in the counted quarters, usually 8.

**Counted:** 27 quarters, 2016 to 2019 and January 2024 to September 2026. 2014 and 2015 serve for learning only, 2020 to 2023 for learning and shown apart.

## Result

| | Ours | Hardest simple forecast | Won | Last 8 |
|---|---|---|---|---|
| Miss in points, 27 quarters | 0.78 | **0.66** | 9 of 27 | 3 of 8 |
| the same, as a share of the average level | 43% | 36% | | |
| Miss as a share of the quarter's own figure, 20 quarters of at least 1.0% | 32% | 34% | 9 of 20 | 3 of 8 |
| the same, 27 quarters of at least 0.5% | 60% | 47% | 11 of 27 | 4 of 8 |

Both measures say skip.

- **The hardest simple forecast** in points is the average of two simple ones, as named beforehand but picked afterwards. The hardest single one does nearly as well: half the same quarter of all earlier years, half the last 3 quarters (0.68). Against it ours won 12 of 27, still skip.
- **Others, in points:** same quarter of all years without the dearest quarter 0.69, same quarter of all years 0.75, average of all quarters 0.88, last 8 quarters 0.89, year ago 1.05, last quarter 1.06.
- **The company's own expected level** (500 million kroner a year, later 600, now 800), split by season, missed by 0.89. Its split by quarter (40, 10, 20 and 30%) was found in full only from April 2025.

**The last three years apart** (2024 to 2026, 11 quarters): ours 0.85, hardest 0.59, won 3.
**2016 to 2019** (16 quarters): ours 0.74, hardest 0.66, won 6.
**2020 to 2023** (16 quarters, not counted): ours 1.07, hardest 0.82, won 6.

**Second grade, shorter forms with the weather** (they do not change the verdict): storm alone 0.71, the plain fitted line 0.74, without the 0.74 factor 0.79, a steeper storm index 0.82, rain alone 0.89. None beats the simple forecasts in points. By share of own figure the plain line does better (27% against 34%, won 13 of 20), but it was not the main formula.

## Checks after the score

- **Stormy quarters were the worst.** In the 9 quarters with the most storm ours missed by 0.82 and the fixed rival (0.68 above) by 0.37; ours won 1.
- **Removing any one quarter** never changes the word. The same holds without the quarter partly seen before, and without the first four quarters after Tryg bought Alka (November 2018).
- **The storm index does follow the claims:** correlation 0.59 over 51 quarters, and 0.47 once the usual season is taken out. Rain: 0.22 once the season is taken out.
- **An afterthought, tried once:** same-quarter average plus the weather terms misses by 0.66, no better than the hardest simple forecast.

## Why it works less well than for Alm. Brand

My reading, not proven:

1. Denmark is less than half of Tryg since 2022. Storms in Norway and Sweden are invisible to our index. Tryg itself names storm Amy (Norway, October 2025) and storm Johannes (Sweden and Norway, December 2025).
2. The average of the last 8 quarters carries old expensive quarters along. Tryg's cheap quarters of 2025 and 2026 came in below it.
3. Tryg's reinsurance cuts off big events: a maximum of 300 million kroner for each event in 2023, with extra cover once the year's sum is high.

## Doubts

1. Whether the Danish files were downloadable in this form in 2016 to 2019 is not proven (see the Alm. Brand study). This could only flatter our score.
2. Early storm cost notices: three searches on Quartr found none for a counted quarter. Press releases outside Quartr were not searched. Such a notice would only help the rivals.
3. Quarterly premiums were not collected for every quarter of 2015 to 2019. The company-level rival then uses the newest premium at hand, up to a few percent off.
4. Dates of Alm. Brand, Topdanmark and Gjensidige were not checked one by one. By the scouts' dates they report after Tryg, and nobody reports by the 3rd day.
5. Three of the counted figures (October to December 2017, April to June and July to September 2025) come from the year-ago column of the next year's report. In the quarters read twice, this column showed the first figure.
6. A model with Norwegian and Swedish weather was not tested. This verdict is on Danish weather only.

## What was seen before the rules were fixed

- From one report opened for its layout: July to September 2021 and 2020, nine months of both, and the year 2020. None is counted.
- From the scout's note: July to September 2024 (178 million kroner), a year earlier, yearly sums of 2019 to 2023, and the expected level. The first is a counted quarter. Without it: 10 of 26, 0.77 against 0.67.
- From the Alm. Brand study: which quarters were stormy for that insurer.

## Slips

- Twice a Quartr call shared a message with another call. The first went with a shell command. The second went with a search that Quartr rejected because it was too long.
- 27 Quartr calls instead of about 25.
- Inputs and first score were committed within the same minute. The rules were committed before any counted figure was collected, apart from the one in the scout's note.

## Data and terms

- **Weather:** Danish Meteorological Institute (DMI), Creative Commons BY 4.0. Credit: DMI. Files of the Alm. Brand study, read there, not downloaded again. `check_inputs.py` rebuilt the index from the daily files: no difference.
- **Claims, dates, expected level, premiums by country:** the company's reports and decks, read through Quartr, with a link for each quarter in `claims.csv`. Example: [0.8% for July to September 2026](https://web.quartr.com/m/sources/s72571729625). The printed yearly figures agree with the quarters within 0.05 points. In 2022 the gap is 0.18, because the company grew during the year.
- No website was contacted by script. Tryg's own site was not opened.

## Times (computer's clock, 2 January 2027, UTC)

Count 11:15 (35fe681), rules and scorer 11:16 (905d747), inputs 11:19 (0884cb6), first score 11:19 (851e056), checks 11:20.

*Forecasts of a reported figure, not investment advice.*
