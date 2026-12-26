# COSCO SHIPPING Holdings: quarterly revenue from its subsidiary OOIL's early update (25 December 2026)

**Later note (26 December 2026): lowered to "build with caution".** A simple forecast left out here, last quarter's revenue x the days in the quarter, was beaten in 19 of 28 quarters; a pass needs 20. OOCL's figure still cuts the miss to a third. See the [recheck](../recheck_passes/findings/cosco.md). Columns that let OOCL's own revenue be worked out were taken out of the two public score tables the same day.

Checked by one independent reviewer, who rebuilt it from the original papers and kept the verdict: see [review.md](review.md).

**Question.** COSCO SHIPPING Holdings (1919 Hong Kong, 601919 Shanghai) is a container shipping line with some ports. Its listed subsidiary OOIL (0316 Hong Kong) runs the OOCL brand and prints OOCL's quarterly revenue early. Does that give the parent's revenue before the parent reports?

**Verdict: worth building.** Outside 2020 to 2023 the forecast won **21 of 28** quarters (75%; a pass needs 20). Its average miss was **3.5%**, against **10.3%** for the hardest simple forecast, "same as last quarter". After one correction explained below, that becomes 2.9% against 9.7%, with the same wins. The tables use the corrected figures.

**It has one win to spare.** Two fewer would make it "build with caution".

| Quarters | Our miss | Same as last quarter | Won |
|---|---|---|---|
| **Outside 2020 to 2023** | **2.9%** | **9.7%** | **21 of 28** |
| Before OOIL joined (2015 to mid-2018) | 3.2% | 7.7% | 9 of 12 |
| OOIL inside the group, outside 2020 to 2023 | 2.7% | 11.1% | 12 of 16 |
| 2024 on | 3.2% | 13.8% | 9 of 11 |
| **Last 8** (2024Q4 to 2026Q3) | **3.0%** | **12.5%** | **6 of 8** |
| 2020 to 2023 (not counted) | 2.5% | 14.0% | 14 of 16 |

The other two simple forecasts were easier: "a year ago" missed by 14.5% (we won 22 of 28), "a year ago x latest growth" by 13.2% (22 of 28).

Four of the seven losses are quarters where both companies published on the same evening. They count as lost because there was no lead; on the miss alone we were closer in all four.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before the parent's revenue was put in a table. The files agree with that order, but all were saved within about two and a half minutes, so they cannot prove nobody looked first. Nothing is fitted.

**Forecast = last quarter's revenue x (a x growth in OOCL's revenue + 1 - a)**

- **OOCL's revenue** is in US dollars, turned into yuan at the quarter's average European Central Bank rate.
- **a** is container shipping's share of the parent's sales in its newest half-year or yearly results: 75% to 79% in 2015, 94% to 98% since. Ports, and in 2015 also bulk ships, are held at last quarter's level.

Three side versions, fixed beforehand (they cannot change the verdict):

| Version | Miss | Won |
|---|---|---|
| All revenue moves with OOCL | 3.0% | 21 of 28 |
| A year ago x OOCL's yearly growth x last quarter's drift | 3.5% | 17 of 24 |
| Only OOCL's own part moves (pure adding up, from 2018Q4) | 7.9% | 13 of 16 |

## How much is just adding up?

OOCL is part of the parent: 28% to 31% of its revenue in the 16 counted quarters since it joined. Over those quarters:

- **Pure adding up explains about 38% of the gain.** The miss goes from 11.1% (last quarter) to 7.9% (adding up) to 2.7% (our forecast).
- **The rest of the parent is forecast too.** Without OOCL's part, the miss is 3.8% against 11.2%, and we won 12 of 16.
- **It worked before OOIL was bought,** when OOCL was an outside rival: 9 of 12, 3.2% against 7.7%.

The reason is likely that COSCO's own brand sails the same lanes at similar prices.

## Timing

Both dates come from HKEXnews for every quarter: see [timing.csv](timing.csv).

| Quarter | Lead in days, all years (shortest, middle, longest) | Since mid-2021 |
|---|---|---|
| January to March | 0, 6, 22 | 10, 19, 22 |
| April to June | 33, 46, 55 | 46, 51, 55 |
| July to September | 0, 20, 24 | 20, 21, 24 |
| October to December | 45, 63, 79 | 45, 70, 79 |

- **No lead:** 2016Q3, 2017Q1, 2018Q1 and 2019Q1. Four more counted quarters had only 3 to 5 days. If those counted as lost too, the score would be 17 of 28.
- **Five parent papers** were posted before 8 a.m., so the Shanghai version was probably out the evening before. Their lead (24 days or more) may be a day shorter.
- **Early news:** all 26 profit alerts and preliminary results since 2014 were searched. Only the preliminary results of March 2021 and March 2022 print revenue; they are used as the reporting date for those two quarters. No revenue guidance was found. Two alerts in 2017 give growth in boxes carried, but not revenue. The reviewer also opened 89 other notices posted between forecast and results and found no revenue figure; two were mostly scanned images that could not be searched.

## One unusual quarter

Dropping any single quarter leaves at least 20 of 27 won, and our miss at 27% to 32% of the rival's. The worst miss is January to March 2015 (12% too high), the worst recent one July to September 2025 (7.7% too low).

## Main doubts

- **Small errors matter.** If every forecast had been 1% lower, it would have won 19 of 28 and missed the bar.
- **A freight price index was not tested in full.** The reviewer could build that rival for 8 counted quarters from COSCO's own papers. It missed by 8.1%, ours by 2.9%. The other 20 are untested.
- **It is thin in quiet quarters.** In the third of quarters that moved most we won 9 of 10. In the others we won 12 of 18.
- **Anyone can do this.** OOIL's notice is public, so investors may already use it. We have no record of analysts' forecasts.
- **The split could change.** The method needs OOCL and the COSCO brand to keep moving together. A purchase, a sale or a new alliance would break it for a quarter.

## The figure, and one correction

- **Revenue** is total operating revenue under Chinese accounting rules, as first published. January to March and July to September are printed directly. The other two are worked out by subtracting one year-to-date total from the next, and some of those totals follow Hong Kong rules.
- **Not scored:** 2016Q1 and Q2 (bulk ships sold, China Shipping's fleet hired) and 2018Q3 (OOIL's sales counted in the group's from 1 July 2018). With all three put back: 23 of 31.
- **The correction** (`frozen_amendment.json`; the files show no earlier score): Hong Kong and Chinese figures differ for 2014, which spoiled three base quarters. With the original rule (`out_first.txt`) the result is the same 21 of 28, with a miss of 3.5% against 10.3%. The tables above use `out_amended.txt`. It fixed 2014 only; with Chinese rules used throughout, the reviewer got 3.1% against 9.6%, again 21 of 28.
- **2016:** April to June is 1.7% too high and October to December 1.3% too high for the same reason. Correcting them changes no win.
- **Partly seen beforehand:** July to September 2026. Without it: 20 of 27, 3.0% against 9.3%.

## Checks and sources

- **OOCL:** 53 notices. Trade lanes add up to the total, printed growth and the text agree, and no figure was changed a year later.
- **Parent:** half-year plus third quarter matches the nine months within 0.02% from 2019 on, within 0.15% for 2015, 2017 and 2018, and within 0.9% for 2016.
- [HKEXnews](https://www.hkexnews.hk/): all notices and results. Its terms forbid scripts without permission; this rests on an owner-reported permission (21 December 2026), which we have not seen. The table of OOCL figures is not published, though its growth can be worked out from the forecasts. Its fingerprint (SHA-256) is `ce95514638aac27c2456e545e8cdb33418aefb304e45e170fbdd42c60f616505`. The published score tables are `periods_public.csv` and `periods_amended_public.csv`.
- European Central Bank daily rates (file saved 23 December 2026).
- Shanghai freight indices were not used: only this week and last week are free, and we found no terms on the page we opened.
