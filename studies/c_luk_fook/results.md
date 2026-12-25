# Luk Fook and Chow Sang Sang: gross margin from the age of the gold stock (26 December 2026)

**Verdict by the rule fixed beforehand: worth building, for Luk Fook only** (18 of 24 half-years won, 6 of the last 8, average miss 1.21 points against 1.52). **Our advice: hold it at caution.** The same rule fails badly at Chow Sang Sang (3 of 24). At Luk Fook a simpler rule found afterwards, with no stock days in it, does about as well.

**What gross margin means:** the part of each sales dollar left after paying for the goods sold.

**Question.** Both shops sell gold at today's price but bought it months ago. If gold rises, the old stock is cheap and the margin swells. Do printed stock days and the gold price give the half-year margin before the results?

## Luk Fook (main company)

Misses are in percentage points of margin. Halves ending in 2020 to 2023 are not counted.

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (24)** | **1.21** | **1.52** | **18 of 24** |
| Last 8 counted | 1.39 | 2.11 | 6 of 8 |
| March 2011 to September 2019 (18) | 1.16 | 1.32 | 14 of 18 |
| 2024 on (6) | 1.38 | 2.12 | 4 of 6 |
| Without the two halves seen beforehand | 1.10 | 1.36 | 17 of 22 |
| Without the two halves around the 3D-Gold purchase | 1.20 | 1.50 | 17 of 22 |
| 2020 to 2023, not counted (8) | 1.13 | 1.38 | 5 of 8 |

| Simple forecast, counted halves | Miss | We won |
|---|---|---|
| **Last margin + fitted slope x (gold price change less the change before)**, the hardest | 1.52 | 18 of 24 |
| The obvious version: last margin + fitted slope x gold price change | 2.16 | 17 |
| Last half's margin | 2.42 | 18 |
| Same half a year ago | 2.79 | 18 |
| Last half plus its last change | 3.39 | 20 |

It got the direction right in 20 of 24.

## Chow Sang Sang (second test, same rule, nothing refitted)

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (24)** | **3.47** | **1.87** | **3 of 24** |
| Last 8 counted | 4.06 | 1.70 | 1 of 8 |
| 2020 to 2023, not counted (8) | 3.52 | 1.59 | 1 of 8 |

**Skip.** The main culprit is our hedging piece. The company says its hedge results are in cost of sales, so we took them off using its printed 40% hedge level. That made things worse. Without the piece it wins 12 of 24 (1.70 against 1.87): still no pass, and seen only after the score.

**Both together: 21 of 48, 2.34 against 1.70.** One gold price drives both, so this is not double evidence either way.

## Do stock days add anything?

**Over the versions fixed beforehand, yes. Over a well-chosen fixed lag, hardly.** All of this was looked at after the score.

| Luk Fook, counted halves | Miss |
|---|---|
| Printed stock days (main) | 1.21 |
| One stock age of 180 days for every half | 1.31 |
| One stock age of 60 days / 365 days | 1.75 / 1.63 |
| No stock days: fitted slope x price against 4 months earlier | 1.27 |
| The same with 3 / 5 months | 1.36 / 1.44 |

- **Against the 4-month rule the main formula wins only 11 of 24,** though 6 of the last 8. We picked that lag from six after seeing the answers, so it is flattered. But it needs no stock days, no product mix and no accounts.
- **The product mix** from the quarterly updates brings about 0.1 points (1.31 without it).
- What carries the result is the idea that old gold is sold at a new price, not the exact age of the stock.

## The method

**Forecast = last half's margin + effect of older or newer gold cost + effect of the product mix (+ hedge effect at Chow Sang Sang).**

- **Gold cost:** each month the stock is partly replaced at that month's gold price, at a speed set by the last printed stock days. The gap between cost and price, against the gap in the last half, moves the margin. Nothing is fitted.
- **Product mix:** sales by product a year ago x the same-store growth in Luk Fook's quarterly updates.
- **Second halves** are the year less the first half, both as first printed.
- **Four own versions were tried, all fixed beforehand.** Only the first decides. The other three at Luk Fook: stock of 45 days 2.00 (9 of 24); no product mix 1.31 (17); starting from a year ago 1.47 (14).
- **Order:** rules and scorer eafec63, figures dd8dc29, one run, unchanged (`out_first.txt`, ce97be9). Later looks: `checks.py`, `live.py`.

**One amendment, both scores shown.** On 29 November 2023 Luk Fook's finance chief said the first half's gross margin of 27.8% ["should be able to continue"](https://web.quartr.com/m/sources/s87912023126493097367884). By our rule that number replaces the hardest rival for March 2024. It was further off, so the score becomes 19 of 24 (1.21 against 1.56). We quote the first score.

**Other company hints:** we searched the nine calls before counted halves that Quartr holds (from November 2017). They give directions ("stable", "even higher") or margins for one product, not the group's margin for a half. In two of them (November 2017 and June 2025) our word search showed the margin question but not the short reply. "Similar to last half" would not have beaten us in either case. Calls that only bear on 2020 to 2023 were not read in full. Quartr has no call for June 2026, so September 2026 is unchecked. All 19 profit alerts and business notices were searched: none gives a gross margin number, and the profit alerts came after our forecast date.

**Correction, 26 December 2026 (independent review):**

- **One hint was missed.** The sales update of [16 July 2013](https://www1.hkexnews.hk/listedco/listconews/sehk/2013/0716/ltn20130716161.pdf) (a scanned picture) says the retail gross margin fell by a "low single digit" in April to June 2013. It was in print three months before our forecast for September 2013. Read as 2 points below a year earlier it gives 19.6%; the actual was 20.1%, our forecast 15.5%. That half was already lost, so the score stays 18 of 24, but the rival's average miss falls from 1.52 to 1.45.
- **Luk Fook also prints a "normal" gross margin,** without gains or losses from the gold price, in its slides since at least November 2024. We had not named it. As a simple forecast it is weak: it misses by 3.6 to 7.8 points in the four halves it covers.
- **The order of work cannot be proved.** Rules and figures were saved under six minutes apart, and readable copies of the papers were already on the disk. `frozen_choices.json` says they were not opened.

## Doubts

1. **It failed the second test.** If the idea were general it should have come near at Chow Sang Sang.
2. **The lead over the rival is thin.** Five of the 18 wins are by less than 0.2 points. With 0.3 points of random error in our forecasts, 70% of halves are won in only half the trials. Redrawing the halves, the average gain is 0.31 points, with a range from about 0 to 0.6.
3. **It overshoots when gold falls fast.** September 2013: forecast 15.5, actual 20.1. The present half is again of that kind.
4. **Lately it runs high:** since 2024 the forecast was 0.8 points too high on average.
5. **Stock days before June 2016** are for all stock, because gold alone was not printed.
6. **Little surprise:** management has explained this effect on several calls. We did not compare with analysts' forecasts.

**One unusual half.** The largest gain is September 2026 (margin down from 38.0 to 24.3; we said 28.5, the rival 30.8). Without it: 17 of 23, and our miss is 83% of the rival's instead of 80%. One flipped win still passes (17 of 24, 5 of the last 8). Two flipped wins make it caution.

## Timing (counted halves, Luk Fook)

The forecast is dated on the day of the company's sales update for the last quarter; before April 2013, the 10th of the month after the half. **Middle lead 57.5 days over all 32 halves, shortest 35.** Dates are those of the stock exchange's notices. The World Bank's gold table comes out early each month; we dated only the December 2026 file ourselves.

| Half ending | Forecast date | Results | Days | Actual | Forecast | Rival | Won |
|---|---|---|---|---|---|---|---|
| Mar 2011 | 10 Apr 2011 (set by rule) | [29 Jun 2011](https://www1.hkexnews.hk/listedco/listconews/sehk/2011/0629/ltn20110629047.pdf) | 80 | 23.8 | 23.7 | 24.1 | yes |
| Sep 2011 | 10 Oct 2011 (set by rule) | [28 Nov 2011](https://www1.hkexnews.hk/listedco/listconews/sehk/2011/1128/ltn20111128564.pdf) | 49 | 24.5 | 24.8 | 24.2 | yes |
| Mar 2012 | 10 Apr 2012 (set by rule) | [27 Jun 2012](https://www1.hkexnews.hk/listedco/listconews/sehk/2012/0627/ltn20120627537.pdf) | 78 | 22.0 | 21.8 | 22.9 | yes |
| Sep 2012 | 10 Oct 2012 (set by rule) | [29 Nov 2012](https://www1.hkexnews.hk/listedco/listconews/sehk/2012/1129/ltn20121129023.pdf) | 50 | 21.6 | 20.3 | 20.8 | no |
| Mar 2013 | [15 Apr 2013](https://www1.hkexnews.hk/listedco/listconews/sehk/2013/0415/ltn20130415433.pdf) | [27 Jun 2013](https://www1.hkexnews.hk/listedco/listconews/sehk/2013/0627/ltn20130627051.pdf) | 73 | 20.7 | 21.6 | 22.4 | yes |
| Sep 2013 | [16 Oct 2013](https://www1.hkexnews.hk/listedco/listconews/sehk/2013/1016/ltn20131016379.pdf) | [27 Nov 2013](https://www1.hkexnews.hk/listedco/listconews/sehk/2013/1127/ltn20131127721.pdf) | 42 | 20.1 | 15.5 | 17.9 | no |
| Mar 2014 | [15 Apr 2014](https://www1.hkexnews.hk/listedco/listconews/sehk/2014/0415/ltn20140415695.pdf) | [25 Jun 2014](https://www1.hkexnews.hk/listedco/listconews/sehk/2014/0625/ltn20140625745.pdf) | 71 | 24.0 | 22.8 | 21.4 | yes |
| Sep 2014 | [15 Oct 2014](https://www1.hkexnews.hk/listedco/listconews/sehk/2014/1015/ltn20141015240.pdf) | [26 Nov 2014](https://www1.hkexnews.hk/listedco/listconews/sehk/2014/1126/ltn20141126278.pdf) | 42 | 23.9 | 26.3 | 24.8 | no |
| Mar 2015 | [15 Apr 2015](https://www1.hkexnews.hk/listedco/listconews/sehk/2015/0415/ltn20150415375.pdf) | [25 Jun 2015](https://www1.hkexnews.hk/listedco/listconews/sehk/2015/0625/ltn20150625178.pdf) | 71 | 24.3 | 23.3 | 23.1 | yes |
| Sep 2015 | [14 Oct 2015](https://www1.hkexnews.hk/listedco/listconews/sehk/2015/1014/ltn20151014485.pdf) | [26 Nov 2015](https://www1.hkexnews.hk/listedco/listconews/sehk/2015/1126/ltn20151126319.pdf) | 43 | 22.7 | 24.3 | 24.5 | yes |
| Mar 2016 | [13 Apr 2016](https://www1.hkexnews.hk/listedco/listconews/sehk/2016/0413/ltn20160413406.pdf) | [23 Jun 2016](https://www1.hkexnews.hk/listedco/listconews/sehk/2016/0623/ltn20160623185.pdf) | 71 | 23.7 | 24.4 | 23.0 | no |
| Sep 2016 | [19 Oct 2016](https://www1.hkexnews.hk/listedco/listconews/sehk/2016/1019/ltn20161019237.pdf) | [24 Nov 2016](https://www1.hkexnews.hk/listedco/listconews/sehk/2016/1124/ltn20161124176.pdf) | 36 | 28.0 | 26.3 | 25.5 | yes |
| Mar 2017 | [19 Apr 2017](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/0419/ltn20170419303.pdf) | [29 Jun 2017](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/0629/ltn20170629257.pdf) | 71 | 23.8 | 24.2 | 25.3 | yes |
| Sep 2017 | [23 Oct 2017](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/1023/ltn20171023237.pdf) | [29 Nov 2017](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/1129/ltn20171129301.pdf) | 37 | 26.2 | 25.6 | 25.3 | yes |
| Mar 2018 | [18 Apr 2018](https://www1.hkexnews.hk/listedco/listconews/sehk/2018/0418/ltn20180418369.pdf) | [27 Jun 2018](https://www1.hkexnews.hk/listedco/listconews/sehk/2018/0627/ltn20180627366.pdf) | 70 | 25.2 | 25.9 | 26.0 | yes |
| Sep 2018 | [18 Oct 2018](https://www1.hkexnews.hk/listedco/listconews/sehk/2018/1018/ltn20181018360.pdf) | [28 Nov 2018](https://www1.hkexnews.hk/listedco/listconews/sehk/2018/1128/ltn20181128383.pdf) | 41 | 23.7 | 23.4 | 24.3 | yes |
| Mar 2019 | [17 Apr 2019](https://www1.hkexnews.hk/listedco/listconews/sehk/2019/0417/ltn20190417299.pdf) | [27 Jun 2019](https://www1.hkexnews.hk/listedco/listconews/sehk/2019/0627/ltn20190627545.pdf) | 71 | 27.1 | 24.8 | 24.3 | yes |
| Sep 2019 | [17 Oct 2019](https://www1.hkexnews.hk/listedco/listconews/sehk/2019/1017/2019101700568.pdf) | [28 Nov 2019](https://www1.hkexnews.hk/listedco/listconews/sehk/2019/1128/2019112800668.pdf) | 42 | 29.9 | 29.4 | 28.6 | yes |
| Mar 2024 | [18 Apr 2024](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0418/2024041801822.pdf) | [28 Jun 2024](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/0628/2024062801328.pdf) | 71 | 26.7 | 27.7 | 27.0 | no |
| Sep 2024 | [17 Oct 2024](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/1017/2024101700973.pdf) | [26 Nov 2024](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/1126/2024112600546.pdf) | 40 | 32.7 | 31.0 | 29.5 | yes |
| Mar 2025 | [17 Apr 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0417/2025041701413.pdf) | [27 Jun 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0627/2025062700235.pdf) | 71 | 33.4 | 33.9 | 31.9 | yes |
| Sep 2025 | [21 Oct 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/1021/2025102100772.pdf) | [27 Nov 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/1127/2025112701430.pdf) | 37 | 34.7 | 35.4 | 34.8 | no |
| Mar 2026 | [21 Apr 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0421/2026042101218.pdf) | [25 Jun 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0625/2026062501470.pdf) | 65 | 38.0 | 38.1 | 36.9 | yes |
| Sep 2026 | [22 Oct 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1022/2026102200945.pdf) | [26 Nov 2026](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1126/2026112601244.pdf) | 35 | 24.3 | 28.5 | 30.8 | yes |

Every half, both companies: `periods.csv`.

## Next

**Luk Fook, October 2026 to March 2027.** Forecast date: the sales update in mid April 2027. Results: about late June 2027 (from past years, not announced).

- **Provisional today: 15.2%** if gold stays at November's average of US$3,821 (11.5% at 10% lower, 18.4% at 10% higher). December to March gold and the two sales updates are missing.
- **We would not trust it as it stands.** It would be Luk Fook's lowest margin in our data, and the formula was far too low in the last fast fall (doubt 3).
- **To beat:** 22.1% (the hardest rival), 24.3% (last half, and also the 4-month rule).

**Chow Sang Sang, July to December 2026:** 25.4% by the same formula, results about late March 2027. For the record only; the test failed.

## Sources and terms

- **[HKEXnews](https://www.hkexnews.hk/):** results, alerts and quarterly updates, 158 papers, read by script. This rests on permission from HKEX that the owner reported on 21 December 2026; we have not seen it. Links and pages are in `raw.csv` and `updates.csv`; the papers stay on our computer. Nothing was refused.
- **World Bank Pink Sheet** (gold, monthly average, file of 2 December 2026, CC BY 4.0) and **European Central Bank** exchange rates, both copied from earlier tests in this project.
- **[Quartr](https://web.quartr.com/):** company calls, for guidance only.
- **Read by eye:** Chow Sang Sang's product shares since 2019 (pie charts) and one 2013 update (a picture).
- **Seen before the rules were fixed:** Luk Fook's margins for September 2026, 2025, 2021 and 2020, and the direction, not the size, of 13 others (both companies). The full list is in `frozen_choices.json`.
- **Rule slips:** none known to the testers; see the correction of 26 December 2026 above on the order of work.

Forecasts of a reported figure, not investment advice.
