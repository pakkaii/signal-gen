# Kinross Gold: Paracatu mine's sales from the town's gold exports (25 December 2026)

**Question.** Kinross prints sales for each mine every quarter. Its Paracatu mine in Brazil brought 25% of metal sales in July to September 2024 and 29% a year before. Brazil publishes gold exports by town each month. Do the exports from Paracatu give the mine's sales about four weeks before the results?

**Short answer: skip.** The exports do follow the mine: the average miss is **5.8%**, against 10.3% for the hardest simple forecast. But they win only **8 of 19** quarters. A pass needs 14, and even "caution" needs 10, so this alone makes it a skip. When the mine runs steadily, "same ounces as last quarter, at the new gold price" is already very close. Since 2024 Kinross's own yearly output target has done better than the exports.

| Quarters | Our miss | Last quarter's output x new price (hardest) | Won | Last quarter's ounces sold x new price | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **5.8%** | **10.3%** | **8 of 19** | 10.9% | 12 of 19 |
| 2018 and 2019 | 6.4% | 16.5% | 5 of 8 | 17.7% | 6 of 8 |
| 2024 on | 5.4% | 5.8% | 3 of 11 | 5.9% | 6 of 11 |
| Last 8 | 4.7% | 6.4% | 3 of 8 | 6.2% | 5 of 8 |
| 2020 to 2023 (not counted) | 6.9% | 17.5% | 13 of 16 | 18.1% | 13 of 16 |
| All | 6.3% | 13.6% | 21 of 35 | 14.2% | 25 of 35 |

- **Yearly target:** each February since 2023 Kinross gives an output target for Brazil, where Paracatu is its only mine. A quarter of it, times the gold price, missed by **3.5%** from 2024 on, against our 5.4%. We won 5 of 11.
- **Does the choice of rival matter?** No. Against last quarter's ounces sold, the result would be "caution", but losing to the target takes it down one step, to skip. That rule was fixed beforehand.
- **Lead:** usually 29 days, shortest 19, counting from the 8th of the month.
- **Direction:** it called the rise or fall from the quarter before correctly in 19 of 19. The hardest rival managed 16.

Forecasts of a reported figure, not investment advice.

## The figure

**Metal sales of Paracatu, US$ million,** as first printed in the quarterly report. October to December is the full year less nine months. Scored: January 2018 to September 2026, 35 quarters.

## The method

Fixed in `frozen_choices.json` before any sales figure was put in a table.

**Forecast** = the quarter's export dollars x (sales of the last four reported quarters / their export dollars).

- **Dollars, not kilos.** The kilos are raw bars, and their implied gold content drifts from about 85% to 66%.
- **Four quarters, not one,** because shipping dates make a one-quarter ratio jump.

## Other versions

Five versions in all, counting ours.

| Version | Miss | Against the hardest |
|---|---|---|
| **Our formula** | **5.8%** | 8 of 19 |
| Export dollars as they are | 7.6% | 8 of 19 |
| Exports counted half a month later | 6.3% | 10 of 19 |
| Last quarter's ratio only | 8.2% | 11 of 19 |
| First two months only | 11.7% | 8 of 19 |

None comes near the 14 wins a pass needs. Two of them (half a month later, last quarter's ratio) win just over half with a smaller miss, which on its own would be "caution". They do not change the verdict: only our formula decides, and from 2024 on both also lose to the yearly target (6.0% and 7.9% against 3.5%). Counting exports half a month later does not cut the miss, so a fixed shipping lag is not the problem.

**Ounces instead of dollars** (side view, 2016 on): miss 7.4% against 17.0%, won 17 of 27. From 2024 on: 5.4% against 5.9%, won 6 of 11.

## When does it help?

| Ounces sold, against the quarter before | Our miss | Hardest | Won |
|---|---|---|---|
| Moved 10% or more | 8.1% | 22.5% | 5 of 7 |
| Moved less | 4.5% | 3.1% | 3 of 12 |

It is useful as a warning of a big change, not as a better number in a normal quarter. This split was made after scoring and can only be seen afterwards.

## How fragile is it?

- **Dropping any one quarter** leaves 7 or 8 wins of 18. No single quarter changes the verdict.
- **The smaller average miss leans on one quarter.** In January to March 2018, after a drought stop, the rival missed by 48.5%. Without it: 5.6% against 8.1%.
- **In the middle quarter** we miss by 4.6% and the rival by 3.4%.

## Weak points

- **Shipping dates.** Sales were between 0.90 and 1.31 times the quarter's exports. January to March 2026 missed by 14% and October to December 2018 by 18%.
- **Later corrections to the exports.** Brazil reworks the whole current year every month and fixes it early the next year. We hold only today's version, so the real forecasts might have been worse.
- **2017 inputs** come from the year-ago columns of the 2018 reports.

## Early news looked for

- Titles of all Kinross releases from 2014 to 2026 were read, and likely ones opened. **No output or sales by mine came out before results.** On 1 April 2020 it gave early output for the whole group only.
- Investor slides were checked by search only. Analysts' notes and press interviews were not checked.

## Checks

- **Exports:** all 143 months present, no duplicates.
- **Sales and ounces:** three quarters add up to the printed nine months in every year from 2018 to 2025 (one ounce of rounding).
- **2017 ounces** in the 2018 reports match the releases of the time. Fourth-quarter ounces match the printed ones in the four years checked (2019, 2020, 2023, 2024).
- **Two reports** (July to September 2023 and 2024) had no mine table in the copy read. Sales come from the accounts of the same day, ounces from the releases.
- **Order kept:** rules, then inputs, then first score (`out_first.txt`). No amendment. The inputs' commit note says 27 reports; the right number is 35 documents.
- **Rule slip:** at balanca.mdic.gov.br the robots file timed out, and two more requests went out without waiting for an answer. Those timed out too; nothing was obtained or retried.

## For a live forecast

Not advised. For the record: October and November 2026 exports were US$387m. Results for October to December are expected around 17 February 2027: Quartr lists the call for 18 February, and Kinross usually reports the evening before. The company had not confirmed the date in the papers read.

## Sources

- **Exports:** Brazil's trade service (Comex Stat), heading 7108, town of Paracatu. Its stamp shows October 2026 updated on 6 November and November on 4 December.
- **Figures:** Kinross reports through Quartr and Kinross's own [news releases](https://www.kinross.com/English/news-and-investors/news-releases/default.aspx). Every link is in `revenue.csv` and `guidance.csv`.
- **Gold price:** World Bank monthly averages.
- **Not used:** Kinross's 2015 to 2017 quarterly reports sit on s204.q4cdn.com, which needs the owner's permission. They would only confirm the 2017 inputs.
