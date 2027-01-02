# Reading International (cinemas): quarterly revenue from the cinema chains that report first

*Draft, not yet independently reviewed. Tested on 2 January 2027.*

## Verdict

**Skip.** The cinema chains that report one to five weeks earlier do show which way Reading's revenue is going, but the forecast made from them is hardly closer than a plain average of Reading's own past. Our average miss was 6.8%, the best simple forecast's 7.3%. We were closer in 19 of 35 quarters. "Caution" would have needed a miss at least 10% smaller; it is 7% smaller.

| Quarters outside 2020 to 2023 | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Quarters counted | 35 | 35 |
| Our average miss | 6.8% | 6.7% |
| Hardest simple forecast | half the same quarter of the last three years, half the average of the last four quarters | the same one |
| Its average miss | 7.3% | 7.2% |
| Closer than it | 19 of 35 (54%) | 19 of 35 (54%) |
| Last 8 | 6 | 6 |
| Grade | skip | **skip** |

It is a near miss. Of the 65 simple forecasts, ours would be graded "caution" against 60 and "skip" against 5, and the rule takes the hardest. Against none of them would it be "worth building".

## The words

- **Reading:** a small company with cinemas in the United States, Australia and New Zealand. About half of its revenue is American.
- **Chains:** Marcus (cinemas and hotels), Cinemark and AMC. All are larger, and their results usually come out before Reading's.
- **Simple forecast:** a sum from Reading's own past that anyone can do without looking at the chains.
- **Currency step:** Reading counts in US dollars. When the Australian dollar rises, the same tickets are worth more. Exchange rates are public, so the simple forecasts get this step too.

## The formula

Reading's revenue a year ago x the average growth of the chains that had reported x the currency change on the Australian and New Zealand half.

- **Forecast day:** the day after the last chain that was out at least 5 days before Reading. Middle lead 11 days, from 5 to 33.
- **Growth** is this year over last year as printed in the same report, so accounting changes stay out of it.
- **Chains that had just bought others** were left out: AMC from October 2016 to March 2018, Marcus from January 2019 to March 2020.
- **Marcus's calendar:** its quarters fitted ours only from 2016. Where its quarter was four days longer or shorter than the year before, growth is taken per day.
- **Cinemark** has no value in the data file after March 2026, so the last two quarters use Marcus and AMC only.

## By period

| | Quarters | Our miss | Hardest in that period | Its miss | Closer |
|---|---|---|---|---|---|
| October 2012 to 2019 | 24 | 6.3% | average of two mixes | 4.7% | 8 |
| Since 2024 | 11 | 7.9% | same quarter, last three years, with currency | 10.6% | 7 |
| 2020 to 2023, not counted | 16 | 101% | last quarter, with currency | 110% | 10 |

(Share of the quarter itself.)

- **Before 2020** Reading's revenue was calm, and a plain average was clearly better than the chains.
- **Since 2024** it has jumped by a fifth and more with the big films, and the chains helped. But 11 quarters are too few for a verdict, and choosing the good years afterwards is not a test.
- **In the 12 quarters that moved most** on a year before, our miss was 7.1% against 11.4% for the hardest. The direction against a year ago was right in 27 of 35, and in 10 of 11 since 2024.

## Why it is no better

- **One market's growth is not another's.** Half of Reading's money is earned in Australia and New Zealand, where school holidays and release dates differ.
- **The chains carry other things.** Marcus owns hotels, AMC has cinemas in Europe, Cinemark in Latin America.
- **Reading has been closing and selling cinemas.** Since 2024 our forecast was too high by 4.7% on average (1.5% up to 2019). Nothing was corrected for closures; the simple forecasts carry the same old cinemas in their past.

## Against shorter versions of our own formula

Grade here: **skip**. This comparison never decides.

| Version | Miss |
|---|---|
| Cinemark alone where it was out, otherwise the average | 5.9% |
| The lowest growth among the chains | 6.3% |
| Only the latest chain | 6.5% |
| **Ours** | **6.8%** |
| AMC alone where it was out | 6.9% |
| No currency step | 7.0% |
| Only the first chain | 7.6% |
| Chains kept in despite purchases | 7.7% |
| Marcus alone where it was out | 8.3% |

Marcus, which gives the longest lead, is the weakest guide. Cinemark is the best, but that was seen only afterwards and is no finding.

Three side versions were fixed beforehand and never decide: ours corrected for Reading's recent gap to the chains (6.7%, skip); last quarter x the chains' step since last quarter (5.9%, caution); half ours and half the average of the last four (6.1%, caution).

## Doubts

1. **Marcus in 2017. This could change the grade.** Marcus bought the Wehrenberg cinemas in December 2016. My list of purchases, made from memory, did not mention it. With Marcus left out in 2017 as well, the score is 6.2% against 7.6%, 20 of 33 won, last eight 6: **"caution"**. I kept the first score for two reasons. I found this only after looking for a reason behind our two worst quarters before 2018. And it is not clear that the purchase passes the limit of a tenth that I had set: it adds 6% or 12%, depending on which printed figure for 2016 is used (`frozen_amendment.json`).
2. **Leaving out one quarter** gives "caution" in 5 of 35 cases and "skip" in 30.
3. **The half for Australia and New Zealand** is a fixed round number. Reading's 2014 report shows about half from the US. Later years were not checked. With 40% or 60% abroad, or no currency step at all, the grade stays "skip".
4. **Early hints by Reading.** In some years it sent a notice that its report would be late. The day of that notice counts as Reading's first print. What those notices say was not read.
5. **If chains out only one day before Reading also count,** the score is 6.0% against 7.4%, 22 of 41 won: "caution". The lead is then too short to use.

## What was checked first

- **Results days.** Quartr's dates for Marcus (16 notices since 2023) equal those used. For AMC 28 of 32 since February 2019 are the same day; the other four differ by one or two days, which changes no forecast (`input_notes.json` says one of 32, which is wrong). For earlier years the filing index stands alone.
- **The value in the notice equals the one in the filing:** yes in all four compared to the decimal (Marcus October to December 2024 and January to March 2025; AMC October to December 2025 and April to June 2026). A fifth, AMC January to March 2019, is printed rounded and fits. Cinemark was not compared.
- **Reading's own release:** mostly the report itself, with its notice the same day or a few days later. We use whichever came first.
- **Reading corrected two 2024 reports** in March 2025. Revenue did not change.

## What had been seen before

- **The scout:** Reading's revenue for July to September 2026 and the direction a year earlier, and how far simple forecasts missed on average. No value of a chain. Without that quarter the grade is the same (6.9% against 7.1%, 18 of 34).
- **I** opened no value before the rules were fixed, only dates and line names. From general knowledge I have a rough idea of a few cinema quarters in 2024 and 2025.

## Checks

All 35 forecasts were worked out again with separate code from the two input lists; none differs (`checks.txt`). One main formula was tried.

## Clock (from the commits, UTC, 2 January 2027)

| Step | Commit | Time |
|---|---|---|
| Rules and scorer | 5a422ac | 05:50:44 |
| Inputs | fd053af | 05:51:44 |
| First score, unchanged | 2ea0299 | 05:52:31 |

The steps are in the right order but only about a minute apart.

## Slips

- The purchase by Marcus described above.
- Six Quartr calls were sent in the same message as my own log entry, and not alone as the rules ask. No refusal came. 12 calls were used, the limit.
- The sizes of AMC's purchases and of Movie Tavern were taken from memory and not looked up.

## Sources and their terms

- **data.sec.gov** (US company filings, open data): revenue and filing dates of all four companies. The scout had saved eight files; two more, with older filing dates, were fetched for this test. www.sec.gov was not used.
- **European Central Bank**, daily exchange rates, file already on disk.
- **Quartr** (the owner's subscription, for companies' own past notices): only to check dates and values. No forecast uses it.
- The US box office total was not available to us and was not fetched. Whether it would do better than the chains is not known.

Forecasts of a reported figure, not investment advice.
