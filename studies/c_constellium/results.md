# Constellium: the metal price lag line from public aluminium prices (26 December 2026)

**Verdict: build with caution** (24 counted quarters; average miss 8.4m against 16.8m for the hardest simple forecast; closer in 15 of 24, and in 7 of the last 8). **All of the gain comes from 2025 and 2026.** Up to the end of 2024 our formula was slightly worse than a plain price rule (8.1m against 7.5m, 17 quarters).

**Question.** Constellium rolls and presses aluminium. It buys metal, holds it for about two months, and sells at the newer price. When metal rises it gains for a while, when metal falls it loses. It prints that effect each quarter in millions, as "metal price lag". Can we work it out from public prices before the results?

**Short answer: the direction almost always, the size only roughly.** The sign was right in 22 of 24 quarters, and the move against the quarter before in 23 of 24. The size matters only when prices jump, as in 2025 and 2026. In calm years the line is about 10m and a simple rule does as well.

| Quarters | Our miss | Hardest simple forecast | Closer | Share of the line's usual size |
|---|---|---|---|---|
| **Counted, outside 2020 to 2023 (24)** | **8.4m** | **16.8m** | **15 of 24** | **50% against 66%** |
| Last 8 | 9.3m | 34.9m | 7 of 8 | 18% against 66% |
| Without six quarters seen beforehand (18) | 7.9m | 9.2m | 9 of 18 | 61% against 63% |
| October 2016 to December 2019 (13) | 7.0m | 5.9m | 7 of 13 | 59% against 50% |
| 2024 on (11) | 10.0m | 29.8m | 8 of 11 | 40% against 86% |
| 2020 to 2023, not counted (16) | 11.6m | 16.5m | 12 of 16 | 98% against 140% |

Misses are in millions of the reporting currency: euros up to September 2024, dollars after. "Usual size" is the average size of the line without its sign: 11.8m euros, then 52.8m dollars. The two views give the same verdict on the counted quarters.

**The simple forecasts on the counted quarters:**

| Simple forecast | Miss | We were closer |
|---|---|---|
| **Price change x tonnes x a slope learned from earlier quarters (hardest)** | 16.8m | 15 of 24 |
| Same as last quarter | 24.6m | 17 |
| Average of the last four quarters | 24.8m | 16 |
| No lag at all | 25.5m | 18 |
| Same quarter a year ago | 30.9m | 18 |
| Last quarter plus the last change | 33.3m | 14 |

Forecasts of a reported figure, not investment advice.

## The figure
- **Meaning:** metal at today's price less metal at the average cost of the stock, times tonnes sold. [The company's own definition](https://web.quartr.com/m/sources/s79959717187) has stayed much the same since the annual report for 2014.
- **Printed since:** January to March 2013, [by quarter](https://web.quartr.com/m/sources/s50609342229). Results releases we can open start with October to December 2016.
- **Sign:** here plus means profit was raised. Up to 2023 the company's table shows it the other way round.
- **Never announced early,** as far as we found. Guidance leaves the line out, and the outlook in the 2017 releases says the company is unable to forecast it. The one early results notice (February 2021) gives no figure for it. For the calls of April 2024 on we searched the text. *Corrected 26 December 2026 (review): the notice names the lag in a footnote, inside "Other". Calls from October 2022 on can also be read. Our searches returned none from the counted years 2016 to 2019.*
- **Corrections:** in October 2025 the company corrected some quarters of 2024 and 2025. We used first prints. January to March 2025 went from +46 to +39, April to June from -13 to -19.

## The method
**Each month: tonnes x (this month's metal price - average cost of the stock), summed over the quarter.** The stock cost is rolled forward month by month. Nothing is fitted.
1. **Tonnes and months of stock** come from the last results (stock divided by monthly cost of sales, 1.4 to 2.5 months).
2. **Metal price:** World Bank monthly aluminium, in euros for customers outside the United States.
3. **United States share** (32% to 39% of sales): price plus the import duty of 10%, 25% and then 50%, from its legal start day.

| Version, all fixed beforehand | Miss | Last 8 | Closer than the hardest rival |
|---|---|---|---|
| **Main** | 8.4m | 9.3m | 15 of 24 |
| Without the duty | 12.5m | 22.9m | 14 of 24 |
| Prices one month older | 7.3m | 12.3m | 18 of 24 |
| Main times a learned factor | 7.6m (23 quarters) | 11.8m | 17 of 23 |

The month-older version would clear the 70% line. It was a side version, so it does not change the verdict; it is the one to watch on new quarters.

**What the extra signals bring:** stock days take the miss from 16.8m to 12.5m, the duty takes it to 8.4m. Adding the duty to the plain price rule does not help it (18.6m). *Corrected 26 December 2026 (review): most of the first step is not the company's stock days but the shape of the formula. With one flat age of two months and no duty the miss is already 14.4m. With the duty it is 10.0m, against 8.4m with the company's own stock days, and the flat age is closer in 11 of 24 quarters.*

**Order:** rules and scorer first (4b98b35), then the inputs (b3d431f), then one run, unchanged (`out_first.txt`, 93f0a9a). The request log shows every results release was fetched after the first commit. All three commits fall within half an hour. Two lines that stop an error in 2013 were added before the score (`frozen_amendment.json`).

## Doubts
1. **The gain is seven quarters.** From January 2025 metal and the US duty moved more than ever before in the test. If that calms down, this is worth little.
2. **The duty was chosen with hindsight.** The dates and rates are law and were public, but we knew from memory that US prices had followed them.
3. **Other plain rules are as hard or harder.** Tried after the score: a slope on the dollar price change misses by 15.9m overall, and by 8.0m against our 7.9m without the quarters seen beforehand. *Added 26 December 2026 (review): the hardest found, with lag, look-back and slope all learned from earlier quarters, misses by 13.1m. We are closer in 14 of 24. The verdict word stays.*
4. **Delivery premiums are missing.** Nothing free and timely was found. They hurt when they move without the duty.
5. **July to September 2026:** we said -25m, the company printed -4m. This was our largest miss.

**One unusual quarter.** April to June 2026 (+129m) is the largest. Without it: 8.3m against 14.4m, 14 of 23. Leaving out any single quarter keeps our miss between 7.8m and 8.7m, and the rival's between 14.4m and 17.6m.

## Timing
**The forecast is dated seven days after the quarter ends. Middle lead 20 days, shortest 16.** All 24 release dates were read on the releases (`figures.csv`), and results came 16 to 61 days after the forecast. The World Bank publishes in the first days of the month: that is its timetable, not proven by a dated file for each quarter. Exchange rates are daily. Tonnes and stock were printed one quarter earlier. The dates of the annual reports are filing dates.

## Next
**October to December 2026, provisional: about -32m dollars.** December's price and exchange rate are not out, so November's stand in. Each 100 dollars on December's price moves it by about 10m. To beat: the price rule says -23m, last quarter was -4m. Results are expected on [17 February 2027](https://web.quartr.com/m/events/769507). Run `forecast_live.py` again after 7 January with new prices.

**Kaiser Aluminum: no second test.** It prints the same kind of line now, but we found no mention in its documents up to the end of 2021. That leaves at most 11 quarters outside 2020 to 2023. It reported six days before Constellium in October 2026, so its line could serve as a late cross-check.

## Sources and terms
- **Constellium,** results releases from [its site](https://www.constellium.com/news/constellium-reports-strong-third-quarter-2026-results-raises-full-year-2026-guidance) and its file host; a link and page per value are in `figures.csv` and `company.csv`. Its legal notice bars use "for purposes other than to inform the visitor, for one's inner purposes" without permission. The owner ruled this project is private use. The files stay on our computer.
- **[Quartr](https://web.quartr.com/m/documents/1795459):** annual reports and calls, for the company's own past figures only.
- **[World Bank](https://www.worldbank.org/en/research/commodity-markets)** monthly prices, file of 2 December 2026, already in the project. **[European Central Bank](https://data.ecb.europa.eu/)** monthly average rates.
- **Duty:** Federal Register, proclamations of [March 2018](https://www.federalregister.gov/d/2018-05477), [February 2025](https://www.federalregister.gov/d/2025-02832) and [June 2025](https://www.federalregister.gov/d/2025-10524). [April 2026](https://www.federalregister.gov/d/2026-06960) keeps 50%. We found no later change to the general rate.
- **Seen before the rules were fixed:** the lines of 2013 and 2014; July to September of 2025 and 2026; the nine-month totals of both years.
- **Checks:** quarters add up to the printed year for 2013, 2014, 2016 to 2022 and, within rounding, 2023. 2025 differs by 13m because of the corrections. No figure was read from a slide.
- **Weak spots:** five of the twelve US shares, and the history from October 2015 to September 2016, were read in the next year's comparison column. *Review, 26 December 2026: all five shares were found unchanged in the reports of their own years.* January to September 2015 is not available by quarter.
- **Rule slip:** the company's home page and site map were opened before its legal notice.

**Files kept locally (26 December 2026).** Some files named here hold publishers' figures under private-use terms and are not on GitHub; `.sha256` files give their fingerprints. Commit names quoted here may have changed: see [the list](../COMMIT_NAMES_2026-12-26.md).
