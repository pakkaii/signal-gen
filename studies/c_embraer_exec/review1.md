# Independent review: Embraer business-jet revenue from its own deliveries

22 December 2026. `review1.py` reads the collected figures but none of the test's code. Not investment advice.

## Verdict: hold at caution

The frozen rules give a pass: 31 of 43 outside 2020-23 (72%), 7 of the last 8, average miss 11.9% against 27.0%, with a lead every quarter. But 30 of 43 is 69.8%, so **one lost win fails the 70% bar**, and the protocol holds such a pass at caution. Caution is safe: the miss is under half the bar's.

## Rebuild

All 59 forecasts, bars and leads match. The code follows the frozen rules and amendment, and uses nothing published after the forecast date.

One sentence in the amendment is wrong: the January 2019 notice (16 January) was already public on the original forecast date (22 January), so using it does not follow from the date change. The amendment changed no win.

## Figures re-read

No errors in the 16 quarters decided by under 8 points, their year-ago quarters and nine others. Some came from the next release's comparison column.

## Three wins hang on under 1 point

| Quarter | Our miss | Bar's miss | One larger jet flips it? |
|---|---|---|---|
| 2017Q2 | 1.76% | 2.55% | Yes, more or fewer |
| 2012Q2 | 14.69% | 15.48% | Yes, one fewer |
| 2018Q4 | 0.10% | 0.94% | Yes, more or fewer |

- **2012Q2.** The bar averages 2010 (195.4, without services) and 2011 (with services). Embraer had published [2010 with services, 212.3](https://web.quartr.com/m/sources/s52207658861), in July 2011. With it the win is lost: 30 of 43. Using the latest public figure everywhere also wins 2019Q2, returning to 31.
- **2018Q4.** On 16 January 2019 Embraer [put 2018 segment revenue at about US$1.1 billion](https://www.prnewswire.com/news-releases/embraer-sa-material-fact-300779265.html), 26 days before the delivery release. The [actual was 1,104.3](https://web.quartr.com/m/sources/s72888503886). If this counts as no lead: 30 of 43.
- **Last ordinary 2018 guidance (1,425) instead:** guidance then misses by more than the two-year average, so the script changes the bar in all guided quarters and 2017Q4 is lost: 30 of 43. With guidance kept as the bar: 31.

Adding or removing one larger jet in half the quarters keeps 31 wins in only 38% of 1,000 trials.

## Against each simple forecast alone

| Simple forecast | Outside 2020-23 | Last 8 |
|---|---|---|
| Last quarter | 42 of 43 | 8 |
| Growth | 35 of 43 | 7 |
| Year ago | 32 of 43 | 6 |
| Two-year average | **30 of 43 (69.8%)** | 7 |
| Guidance | 5 of 7 | none |

- It beats year-ago, two-year average and any guidance together in 26 of 43.
- October-December: only 6 of 10.
- 2024 to 2026: 9 of 11, average miss 5.2%.
- Recent forecasts run low: 8 of the last 11, the last two by about 9%.

## Lead

I found dates, or latest possible dates, for 29 of the 30 missing quarters (`extraction/delivery_dates_review.csv`). None came on or after results day, and the count stays 31.

- The shortest lead outside 2020-23 is 8 days (2017Q3). 2012Q3 and 2013Q2, scored at 1 and 3 days, really had at least 12 and 9.
- 2012Q2 is undated. [A copy of its release](https://www.jetforums.net/threads/deliveries-embraer-delivers-35-commercial-and-20-executive-jets-q2-2012.287/) mentions an order of 9 July; results came on 30 July.
- Apart from January 2019, I found no early notice of this segment's revenue.

## Sister test (commercial jets)

"10 to 22 days after the quarter in 2012 to 2025" is wrong: known dates run from 3 to 52 days, and 16 quarters (2018Q4 to 2023Q4) were later than day 22. "At least about 10 days" of lead is wrong too: the shortest is 2 days (2021Q1). No quarter loses its lead and no win changes: still 33 of 43.

## Limits

- Several dates are article dates; three rest on a search extract or web address.
- Guidance slides were not re-read; the notice repeats the 2018 range.
- 2023Q2 and 2023Q4 revenue was seen only in whole millions.
- The method is the sister test's, so this is not separate evidence.
