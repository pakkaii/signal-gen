# Insteel Industries: quarterly gross margin from last quarter's steel rod price (26 December 2026)

**Verdict: skip.** The formula missed by 2.8 points on average and "same as last quarter" by 3.0, and it won 14 of 28 quarters. That is 7% better; the bar for "caution" is 10%.

**Question.** Insteel makes steel wire products from bought steel wire rod. It charges its oldest stock first, so this quarter's cost was set by rod prices a few months ago. Does the US import price of rod tell the margin before the results?

**Gross margin** is what is left of each dollar of sales after the cost of making the goods: sales less cost of sales, divided by sales.

**Short answer: it sees the big moves but not well enough to use.** The gap between today's rod price and the price when the stock was bought moves with the margin (correlation +0.60). But the average error is still nearly three points, as large as the usual change from one quarter to the next.

| Quarters | Our miss, points | Same as last quarter | Won |
|---|---|---|---|
| **Counted (28)** | **2.82** | **3.02** | **14 of 28** |
| Last 8 counted | 2.47 | 2.48 | 4 of 8 |
| October 2015 to December 2019 (17) | 3.11 | 3.20 | 9 of 17 |
| 2024 on (11) | 2.37 | 2.75 | 5 of 11 |
| Without the seven quarters seen beforehand | 2.83 | 3.09 | 10 of 21 |
| Without October to December 2024 (purchases) | 2.87 | 3.07 | 13 of 27 |
| 2020 to 2023, not counted (16) | 3.17 | 3.53 | 9 of 16 |

**Other forecasts on the counted quarters:**

| Forecast | Miss | Direction right |
|---|---|---|
| **Main formula** | **2.82** | 17 of 28 |
| Same as last quarter | 3.02 | - |
| Main formula with no delay | 3.15 | 13 |
| Obvious: selling price follows steel at once, cost still | 3.64 | 16 |
| Last quarter plus its last change | 4.78 | 12 |
| Obvious: cost follows steel at once, price still | 4.84 | 12 |
| Average of the same quarter one and two years ago | 5.28 | 16 |
| Same quarter a year ago | 5.29 | 19 |

**Does the delay add anything? Not proven.** Our formula with the delay misses by 2.82, without it by 3.15. But quarter by quarter the delayed form is closer in only 13 of 28. Both beat the two obvious versions.

Forecasts of a reported figure, not investment advice.

## The method

**Margin = 1 - (rod cost + other cost) / selling price**, starting from last quarter's margin. Nothing is fitted.

- **Rod part of cost:** 65% to 73% on the counted quarters. The annual report says what a 10% rise in rod would cost; ten times that is the rod bill. We used the latest report printed before each forecast.
- **Delay:** stock divided by last quarter's monthly cost of sales, from the accounts: 1.6 to 3.7 months.
- **Rod cost** moves with the rod price in the months the stock was bought. **Selling price** moves by the dollars of today's rod price change, because the company says its prices tend to follow rod.
- **Rod price:** US customs value per tonne of carbon wire rod, compared country by country so that buying more from a cheap country does not look like a price fall.
- **Tariff:** customs values leave out duty. We added the steel tariff in full by country and day: 25% from March 2018, with exemptions, and 50% from June 2025.

Four versions were fixed beforehand. Only the first decides.

| Version | Miss | Won |
|---|---|---|
| **Main** | 2.82 | 14 of 28 |
| Selling price held | 3.82 | 11 |
| Selling price moved by imported drawn wire | 3.18 | 16 |
| Main formula from the same quarter a year ago | 3.17 | 14 |

**Order:** rules and scorer (6f6a31d), then figures (cec6bde), signal hash and print dates (96345b3), one run, unchanged (`out_first.txt`, 5d2d02d). One amendment was made before the score: some Census files lack a usable country table, so the preliminary table or the national average stands in (`frozen_amendment.json`).

## Looks after the score (they change nothing)

- **Largest third of margin moves (9 quarters):** we missed by 3.7 and last quarter by 6.0, winning 8. These quarters can only be picked afterwards.
- **Without the best quarter,** January to March 2024, the gain is gone: 2.88 against 2.87.
- **Chance:** the gain is 0.2 points, with a standard error of 0.5. It cannot be told from zero.
- **Tariff left out:** 3.07, worse than "same as last quarter".
- **A longer delay does better.** With one more month of stock the miss is 2.53 and we win 17 of 28. That would reach "caution". A shorter delay is worse (3.58 with one month less). We picked this after seeing the results, from nine other lengths, so it does not change the verdict. It is the one thing worth testing on new quarters.
- **Why that may be so:** the company counts its stock against coming shipments, and its figure since the end of 2023 averages 3.0 months against our 2.6. Using its own months did not settle it: on the ten quarters from April 2024 the miss was 2.36, against 2.48 with ours and 2.30 for last quarter. Two of its eleven figures came from search results and were not checked.
- **Largest misses:** January to March 2019 (we said 13.9%, it was 6.3%) and January to March 2025 (8.8% against 15.3%).

## The company's own words

- **Numbers:** we found none for gross margin on the calls from January 2024. In July 2026 the finance chief expected margins "near current levels", which is the same as our hardest simple forecast.
- **Direction:** each call says whether the coming margin should rise or fall. The words were right in 6 of 11 quarters since 2024, our formula in 8. We searched those calls by keyword, not in full. We did not score the calls from July 2021 to October 2023, which fall outside the counted quarters.

## Doubts

1. **Import price is not Insteel's price.** Imports were about 15% and 27% of its rod in fiscal 2024 and 2025. We assume domestic rod follows the landed import price. Import prices are also agreed some months before arrival; we found no usable source for how many.
2. **No price list for its products.** We assume it passes on rod changes in full. In 2019 and fiscal 2026 it did not.
3. **Volume, start-up and closure costs are left out.**
4. **Two rod files are gone** from the Census site (November 2018 and February 2019). We used the month before. With later files in their place the miss is 2.79.
5. **Stand-in tables:** the preliminary country table was used for September 2015, February and November 2016, and March, August and December 2017; the national average for October 2015 (it touches the December 2015 and March 2016 quarters).

## Timing

Forecast date: last day of the quarter. **Middle lead 18 days, shortest 15.** The newest file in print covers the middle month of the quarter, and its cover carries the date.

| Quarter ending | Newest rod file printed | Results | Days |
|---|---|---|---|
| Dec 2015 | 23 Dec 2015 | 21 Jan 2016 | 21 |
| Mar 2016 | 23 Mar 2016 | 21 Apr 2016 | 21 |
| Jun 2016 | 23 Jun 2016 | 21 Jul 2016 | 21 |
| Sep 2016 | 26 Sep 2016 | 20 Oct 2016 | 20 |
| Dec 2016 | 23 Dec 2016 | 19 Jan 2017 | 19 |
| Mar 2017 | 24 Mar 2017 | 20 Apr 2017 | 20 |
| Jun 2017 | 23 Jun 2017 | 20 Jul 2017 | 20 |
| Sep 2017 | 26 Sep 2017 | 19 Oct 2017 | 19 |
| Dec 2017 | 22 Dec 2017 | 18 Jan 2018 | 18 |
| Mar 2018 | 23 Mar 2018 | 23 Apr 2018 | 23 |
| Jun 2018 | 25 Jun 2018 | 19 Jul 2018 | 19 |
| Sep 2018 | 26 Sep 2018 | 18 Oct 2018 | 18 |
| Dec 2018 | October file; date not proven | 17 Jan 2019 | 17 |
| Mar 2019 | January file; date not proven | 18 Apr 2019 | 18 |
| Jun 2019 | 25 Jun 2019 | 18 Jul 2019 | 18 |
| Sep 2019 | 25 Sep 2019 | 17 Oct 2019 | 17 |
| Dec 2019 | 27 Dec 2019 | 16 Jan 2020 | 16 |
| Mar 2024 | 26 Mar 2024 | 25 Apr 2024 | 25 |
| Jun 2024 | 26 Jun 2024 | 18 Jul 2024 | 18 |
| Sep 2024 | 25 Sep 2024 | 17 Oct 2024 | 17 |
| Dec 2024 | 23 Dec 2024 | 16 Jan 2025 | 16 |
| Mar 2025 | 26 Mar 2025 | 17 Apr 2025 | 17 |
| Jun 2025 | 25 Jun 2025 | 17 Jul 2025 | 17 |
| Sep 2025 | 24 Sep 2025 | 16 Oct 2025 | 16 |
| Dec 2025 | 11 Dec 2025 (September file; shutdown) | 15 Jan 2026 | 15 |
| Mar 2026 | 25 Mar 2026 | 16 Apr 2026 | 16 |
| Jun 2026 | 24 Jun 2026 | 16 Jul 2026 | 16 |
| Sep 2026 | 24 Sep 2026 | 22 Oct 2026 | 22 |

The December 2025 date is the web file's own. For the two 2018 and 2019 quarters, the files' inner stamps are 21 November 2018 and 15 March 2019.

## Next

**October to December 2026: 8.5%, against 10.0% last quarter.** For information only, since the verdict is skip. One more month of delay (7.5%) should be scored beside it on the coming quarters. Results are expected on [21 January 2027](https://web.quartr.com/m/events/777982). The finance chief also [expects pressure on margins](https://web.quartr.com/m/sources/s71275976841337763123665).

## Sources and terms

- **Signal:** U.S. Census Bureau, U.S. Imports for Consumption of Steel Products (FT900A), [monthly files](https://www.census.gov/foreign-trade/Press-release/steel_hist.html), read on 26 December 2026. Its policy pages ask to be cited and we found no ban on scripts. The conclusions are ours, not the Bureau's. Its robots file asks for 3 seconds between requests; we waited 10.
- **Tariff dates and rates:** proclamations in the [Federal Register](https://www.federalregister.gov/). That rod still pays 50% after April 2026 is our reading; the product list was not in the text we had.
- **Figures:** SEC company facts (data.sec.gov), first filed values, in `figures.csv`. July to September is the year less nine months. The 20 quarters of fiscal 2015 to 2019 were checked against tables in four annual reports on Quartr and agree.
- **Rod share and calls:** annual reports and calls on Quartr, with a link per row in `rod_share.csv` and `words.csv`.
- **Quarters before October 2015** are not counted: the annual reports we could read start with fiscal 2015.
- **Seen before the rules were fixed:** quarterly margins from October 2024 to June 2025 and October 2025 to June 2026, and the yearly margins of fiscal 2023 to 2025. The yearly ones came from a highlights page opened while looking for the rod sentence; they give July to September 2025 away.
- **Blocked:** usitc.gov refused the robots request (403). We made no other request there. It has reports on delivery times for imported rod.

**Commit names quoted here may have changed on 26 December 2026:** see [the list](../COMMIT_NAMES_2026-12-26.md).
