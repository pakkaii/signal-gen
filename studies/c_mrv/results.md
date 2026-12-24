# MRV: revenue from its unbooked sales and early sales notice (25 December 2026)

**Question.** MRV builds homes in Brazil. It books revenue as buildings rise, so sold homes wait in an "unbooked sales" balance, printed with each set of results. Two to three weeks after a quarter ends, an early notice gives the quarter's net sales. Do the two together give homes revenue before the results?

**Short answer: build with caution.** The formula the owner fixed beforehand missed by 6.1% on average. The hardest simple forecast missed by 7.6%. But it won only **18 of 31** quarters (58%), well short of the 70% needed for "worth building".

| Quarters | Our miss | Hardest rival | Won | "Same as last quarter" | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **6.1%** | **7.6%** | **18 of 31** | 7.8% | 19 of 31 |
| 2015 to 2017 | 6.9% | 9.1% | 8 of 12 | 8.8% | 8 of 12 |
| 2018 and 2019 | 6.5% | 7.4% | 3 of 8 | 5.9% | 3 of 8 |
| 2024 on | 5.0% | 6.0% | 7 of 11 | 8.0% | 8 of 11 |
| Last 8 | 5.8% | 6.6% | 5 of 8 | 8.1% | 6 of 8 |
| 2020 to 2023 (not counted) | 4.7% | 7.8% | 12 of 16 | 6.0% | 9 of 16 |

- **Hardest rival:** the same quarter a year ago, times last quarter's yearly growth. Before the last 8 quarters it was "same as last quarter". The verdict is the same against both.
- **Lead:** usually 29 days, shortest 22.
- **Direction:** it called the rise or fall from the quarter before correctly in 21 of 31.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue table was typed. Nothing is fitted.

**Forecast** = share booked last quarter x (opening unbooked balance + this quarter's net sales).

"Share booked" is last quarter's homes revenue over its own opening balance plus net sales. Direcional's form also handles services and sales taxes. MRV prints homes revenue after taxes with no separate services line, so those steps fall away.

## Does it back the hint from Direcional?

Yes, but modestly. There, the last-quarter share looked better only afterwards: miss 9.6% against 11.5%, 17 of 31 won. Here it was fixed in advance and gave the same picture: a smaller miss, just over half won.

| Version (three tried, first decides) | Miss | Won against hardest rival |
|---|---|---|
| **Last quarter's share** | **6.1%** | **18 of 31** |
| Four-quarter share | 8.9% | 14 of 31 |
| Opening balance alone, no notice | 14.4% | 10 of 31 |

The share booked drifts: about 23% in early 2015, 52% in late 2022, 35% in early 2025, 46% now. A four-quarter average lags behind.

## Company targets

MRV gave yearly revenue ranges covering 8 counted quarters (2024 and 2025). Spreading what was left of the year evenly missed by 6.6%; our formula missed by 4.2% and won 5 of 8. The hardest rival missed by 4.4% there, so the edge in those quarters is thin. No range was found for 2015 to 2022 or 2026.

## How fragile is it?

- **One quarter matters.** Without October to December 2019, the lead over the hardest rival shrinks from 19% to 12% (6.2% against 7.0%). That still passes the 10% line, as does leaving out any other single quarter.
- **Two quarters matter more.** Without the rival's two worst quarters against us, it is 6.3% against 6.5%: a near tie. Against "same as last quarter", dropping its two worst still leaves 6.1% against 7.1%.
- **Luck.** Redrawing the 31 quarters at random, the lead over the hardest rival vanishes in 11% of draws and falls below the 10% line in 27%.
- **Without 2018** (new accounting rules): 17 of 27, 5.9% against 8.0%.
- **It runs low** in 20 of 31 quarters. July to September 2026 was a record 3,411 million reais; the formula said 2,877. Right direction, far too small.

## Points settled before scoring

- **US arm.** Bought on 31 January 2020. The homes business is printed without it from January to March 2020, the first quarter it could matter.
- **Other lines.** Sensia is inside homes. Urba (lots, about 1%) is inside until 2020. Luggo (rentals) is outside from 2020 on.
- **Early notice.** One for every quarter scored, at MRV's share. Net sales are printed from April to June 2016. For the five quarters before that, gross sales were cut by the previous quarter's cancellation rate.
- **Joint ventures** are in the sales but not in revenue or the balance.
- **Unusual sales.** Two block sales to São Paulo city (2023 and 2024) stay in. So does a late-2019 sale of rental blocks to a fund, because the notice gave no amount.
- **Sales of customer loans** go mostly to financial results. In 2021 and 2025 they lifted revenue by 26 to 41 million reais a quarter where disclosed. Left in.

## Weak points

- **The meaning of a "sale" changed.** MRV moved in stages to counting a sale only once the bank loan is signed. In late 2025 it also restated two earlier quarters down by 1% and 4%. First prints are used.
- **Read by eye.** Most tables are pictures. The typed figures were compared with the company's own later data file; every gap over 0.5% has a known cause (scope or restatement).
- **Four uncounted figures were worked out**: two revenues by subtraction, two balances from a printed margin (`frozen_amendment.json`).
- **Figures seen.** Homes revenue for six quarters (2024 and later) was in view before the rules were fixed. Without them it wins 13 of 25, 6.7% against 8.0%.
- **Not compared with analysts' forecasts.** This verdict needs an independent review before anything is built.

## Checks

A second route from the input files gave the same 94 forecasts, and two were worked out by hand (`out_checks.txt`). No input rests on a search summary.

## Sources

Notices and releases for 2013 to 2026 from MRV's [investor site](https://ri.mrv.com.br/) document service; links and pages are in `revenue.csv`, `balance.csv` and `sales.csv`. July to September 2026 results were read on [Quartr](https://web.quartr.com/m/documents/3690531). No terms page was found on the site. Its newer file server bars robots and its data service answered 503, so neither was used.
