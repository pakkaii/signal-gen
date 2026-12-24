# Chubu Suisan: quarterly sales from Nagoya's fish market counts (24 December 2026)

Independently reviewed: see [review.md](review.md). The reviewer agreed with the verdict.

**Question.** Chubu Suisan sells fish wholesale in Nagoya's city market. The city prints how many yen of fish it sold each month, by name, one to two weeks after the month ends. Does that give the company's quarterly sales before the results?

**Short answer: skip.** The forecast won **14 of 28** quarters outside 2020 to 2023. A pass needs 20. Its average miss equals that of the best simple forecast.

| | Won | Our miss | Hardest simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **14 of 28** | **2.5%** | **2.5%** |
| October 2015 to 2019 | 8 of 17 | 1.3% | 1.4% |
| 2024 on | 6 of 11 | 4.5% | 4.3% |
| Last 8 | 4 of 8 | 4.7% | 4.6% |
| 2020 to 2023 (not counted) | 9 of 16 | 3.8% | 4.4% |

- **The hardest simple forecast** is the average of the same quarter one and two years ago. It was the hardest both before the last 8 and over all 28 quarters.
- **Sales hardly move.** The usual change from a year ago is 2.8% (half the quarters moved less than 1.8%). Our miss of 2.5% is almost as large.
- **The count does carry some news.** It called the direction right in 19 of 28 quarters. That is not enough to beat an average of past years.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any company figure or city count was collected, apart from the few figures listed there. Nothing is fitted.

- **Figure:** net sales of the quarter as first printed, by subtraction from the year to date.
- **Forecast:** the city's yen total for the three months x (reported sales / city total) of the same quarter last year.
- **Sales tax:** no adjustment. Food carried 8% throughout, so it cancels.
- **Forecast date:** the date on the city's page for the last month. The site moved in 2025 and older pages lost their dates, so 25 days after the quarter's end is assumed for 40 of the 44 quarters.

## Why a direct count of its sales does not work better

- **The company sells more and more outside the count.** In the year to March 2015 its wholesale sales were 3% above the city's count without tax. By the year to March 2021 they were 16% above.
- **The 2021 accounting rule hides part of the count.** Fish sold on commission was 17% to 25% of sales. Since April 2021 the company books only its fee on those sales. The city still seems to count the full price (our reading; not confirmed by the city). A change in the mix therefore moves the count and not the sales, or the other way round.
- **So the link between count and sales drifts.** The ratio usually moved about 1% a year up to 2018, but 3% to 5% a year since 2023. That is more than sales themselves usually move.
- **Fish farming feed, cold storage and rent** are only 2% to 6% of sales, so they matter little.

## Other versions

| Version | Won | Our miss | Last 8 |
|---|---|---|---|
| Main form | 14 of 28 | 2.5% | 4 of 8 |
| Last quarter's ratio (plain "last quarter x growth in the count") | 13 of 28 | 3.5% | 4 of 8 |
| Ratio of the last four quarters | 11 of 28 | 2.7% | 4 of 8 |
| Last year's ratio, moved by its latest drift | 13 of 28 | 3.6% | 2 of 8 |
| Main form, without January to March 2024 (the inquiry) | 14 of 27 | 2.3% (rival 2.6%) | 4 of 8 |
| Main form, all forecasts made 35 days after the quarter | 14 of 28 | 2.5% | 4 of 8 |

- **Before 2020** the drift version had a miss of about 1.0% against 1.4%, but won only 10 of 17. It then failed badly.
- **One win more or less changes nothing.** The verdict is six wins short of a pass, and the miss is not smaller. Without January to March 2024 the miss is 9.7% smaller, just under the 10% that "caution" needs.
- **Seen only after scoring:** halfway between our forecast and last year's quarter would have missed by 2.1%. It was not fixed in advance, so it does not count.

## What the company gives away earlier

- **Yearly sales forecast less nine months** pins January to March, but badly: a miss of 6.4% against our 4.1% and 2.6% for the two-year average (7 quarters).
- **Half-year forecasts** existed up to 2019. For July to September they missed by 4.3%, against our 0.9% (4 quarters).
- **Yearly forecast spread by last year's pattern** missed by 3.3%.
- **7 May 2019:** a revised forecast gave the year's exact sales six days before the results. The lead for that quarter is counted to that day.
- **Monthly company notices** since July 2020 print only commissions and bonuses, not total sales. We opened one of about 78.

## Lead

Median 19 days, shortest 12, no quarter without a lead. This is probably understated: the four quarters with a real page date had 28 to 35 days, and dates stored inside older files are mostly 3 to 20 days after the month's end.

## Breaks

- **April 2021, new sales rule.** The company printed both versions that year. Older figures were put on the new basis with a ratio that was public on each forecast date. This touches only 2021 to early 2023, outside the verdict.
- **April 2024, false sales removed.** An inquiry led the company to cut past sales, by up to 4% in one quarter's figure. We score the first printed figure, and use corrected ones as inputs only from the day they were published. The first quarter after that, January to March 2024, was our worst miss (8.0%).

## Checks

- City files: product groups add up to the company's printed total, companies to the market total, and months to the year, in every file with those totals.
- **Revisions:** the yearly files match the monthly files we compared (the last month of each quarter, 2019 to 2025) and the totals printed a year later. All older files were saved again in March 2025, so this cannot prove they are the originals.
- Company figures: each typed figure was found in its document. Seven documents of 2017 and 2018 are images and were read by eye. They agree with the next year's comparatives.

## Weak points

- **Past publication dates are assumed** for 40 of 44 quarters.
- **Some figures were seen first** in search summaries: 25 of the 28 quarters were unseen. On those the score is 12 of 25, with a miss of 2.4% against 2.1%.

## Files

`score.py` makes the forecasts, `out_first.txt` is the first and only main score, `out_day35.txt` the later-date run and `out_side.txt` the checks made after scoring. `printed.csv` lists every company figure with its date and source.

## Sources

- **City of Nagoya:** [yearly](https://www.city.nagoya.jp/kurashi/shisetsu/1037173/1016131/1034822/1016141/1034823/index.html) and [monthly](https://www.city.nagoya.jp/kurashi/shisetsu/1037173/1016131/1034822/1016141/1034825/index.html) market tables. Used under the city's rule for private use. The files and monthly counts stay on the study computer; only fingerprints (`city_fingerprints.json`) and results are published.
- **Chubu Suisan:** its [results documents](https://www.nagoya-chusui.co.jp/ir) since November 2014.
- **Nagoya Stock Exchange:** copies of three corrected documents of [15 April 2024](https://www.nse.or.jp/listing/search/).

Forecasts of a reported figure, not investment advice.
