# Saga Furs: do auction-day totals forecast half-year turnover?

*Tested and independently reviewed on 26 December 2026.*

**Final verdict (main session, 26 December 2026): skip, by a hair.** The reviewer joined two simple forecasts named beforehand: the average of two years, and the quarter already reported. Together they miss by 11.8%, and ours wins 8 of 17 where 9 are needed. That forecast was built after the scores, and one of its inputs is a stand-in for months the company never printed. Without the stand-in the result is 9 of 17, a caution that rests on a near tie. We record the lower of the two: stronger simple forecasts found later may lower a verdict, never raise it. The text below is the tester's, as first written.

*Review, 26 December 2026: the reviewer disagrees and says **skip**. A harder forecast without the auctions had been left out; against it we win 8 of 17. See `review.md`.*

## Verdict

**Build with caution, and only just.** Our forecast missed half-year turnover by 5.7% on average. The hardest simple forecast that ignores the auctions missed by 15.3%. But ours was closer in only 9 of 17 half-years, and 8 would mean skip. One of the nine, May to October 2024, was really a tie: 28.149 against 28.150 million euros, with 26.8 reported.

The auction totals help a lot when turnover jumps, and hardly at all when it does not.

## What was tested

Saga Furs is a Finnish auction house. It sells other people's fur pelts and keeps fees, so its **net turnover** is mostly fees, not the value of the furs. It reports November to April in June, and May to October in December or January.

- **Signal:** the closing notice of each auction, dated the day the sale ends. It gives the euro value and usually the pelts sold.
- **Periods:** 25 half-years, April 2014 to April 2026. **17 count**; those ending in 2020 to 2023 do not.

**Formula, fixed before scoring:** turnover a year ago × [buyers' share × growth in sales value + producers' share × growth in pelts sold + the rest].

The shares say how much of turnover comes from each side's fees. The company prints them yearly (72%, 18% and 10% in December 2013). We used the newest we could read. Nothing was fitted to the results.

## Results

Average miss, as a percentage of reported turnover:

| Forecast | 17 counted | Last 8 | All 25 | Our wins (17 / last 8 / all) |
|---|---|---|---|---|
| **Our formula** | **5.7** | **7.5** | **9.0** | |
| Average of same half, last two years (hardest) | 15.3 | 13.1 | 23.4 | 9 / 5 / 16 |
| Year ago, with a quarter already reported | 17.6 | 13.9 | 29.0 | 12 / 5 / 18 |
| Same half a year ago | 21.1 | 13.9 | 31.4 | 12 / 5 / 18 |
| Company outlook, read as last year's total | 22.2 | 16.2 | 36.1 | 13 / 6 / 19 |
| Pelts on offer, with fee shares | 24.1 | 10.6 | 41.7 | 11 / 5 / 18 |
| Year ago × latest growth | 29.5 | 15.7 | 50.9 | 15 / 6 / 22 |
| Last half | 30.5 | 43.0 | 44.8 | 15 / 7 / 21 |

All 13 rivals are in `out_first.txt`. The company gave no number for turnover before any of our forecast dates. *(Corrected 26 December 2026: this said "never". On 5 January 2024 it put 2022/23 turnover at a little over 46 million euros, three weeks before the report. No score changes.)*

**Second grade: does the full formula beat shorter ones using the same signal?** Not clearly. The best shorter form ignores pelt counts and missed by 7.3%. Ours was closer in 9 of 17, but only 2 of the last 8. That shorter form alone would grade skip (8 of 17).

## Why few wins but a small miss

| Counted half-years | Our wins | Our miss | Two-year average |
|---|---|---|---|
| Six biggest moves on the year | 4 of 6 | 5.9 | 27.7 |
| The other eleven | 5 of 11 | 5.6 | 8.5 |

In four quiet half-years the two-year average landed within 1%. In big moves it missed by up to 61%; our worst was 18%.

## How fragile it is

- **One win flipped: skip.** Removing any single half-year: still caution.
- Many pelt counts are our own sums (offered × percent sold). Varying every count by up to 10% and every value by up to 1% gave 6 to 13 wins, and at least 9 in 68% of 1,000 runs.
- Project notes had already shown turnover for nine counted half-years. Without them: 5 wins of 8, miss 4.3% against 15.5%. Also without those whose yearly total had been seen: 2 of 4, **5.8% against 5.2%**.

**Main doubt:** fees lag when prices soar. For the half to April 2026 sales value rose 2.3 times; we said 24.8 and the company reported 21.1. After the jumps of 2021 and early 2023 (not counted) we were 16% to 60% too high.

## When the signal was in print

| Half ending | Last closing notice | Report | Days ahead |
|---|---|---|---|
| April 2016 | 18 March 2016 | 28 June 2016 | 102 |
| October 2019 | 20 September 2019 | 28 January 2020 | 130 |
| October 2025 | 15 September 2025 | 27 January 2026 | 134 |
| April 2026 | 31 March 2026 | 25 June 2026 | 86 |

Counted half-years ranged from 86 to 139 days, 111 on average. Dates are those printed on the notices. Page numbers suggest the notices from before autumn 2022 were loaded into this archive later, so we cannot prove they were on this site that day.

## Next live forecast

May to October 2026, report due **26 January 2027**: **47.5 million euros**, against 28.7 a year ago. The auctions made 458 million euros, against 224. This is another price jump, so it is probably too high. The same overshoot as last time would mean about 40.

## Sources and terms

- **Notices and reports:** Saga Furs' newsroom on Cision (news.cision.com), linked in `sales.csv` and `revenue.csv`. Its robots file is open. Its policy pages set no limits on readers; we found no separate reader terms.
- **Fee shares:** the same reports, and from 2022 bulletins read in Quartr (`shares.csv`). Forecasts from 2017 to 2021 kept the January 2017 shares, because later ones were not readable. Exchange rates: European Central Bank.
- **www.sagafurs.com needs the owner's ruling.** The scouts found no terms, but there are some (28 February 2012). They forbid "all kind of copying, revising, utilising, transferring, saving and distributing" and allow "personal and non-commercial usage only". Press releases may be used "for public communication" if the source is named. We stopped after three requests and used no figures from it.
- **mb.cision.com** (PDF attachments) refused us (403). Not asked again.
- **Slips:** the sagafurs.com home page was requested before we had read the robots answer (which allows it) or found the terms. A few words about results, such as "at last year's level" for October 2017, slipped past our digit mask before the rules were fixed.

Versions using the signal: 12, all fixed beforehand. `checks.py` came after the score and changes nothing.

Forecasts of a reported figure, not investment advice.
