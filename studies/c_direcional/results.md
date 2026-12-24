# Direcional: revenue from its unbooked sales and early sales notice (25 December 2026)

**Question.** Direcional builds homes in Brazil. It books revenue as buildings rise, so sold homes wait in an "unbooked sales" balance. Each set of results prints that balance. About two weeks after a quarter ends, an early notice gives its net sales. Do the two together give net revenue before the results?

**Short answer: skip.** The formula fixed beforehand missed by more than simply repeating last quarter's revenue, and won only **10 of 31** quarters.

| Quarters | Our miss | "Same as last quarter" | Won |
|---|---|---|---|
| **Outside 2020 to 2023** | **13.1%** | **11.5%** | **10 of 31** |
| 2015 to 2017 | 19.6% | 13.9% | 2 of 12 |
| 2018 and 2019 | 12.2% | 12.0% | 2 of 8 |
| 2024 on | 6.6% | 8.4% | 6 of 11 |
| Last 8 | 4.5% | 7.4% | 5 of 8 |
| 2020 to 2023 (not counted) | 7.5% | 10.0% | 10 of 16 |

- **Hardest rival:** "same as last quarter", both over all 31 quarters and before the last 8.
- **Lead:** usually 32 days, shortest 16.
- **Direction:** it called the rise or fall from the quarter before correctly in 17 of 31, no better than a coin.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue table was typed. Nothing is fitted.

**Forecast** = share booked x (opening unbooked balance + the quarter's net sales) + last quarter's services revenue, less sales taxes.

"Share booked" is homes revenue over balance plus sales, across the last four quarters.

## Why it failed

The share booked does not hold still. It was about 17% to 29% in 2015, up to 44% in 2020 and about 22% now. A four-quarter average lags behind each turn. Until 2016 services (building for the government) were also about 40% to 76% of revenue, and the formula only carries them forward.

## The other versions

Four versions were tried, all fixed beforehand. Only the first decides.

| Version | Miss (rival 11.5%) | Won | Last 8 |
|---|---|---|---|
| **Four-quarter share (decides)** | **13.1%** | **10 of 31** | 5 of 8 |
| Last quarter's share instead | 9.6% | 17 of 31 | 5 of 8 |
| Last quarter's revenue x growth in balance plus sales | 10.6% | 15 of 31 | 5 of 8 |
| Opening balance alone, no notice | 15.0% | 12 of 31 | 4 of 8 |

- **The notice does help.** Last quarter's revenue x growth in the balance alone misses by 12.4%. Adding the notice's sales cuts that to 10.6% and wins 24 of 31.
- **The second version would have earned "caution"** (miss 16% smaller, just over half won). But picking it now would be choosing the winner after the race. It deserves a fresh test on another builder.

## How fragile is it?

- Leaving out any one quarter, the deciding formula still misses by 0.6 to 2.3 points more than the rival.
- Without all of 2018: 9 of 27, 12.6% against 10.4%.
- Without July to December 2018 (block sale of homes to a property fund): 10 of 29, 12.5% against 11.1%.

## Points settled before scoring

- **First notice.** The company's site lists one for every quarter from April to June 2010. The first one opened (January to March 2013) is dated 3 April 2013. For the first scored quarter it is dated 17 April 2015, 28 days before results. Every scored quarter had its notice in time.
- **Joint ventures.** Projects the company does not control are outside both net revenue and the balance used. Their sales are still in the notice. Notices since late 2023 put them at 9% to 27% of sales; earlier ones do not say, so they could not be taken out.
- **Unusual sales.** Government contracts, land, the sale of a whole company and the 2018 block sale were taken out of net sales. Homes sold to São Paulo city in 2023 and 2024 stay in.
- **2018 accounting.** New rules began on 1 January 2018, but revenue is still booked as buildings rise. The formula won under half the counted quarters both before (2 of 12) and after (8 of 19).
- **Stakes sold in the Riva arm (2025)** were minority stakes; Riva's revenue is still counted in full.

## Weak points

- **A change before scoring.** From October to December 2024 the company stopped printing gross revenue by type. From 2025 on the formula uses the printed net homes revenue instead (`frozen_amendment.json`). Where both can be compared (July to September 2024) they agree: 885.9 and 885.0 million reais.
- **Figures seen.** Reported revenue was in view when that change was made, but no forecast had been worked out.
- **Rounded sales.** Notices from 2015 to September 2018 give sales in whole millions, partly read from charts.
- **Two results dates** (first two quarters of 2020) are taken as the day before the call.
- **Company targets:** none found for revenue in the notices searched.

## MRV

Not tested. The rule was to go on only if this test gave a reason and it was cheap. The formula failed, and MRV needs about 100 more documents and its US arm removed. If anyone tries it, fix the "last quarter's share" version as the deciding one first.

## Checks

- Homes plus services equals gross revenue in all 47 quarters that print it.
- Each report's figures for earlier quarters match the first print, bar three rounding differences of 1 or 2 thousand reais. First prints are used.
- Two forecasts worked out by a second route match the scorer.

## Sources

Direcional's [results centre](https://ri.direcional.com.br/informacoes-financeiras/central-de-resultados/): notices and releases for 2013 to 2026, links and pages in `revenue.csv`, `balance.csv` and `sales.csv`. April to June 2019 was read from [Quartr's copy](https://web.quartr.com/m/documents/4109980). The site's barred `wp-content` folder was never opened. One file server refused its robots file (error 403) and was not used.
