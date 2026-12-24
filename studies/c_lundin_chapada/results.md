# Lundin Mining: Chapada mine revenue from its town's copper exports (25 December 2026)

**Question.** Chapada's copper concentrate (crushed, enriched ore) is exported from the Brazilian town of Alto Horizonte. Do the town's monthly exports give the mine's quarterly revenue before Lundin reports it?

**Verdict: skip.** The exports do follow the mine over a year, but not within a quarter. The forecast missed by 22% on average. "The usual tonnes at this quarter's copper price" missed by 13%.

| Quarters | Our miss | "Usual tonnes x price" | Won | "Same as last quarter" | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023 (12)** | **22.4%** | **13.0%** | **6 of 12** | 20.4% | 6 of 12 |
| Last 8 | 28.9% | 11.9% | 2 of 8 | 17.9% | 2 of 8 |
| 2020 to 2023 (16, not counted) | 15.7% | 27.2% | 7 of 16 | 34.3% | 12 of 16 |
| All 28 | 18.6% | 21.1% | 13 of 28 | 28.4% | 18 of 28 |

- **Hardest rival.** It was picked after scoring, from eight written down before, as the rules ask. The two rivals expected to be hardest also beat us: "last quarter's revenue" (20.4%) and "last quarter's revenue x change in copper price" (20.4%, we won 5 of 12).
- **Where it looked good.** In 2020 to 2023 our average miss was much smaller, but those years do not count, and even there it won only 7 of 16.
- **Lead:** usually 19 days, shortest 10, counted from day 15 after the quarter ends (see "Weak points").
- **Direction:** right on up or down in 9 of 12. The hardest rival got 10.

Forecasts of a reported figure, not investment advice.

## How many quarters

**Exactly 12 outside 2020 to 2023, the bare minimum:** October to December 2019, and the 11 quarters from January 2024 to September 2026. July to September 2019 cannot be forecast, because Lundin had printed no earlier figure. Rivals that need a year-ago figure exist for only 11; they were not the hardest.

## The method

Fixed in `frozen_choices.json` and committed before any revenue was collected.

**Forecast** = export dollars of the quarter x (Chapada revenue / export dollars, over the last four quarters).

Three side versions, on the 12 quarters:

| Version | Miss | Won against "usual tonnes x price" |
|---|---|---|
| Main: export dollars | 22.4% | 6 of 12 |
| Export tonnes x copper price | 21.8% | 6 of 12 |
| Export dollars, with repricing of earlier sales | 22.0% | 6 of 12 |
| Last quarter's revenue x growth in export dollars | 28.5% | 4 of 12 |

Other rivals: company guidance x price 15.4%, last quarter's tonnes and gold ounces x prices 21.3%, the same with repricing 22.5%. On the 11 quarters where they exist: a year ago 24.6%, a year ago x latest growth 20.6%.

## Why it fails

- **Over a year it works.** Copper sold was 19% to 22% of the tonnes exported in every full year from 2020 to 2025.
- **Within a quarter it swings from 14% to 32%.** Monthly exports come in rough multiples of 11,000 tonnes, so about three to eight ship lots a quarter. The likely cause is that customs counts a lot in one quarter and Lundin books the sale in the next. The trade data cannot show this.
- **Recent quarters are the worst.** For October to December 2024 we said $193m and the mine reported $121m. For April to June 2026 we said $332m against $219m. For July to September 2026, $371m against $268m.
- **2026 so far:** copper sold is only 17% of the tonnes exported, below any full year. The reason was not found.
- **The metal sold is what matters.** If the tonnes and ounces sold were known, the same method would miss by about 6%. They are printed only with the results.

## How fragile is it?

- **Leaving out any one quarter** never helps enough: our miss stays between 19% and 24%, the rival's between 11% and 14%.
- **Two extra versions tried after scoring** (for information): moving the export window back a month gives 19.9%; carrying half of the last month into the next quarter gives 18.4%. Both won 6 of 12 and lose to the rival.
- **Versions tried in all:** four fixed beforehand, two after.

## The points to settle

- **Previous owner (Yamana Gold).** Decided before scoring: not counted, not even as a side view, because no permitted source was found. The US regulator's documents are barred here. Yamana's files sit on s28.q4cdn.com, which needs the owner's ruling. yamana.com has an expired certificate. CapEdge does not serve direct document links. More early quarters would not repair the recent misses.
- **Early company news.** No revenue by mine came before results.
  - Each January Lundin prints the mine's output for October to December, four to six weeks before results. It is output, not sales; the guidance rival uses it.
  - Since October 2023 it pre-announces repricing of earlier sales, for the whole group only.
- **Yearly guidance** gives copper tonnes for the mine, so it was scored as a rival. It beat us.
- **Gold, repricing and metal streams.** Gold is inside the export dollars. Repricing was tried and made almost no difference. The streams (part of the copper sold at 30% of the market price) are absorbed by the four-quarter ratio.
- **The 2020 stoppage** (27 September to 20 December) falls in the years not counted.
- **Months with no exports** are taken as real zeros: other Brazilian towns have rows in every one of those months.

## Weak points

- **Only today's version of the trade data exists.** Later corrections may be inside it. The tonnes version is less exposed, and it fails too.
- **The publication date is assumed.** A web search summary of the ministry's 2019 calendar says full data follow within 10 days of the monthly briefing. The calendar itself could not be opened (its site did not answer), so day 15 is a cautious guess.
- **October to December of 2019 to 2022** is the full year less nine months, since those reports print only the year.
- **July to September 2019** may include exports from before Lundin took over on 5 July.
- **Three revenue values** (first quarters of 2025 and 2026, third quarter of 2026) were already in the idea's notes, so they were seen before the rules were fixed.

## Checks

- Quarterly revenue, copper sold and copper produced add up to the printed full-year totals for 2020 to 2025. This is a real test only for 2023 to 2025: before that, October to December is itself worked out from the year's total.
- Order kept in the public record: rules and scorer, then inputs, then the first score (`out_first.txt`, unchanged).

## Sources

- **Revenue, sales, output, guidance, dates:** Lundin's [quarterly reports](https://lundinmining.com/investors/financial-reports/) and [news page](https://lundinmining.com/news/). The site has no robots file, and its disclaimer page has no rule against scripts. Link and page per value in `revenue.csv`, with a second link on Quartr.
- **Exports:** Brazil's trade ministry, Comex Stat service, heading 2603 by town. The raw files are not in the repository; the town's monthly rows are in `review_exports.csv`.
- **Copper and gold prices:** World Bank monthly prices, file updated 2 December 2026.
