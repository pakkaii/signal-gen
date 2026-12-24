# China Longyuan Power: quarterly revenue from its own monthly output notices (25 December 2026)

Independently reviewed: see [review.md](review.md). The reviewer rebuilt the score, found no input errors and agreed with the verdict.

**Verdict: build with caution**, by the rule fixed beforehand. It is a weak caution: the formula won only **4 of the 11** quarters since 2024, and its average miss there was larger than a simple forecast's. Do not use this exact formula live.

**Question.** China Longyuan owns one of the world's largest wind farm fleets. A few days after each month it says how much power it made from wind, coal and solar. Does that give the quarter's revenue before the results?

| Quarters | Our miss | Same quarter a year ago | Won | Year ago x latest growth | Won |
|---|---|---|---|---|---|
| **Counted (outside 2020 to 2023)** | **7.4%** | **9.1%** | **26 of 40** | 9.1% | **24 of 40** |
| 2012 to 2019 | 4.3% | 8.5% | 22 of 29 | 6.8% | 20 of 29 |
| 2024 on | 15.8% | 10.6% | 4 of 11 | 15.2% | 4 of 11 |
| Last 8 | 19.0% | 11.9% | 3 of 8 | 19.3% | 3 of 8 |
| Counted, without 2026Q3 (partly seen) | 7.5% | 9.3% | 26 of 39 | 9.1% | 23 of 39 |
| 2020 to 2023 (not counted) | 10.3% | 12.3% | 7 of 16 | 9.6% | 7 of 16 |

- **Hardest simple forecast:** "same quarter a year ago", by a hair, over all counted quarters. The shared scorer picks "year ago x latest growth". The result is caution against both: 65% and 60% won, where a pass needs 70%.
- **In the last 8 quarters** an even simpler forecast, the average of the same quarter one and two years ago, missed by 8.4%. We missed by 19.0% and won 2 of 8.
- **Lead:** 14 to 81 days, middle value 28.5. No quarter lacked a lead.
- **Direction:** right side of the year-ago figure in 34 of 40.

Forecasts of a reported figure, not investment advice.

## The figure and the formula

Fixed in `frozen_choices.json` before any revenue table was read.

- **Figure:** group revenue as first printed, without service concession construction revenue. That item is bookkeeping equal to its own cost, and is printed apart. Coal trading is not printed each quarter, so it stays inside coal.
- **Basis:** the Hong Kong papers (international standards) throughout.
- **Forecast:** for wind, coal and the rest (mostly solar): year-ago revenue x growth in own output x last quarter's yearly change in revenue per unit of power ("drift"). Then add up. Nothing is fitted.
- **Why this form:** wind and its price mix are seasonal, so the year-ago quarter is the base.
- **Coal plants sold in 2024:** the simple forecasts leave coal out from October 2024 too, so they know about the sale.

## What went wrong: one quarter hits four

October to December 2024 wind revenue was RMB 9,550m, against 6,639m a year earlier, on the same output. The yearly paper prints it in several places, so it is not a misreading. About RMB 380m comes from restating the first nine months for a purchase. I found no explanation in the paper for the rest. (Coal also brought in RMB 261m that quarter with no output, which the formula cannot see.)

It spoils that quarter (35% too low) and three later forecasts that use it: 45% too high, 31% too high and 27% too low.

| Without | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| October to December 2024 | 6.7% | 8.5% | 26 of 39 |
| It and the three forecasts that use it | 4.4% | 6.4% | 23 of 36 |

Leaving them out is hindsight, and even then the formula stays under 70%. For 2024 on without those four, it only ties with the rival: 5.05% against 5.04%, 3 of 7 won.

## Side versions (three; they cannot change the verdict)

| Version | Miss | Won v year ago | Won v year ago x latest growth | Last 8, v same two |
|---|---|---|---|---|
| **Main** | **7.4%** | **26 of 40** | **24 of 40** | 3, 3 |
| Without the drift | 5.1% | 31 of 40 | 28 of 40 | 5, 5 |
| Last quarter's revenue per unit | 6.0% | 31 of 40 | 24 of 40 | 6, 5 |
| No split by type | 7.3% | 29 of 40 | 27 of 40 | 4, 3 |

The version without the drift is the interesting one: it would have met the bar. But it was picked out after the score, wins exactly 70% against one rival, and won only 5 of 11 since 2024 against the two-year average. It can only be tested on new quarters.

## Timing

Every notice and every results paper carries a date and time on HKEXnews. All are in `timing.csv`.

| Quarter | Lead in days (shortest, middle, longest) |
|---|---|
| January to March | 16, 19, 21 |
| April to June | 34, 44.5, 54 |
| July to September | 14, 19.5, 23 |
| October to December | 63, 74, 81 |

**Early news:** two profit pre-announcements (January 2022, a rise; January 2023, a fall) give profit, not revenue. The yearly papers I searched (2018, 2024, 2025) plan new capacity, not revenue. So there is no company guidance to beat. Filings were otherwise checked by title only.

## Main doubt

Price. Output says nothing about it, and since 2024 it has been jumping: revenue per unit of wind power ranged from RMB 376 to 572 per MWh, against 454 to 480 in 2017 to 2019. More power is now sold at market prices.

## Checks and history

- **Output:** 63 notices. Many tables are jumbled in the PDFs, so each number had to reproduce the growth printed in the text and add up. Three were typed by hand. The year-to-date outputs were then searched in the results papers: 174 of 179 found by script, and the other five agree once read (four in different units or layout, one follows from leaving coal out).
- **Past output** printed a year later never differed from the first print.
- **Revenue:** parts add up to the printed total in all 62 papers.
- **Small mismatch:** a solar company bought in September 2026 is in revenue but seems not to be in earlier output.
- **Seen before the freeze:** January to September 2026 revenue (in the idea's notes), and a few small "other revenue" and profit amounts that slipped through while hiding figures.
- **Order:** rules and scorer, then inputs, then one score (`out_first.txt`). `checks.py` came after and changes nothing.

## Sources

[HKEXnews](https://www.hkexnews.hk/), read by script on the permission the owner reported on 21 December 2026 (not seen by us; the terms page was not reopened today). Links and pages: `revenue.csv` and `cumulative.csv`. The output table stays on our computer. My copy of the shared downloader was changed to check the queue more often, because it never got a turn; the lock and the 10-second gap were kept.
