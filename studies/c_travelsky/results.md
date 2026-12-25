# TravelSky: half-year airline-system revenue from its own monthly booking counts (25 December 2026)

**Verdict: build with caution, but it cannot be used yet.** The forecast was closer than "same as the last half" in 19 of 22 half-years. It missed revenue by 2.3% on average, against 5.5%. We hold it at caution for three reasons. We could not open the monthly papers, so we used the same count as printed later, with the results. In 2010 to 2019, repeating the latest growth rate was just as close. And since July 2024, "same as a year earlier" has been closer in all three counted halves. Independently reviewed: see `review.md`.

**Question.** TravelSky (0696 Hong Kong) runs the booking system of nearly all mainland Chinese airlines and prints its booking count every month. Do those counts give the half-year's "aviation information technology" revenue, its main line, before the results?

**Short answer.** Partly. The forecast is close, but in calm years simply repeating the latest growth rate was as close. The count earns its place when travel turns sharply, as in 2024.

A miss is a percentage of the revenue reported.

| Half-years | Our miss | Same as the last half (the simple forecast with the smallest average miss) | Won | A year ago x latest growth | Won |
|---|---|---|---|---|---|
| **Counted (outside 2020 to 2023)** | **2.3%** | **5.5%** | **19 of 22** | 8.0% | 13 of 22 |
| Last 8 counted | 3.0% | 6.9% | 7 of 8 | 18.3% | 4 of 8 |
| 2010 to 2019 | 1.9% | 4.5% | 15 of 18 | 1.9% | 10 of 18 |
| 2024 on | 4.1% | 10.1% | 4 of 4 | 35.4% | 3 of 4 |
| Counted, without January to June 2024 | 2.2% | 5.1% | 18 of 21 | 2.6% | 12 of 21 |
| Counted, without the half seen beforehand (January to June 2026) | 2.3% | 5.5% | 18 of 21 | 8.1% | 12 of 21 |
| Pandemic halves (not counted) | 18.8% | 47.9% | 5 of 8 | 75.6% | 8 of 8 |

The other rivals missed by more: the same half last year 8.2% (we won 18 of 22), the average of the same half one and two years ago 14.4% (20 of 22), and a year ago x the growth of that same half 15.0% (17 of 22).

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue figure or count was read. Nothing is fitted.

**Forecast = revenue of the same half last year x growth in total bookings.** In other words, last year's revenue per booking, unchanged.

- **Why not carry the fee change forward?** Part of the line does not move with bookings, so revenue per booking jumps when travel swings, and copying a jump adds error.
- **Domestic and international split: not tested.** No paper we could open prints it for the counted halves. The company's slides split bookings by Chinese and foreign airlines, not by route. So this result is for the total count only, the simplest use of the public number.

Two side versions were scored. They cannot change the verdict.

| Version | Miss | Won |
|---|---|---|
| With half of the last half's fee change | 2.0% | 20 of 22 |
| With all of the last half's fee change | 2.6% | 20 of 22 |

## Doubts

1. **One half decides who the hardest rival is.** "A year ago x latest growth" missed January to June 2024 by 120%, because it copied the rebound from the 2022 lockdowns. Leave that half out and it becomes the hardest rival: 2.6% against our 2.2%, and we won only 12 of 21. That still counts as caution (16% smaller miss). Leave out July to December 2024 as well and our lead is 6%, which would be a skip.
2. **In 2010 to 2019 the count added almost nothing:** 1.85% for both, 10 wins of 18.
3. **It has lost to "same as last year" lately.** Since 2024 it won one of four counted halves, and it lost the last three. Growth is now small, and falling fees eat much of it.
4. **It runs too high.** All five halves since 2024 were too high (by 0.7% to 8.0%), counting July to December 2025, which is not in the score. Revenue per booking fell from about RMB 7.6 in 2008 to RMB 5.9 in 2024.
5. **The monthly papers were not opened** (next section).

**One unusual half.** Against "last half unchanged", leaving out any single half keeps the ratio of our miss to the rival's between 0.35 and 0.44. Against the growth rival, see doubt 1.

## Were the counts really in print?

The monthly papers are on media-travelsky.todayir.com. Its robots file, which tells scripts what they may open, answered "403 Forbidden". We treat that as closed, so none was requested. Instead we used:

- **The date:** the company's own site lists every monthly notice with a date.
- **The number:** the same half-year count, as printed later in the results papers on HKEXnews.
- **A check:** seven early notices from 2020 to 2023 are on HKEXnews. All 14 half-year and yearly counts in them match the later papers to the last printed digit.

So the counts very probably were the same, but for the 22 counted halves that is not proven. This is why the verdict cannot go above caution.

| Evidence that the count was out | Counted halves | Record |
|---|---|---|
| Dated notice, and the file name carries the same date | 9 | 8 won, 2.5% v 6.7% |
| Dated notice, but the file on the site was uploaded in January 2015 (first halves of 2010 to 2013) | 4 | 3 won, 3.4% v 3.7% |
| December notice listed as "31 December", which cannot be right; upload date in the file name used | 6 (second halves of 2014 to 2019) | 6 won, 1.1% v 5.1% |
| Same, but only the date of the next monthly notice is known | 3 (second halves of 2011 to 2013) | without them: 17 of 19 |

No counted half has proof that the number itself was unchanged. The seven checks are all from 2020 to 2023. On the 15 halves with the best dates (first and third rows) the forecast won 14, and 9 against "a year ago x latest growth".

**Lead:** 14 to 66 days, middle value 36.5. First halves 25 to 43 (35); second halves 14 to 66 (52). Every half is listed in [periods_public.csv](periods_public.csv), notice dates in [notice_dates.csv](notice_dates.csv).

**Company's own numbers.** The profit notices and results papers give no forecast of this line. The notice of 29 June 2020 gives the fall in total revenue for five months, in a half we do not count. On 14 February 2025 and 8 August 2025 the company said this line had grown, without a number. Both came after our forecast date.

## What is counted

- **Figure:** the line as first printed. The second half is the year less the first half. No year-ago figure was restated between 2008 and 2025.
- **New definition.** From 27 March 2026 the line is "aviation information platform services": the old line plus data services and logistics.
  - **January to June 2026** is forecast in the new line from the three old lines of a year earlier. They add up to 0.2% less than the restated figure.
  - **July to December 2025** is left out: its old line was never printed. (In the new line the miss would have been 0.7%.)
- **Also left out:** 2020 to 2023; July to December 2010 (no December notice listed); January to June 2014 (the June notice is dated the day of the results).
- **Seen beforehand:** revenue and bookings for January to June 2026. While layouts were read with digits hidden, the number of digits and words such as "increased" were still visible, so we knew whether some growth rates were above or below 10%. The papers were on disk before the rules were fixed, so the hiding rests on our word.
- **Same count, new names:** the company calls it "flight bookings", from 2019 "system capacity", from 2022 "passengers". The numbers run on without a break.

## Next steps

1. The company moved its site to ir.travelsky.cn on 1 December 2026, and the old one closes on 31 December. Ask the owner about the new site and about media-travelsky.todayir.com.
2. Next test: July to December 2026. The December count is due around late January 2027, and results in late March. We will not run it live until the monthly papers can be read and it has beaten "same half last year" again.

## Sources

- [HKEXnews](https://www.hkexnews.hk/): results papers, notices and the 2014 fee circular. Owner-reported permission (21 December 2026), not seen by us. Links and pages: [revenue.csv](revenue.csv) and [documents.csv](documents.csv). The table of booking counts, and the script that holds it (`make_tables.py`), stay on our computer.
- [travelskyir.com](https://www.travelskyir.com/html/ir_operation.php): notice titles and dates. No robots file. Its [disclaimer](https://www.travelskyir.com/html/disclaimer.php) only limits liability; it says nothing about copying or scripts.
- Quartr: [one slide deck](https://web.quartr.com/m/documents/4002529), read only to see whether the route split is printed.
- **Not used:** China's aviation regulator (caac.gov.cn) for passenger totals. Our rules called for this extra rival after a pass, but its statistics pages are built by scripts and we found no terms of use. It is still missing.
- Checks made after the score are in `out_checks.txt`; the first score, unchanged, in `out_first.txt`.
