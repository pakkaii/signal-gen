# Suzuki Motor: quarterly revenue from its monthly car counts and exchange rates (23 December 2026)

**Question.** Suzuki earns most of its money selling cars, above all in India. Each month it publishes how many cars it sold in Japan, built abroad and exported. Do those counts, with exchange rates, give its quarterly revenue before the results?

**Short answer: build with caution.**
- The method fixed in advance beat the hardest simple forecast in **15 of 26 quarters outside 2020 to 2023 (58%)** and 5 of the last 8. We needed 70%.
- **Its misses are about half as large:** 3.5% on average against 6.7%.
- So it is usually close, but it does not beat a simple guess often enough to rely on.
- **Our first score was too kind.** It said 13 of 18 (72%). It started two years late, and the independent reviewer found the missing quarters (see below).

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any revenue split was read. Nothing is fitted. Start from last quarter's revenue, split as Suzuki prints it, then move each part:

- **Cars in Japan:** by the change in cars sold in Japan.
- **Cars in Asia, Europe and elsewhere:** by the change in cars built abroad plus exported, and by the rupee, euro or dollar against the yen.
- **Motorcycles, boat engines and the rest:** same as a year ago.

The simple forecast to beat is "same quarter a year ago times latest growth". A **win** means our miss was smaller.

| Quarters | Won | Our miss | Simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **15 of 26** | **3.5%** | **6.7%** |
| April 2016 to December 2019 | 8 of 15 | 3.5% | 6.0% |
| 2024 on | 7 of 11 | 3.5% | 7.7% |
| Last 8 (2024Q4 to 2026Q3) | 5 of 8 | 4.0% | 6.4% |
| Never seen before the test | 9 of 16 | 3.3% | 6.5% |
| 2020 to 2023 | 13 of 16 | 8.3% | 23.2% |

| Other simple forecasts, outside 2020 to 2023 | Won |
|---|---|
| Same as last quarter | 19 of 26 |
| Same as a year ago | 18 of 26 |

- **Lead:** 3 to 28 days, usually about 8. Every notice came out before the results.
- **Suzuki's own yearly forecast** was scored too, as our rules require. In the 8 quarters it covers it missed by 9.8%, against 7.5% for the simple forecast, so it is not the harder rival.
- **Side versions, shown and never chosen:** without exchange rates 16 of 26; Indian production alone for Asia 13 of 26; no split and no currency 18 of 26 but a bigger miss (4.2%); motorcycles and the rest held at last quarter 17 of 26.

## What went wrong on the way

- **We started in 2018 instead of 2016.** We looked for the revenue split only in one kind of file. Suzuki's results summaries for 2015 and 2016 print it too. That left out eight quarters the frozen rules asked for. The reviewer found them, and we re-read them ourselves and got the same score. The verdict fell from a possible "close to worth building" to plain caution. The earlier output is kept as `out_from2018.txt`.
- **The very first run misread one table** (`out_first.txt`). The April to June 2021 page prints three years side by side.

## Weak points

- **Cars built are not cars sold.** When factories and shipments drift apart, mostly in India, the forecast is off. All misses above 5% outside 2020 to 2023 come from this kind of gap; none is an input error.
- **It ignores prices and model mix.**
- **Close calls:** one win and five losses were by less than 1 percentage point. 15 or more wins of 26 would happen by luck about 28% of the time.
- **All of the last 8 quarters' revenue had been seen** by our idea scout before the method was fixed.
- Suzuki changed its accounting rules in April 2024. Leaving that quarter out changes nothing (15 of 25).
- We did not compare with analysts' forecasts.

## Checks

- **Independent reviewer:** rebuilt with separate code and matched every forecast. Checked the revenue splits, results dates, yearly forecasts and all 130 months of counts.
- **Counts against the notices printed at the time** (`check_notices.py`): the last month of all 43 quarters from March 2016. Of 129 counts, 117 are identical and 10 differ by 0.06% at most. Two were revised later by more: overseas production in March 2017 (up 0.9%) and exports in September 2020 (up 2.0%). Scoring with the figures first printed gives the same 15 of 26.

## Sources

- Suzuki's [results pages](https://www.globalsuzuki.com/ir/library/financialresults/) and [news releases](https://www.globalsuzuki.com/globalnews/). Its terms allow copying for personal use only, so its tables stay on our computer; only our forecasts, the scores and the group revenue figures scored are published.
- European Central Bank reference exchange rates.
