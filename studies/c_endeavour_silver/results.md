# Endeavour Silver: revenue from the ounces sold in its early release (25 December 2026)

**Question.** About a week after each quarter ends, Endeavour Silver (EDR in Toronto, EXK in New York) prints how many ounces of silver and gold it sold. Revenue follows about four weeks later. Do those ounces, at public metal prices, give revenue early?

**Short answer: worth building.** The average miss is **2.8%**, against 14.8% for the hardest simple forecast, and it wins **24 of 26** quarters. Two cautions:

- **It may not last long.** On 16 December 2026 First Majestic Silver agreed to buy the company, with closing expected in the second quarter of 2027. Only one or two more quarters may be reported separately.
- **The early ounces were read in search excerpts,** not on opened pages, for all 26 counted quarters.

| Quarters | Our miss | Last quarter's revenue (hardest) | Won | Last quarter's ounces x new prices | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **2.8%** | **14.8%** | **24 of 26** | 14.7% | 24 of 26 |
| 2015 to 2017 | 2.4% | 11.8% | 9 of 10 | 10.4% | 9 of 10 |
| 2018 and 2019 | 2.4% | 10.1% | 5 of 5 | 14.5% | 5 of 5 |
| 2024 on | 3.3% | 19.8% | 10 of 11 | 18.7% | 10 of 11 |
| Last 8 | 4.4% | 22.3% | 7 of 8 | 17.9% | 7 of 8 |

The other simple forecasts are weaker: a year ago misses by 26.1%, and a year ago x latest growth by 23.0%. From 2020 to 2023 only one quarter could be scored (April to June 2022: 5.4% against 87.3%).

Forecasts of a reported figure, not investment advice.

## Is it really "no lead"?

No. The early releases seen give ounces but no revenue or selling price, so the figure cannot be worked out exactly. It is still close to a count of the answer:

| Counted quarters | Within 1% | Within 2% | Within 5% |
|---|---|---|---|
| Before April 2025 (20) | 6 | 11 | 18 |
| April 2025 on (6) | 0 | 1 | 4 |

**Lead:** usually 28 days, shortest 20. January releases lead by 45 to 60 days, because year-end results come later.

## The figure

**Revenue, US$ million,** as first printed. It was before smelting charges up to 2019 and after them by late 2021 (a 1% to 2% difference). The change falls in 2020 or 2021, outside the counted quarters. In 2025, sales from the Terronera mine before its official start were printed apart and are not included.

## The method

Fixed in `frozen_choices.json` before any table of figures.

**Forecast** = (silver sold x average silver price + gold sold x average gold price) x last quarter's ratio of revenue to the same sum.

**First quarter with ounces sold confirmed in the early release:** April to June 2015, filed 9 July 2015. For January to March 2015 it could not be confirmed.

**Side view, never counted:** five quarters where sold ounces were not fully seen in the early release (January to March 2015, July to September 2017, both quarters of the first half of 2018, April to June 2019). With the ounces printed later: 1.4% against 6.2%, 4 of 5 won.

## Other versions

Four versions in all, counting ours, all fixed beforehand.

| Version | Miss | Won | Miss, last 8 |
|---|---|---|---|
| **Our formula** | **2.8%** | 24 of 26 | 4.4% |
| Ounces x price, no ratio | 3.5% | 24 of 26 | 8.1% |
| Ratio over four quarters | 2.6% | 23 of 26 | 5.0% |
| Last quarter's gap in dollars | 2.6% | 24 of 26 | 3.9% |

## Mines bought, sold and closed

- **El Cubo stopped (end of 2019), Bolañitos sold (January 2026):** no visible harm to the ratio.
- **Kolpa bought (1 May 2025):** it also sells lead, zinc and copper, which the formula's sum leaves out. Revenue went from about 1.00 times ounces x price to 1.14. We missed that quarter by 12.0%, our worst.
- **Since then** the ratio has moved between 1.05 and 1.17, so the miss has grown to 5.4% (5 of 6 won).
- **Without the five quarters of change:** 2.5% against 12.7%, 19 of 21 won.

## How fragile is it?

- **One unusual quarter:** dropping any single one leaves at least 92% won and a miss of 2.9% or less.
- **Silver price jumps:** without quarters where silver rose over 10%, 3.2% against 15.0%, 17 of 19 won. Without any move over 10% either way: 2.9% against 13.9%, 15 of 16.
- **Where revenue moved over 10%:** won 15 of 15.
- **An extra random error of 5%** would still leave about 80% won.

## Weak points

- **How the figures were read.** The company's site blocks our kind of reader, so the early ounces come from search excerpts. Some searches already named the later figure. Seven counted quarters rest on pieced-together excerpts, reposts or a news summary; without them it is 3.0% against 14.7%, 18 of 19 won.
- **Early ounces can change.** Silver sold was later cut by 1.5% (April to June 2025) and 1.6% (April to June 2026). We used the early figures.
- **It leans high:** too high in 18 of 26.
- **The latest quarter missed by 7.9%:** the ratio rose from 1.05 to 1.15.

## Checks

- Quarterly ounces add up to the printed year in all ten years checked, within one ounce (in 2014, 2019 and 2022 one quarter was itself got by subtraction, so revenue there proves nothing). Revenue adds up too, except 2015: 184.2 against 183.6 printed. The cause was not found.
- Two counted-period revenue inputs (July to September 2014 and 2019) are the year less the other quarters. Both fit the growth rate the company printed.
- **Order kept:** rules, inputs, first score (`out_first.txt`), then `checks.py`. No amendment.
- **Rule slips:** requests to different sites were sometimes only a second apart. Early searches, and three later ones, returned excerpts from sites whose robots file bars us. Some counted early ounces come from excerpts of MarketScreener, which refused our own request. No refused page was requested again.

## For a live forecast

October to December 2026: the early release should come around 8 January 2027 (going by past years; not confirmed). Multiply ounces x average prices by **1.152**. Silver averaged US$57.0 in October and US$47.4 in November, so revenue may move a lot. Before relying on this, ask Endeavour Silver for permission to read edrsilver.com and check the 26 early releases.

## Sources

- **Revenue and final ounces:** Quartr copies of the results releases for every fourth quarter and from 2022 on; otherwise search excerpts of the company's SEC filings, pages not opened. Links are in `revenue.csv` and `ounces.csv`.
- **Release dates:** the SEC's list of filings (data.sec.gov).
- **Prices:** World Bank Pink Sheet, updated 2 December 2026.
- **Takeover:** [news release of 16 December 2026](https://web.quartr.com/m/documents/5531573), page 4.
