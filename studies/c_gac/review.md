# Independent review of the GAC test (25 December 2026)

**It reproduces, and "build with caution" is upheld, on the weak side of caution.** The reviewer did not take part in the test. Numbers are in `out_review.txt` (`review.py`).

| | Won | Our miss | Hardest rival's miss |
|---|---|---|---|
| Outside 2020 to 2023 | 22 of 36 (a pass needs 26) | 9.57% | 12.20% |
| Last 8 | 3 of 8 (a pass needs 5) | 10.97% | 9.66% |
| Outside, before the last 8 | 19 of 28 | 9.18% | 12.93% |
| All, 2020 to 2023 included | 32 of 52 | 9.37% | 13.09% |
| Outside, without the two half-seen quarters | 22 of 34 | 8.67% | 12.22% |

The miss is 22% smaller than the rival's (caution needs 10%) and more than half the quarters are won (61%). Both conditions for a pass fail.

## What was checked

1. **Forecasts.** All 52 forecasts, rivals, results and leads were rebuilt without the study's scorer. None differs from `out_first.txt`.
2. **Order of work.** Rules, then figures, then score, in three commits; the rules, scorer, figures and first score are unchanged since. The rules and the figures are only 67 seconds apart, and readable text of the results was on disk before the rules were committed. Git cannot show that nobody read it. Nothing points to it: the main form copies the one used earlier for BYD.
3. **Cars.** All 54 usable quarter-end notices were read again by the makers' Chinese names: no difference in own-brand or in Honda and Toyota cars. The ventures are left out throughout. Aion sits inside GAC Motor's row until December 2020 and has its own row after; both are counted, so there is no break. The notices have no separate row for Hyptec or exports; they fall inside the makers' rows.
4. **Revenue.** 36 printed totals match Quartr's copies to the last digit shown. They cover the worst miss (2013Q4) and every half-year, nine-month and yearly total used for the last 8 quarters, except nine months of 2024. Nine months of 2021, behind the third-worst miss, was not compared either. For seven quarters Quartr's table gives only a slightly narrower line; ours is 0.8% to 1.2% higher, as it should be.
5. **Results dates.** 47 compared with Quartr. Two differ by one day (2016Q4 and 2018Q4); ours are earlier, which is the careful side.
6. **Timing.** Each counted quarter has a dated notice 14 to 85 days before the results.
7. **Early news.** Titles of all English and Chinese filings between each notice and its results were searched by keyword. No other profit alert or early figure turned up. The alert of 28 September 2026 has no saved text in the study's folder; it was read here and has no revenue in it. The filing of 6 April 2017 was opened: no figures. It points to a longer Chinese reply on the Shanghai exchange's site, which was not opened.

## Problems, most serious first

1. **The recent record is a loss.** Three of the last 8, with a larger miss than simple growth. It rests largely on January to June 2026 (31% too high, then 19% too low). Without those two it is 3 of 6, 6.3% against 8.9%.
2. **The edge hangs on a few quarters.** Without the best one (January to March 2024) or the best two (also January to March 2019) it is still caution, the second time only just. Without the best three it would be skip. This removes only good quarters, so it is a harsh test. Drawing the quarters again at random gives a miss at least 10% smaller in 78% of draws. July to September 2024 was won by 0.2 points.
3. **Cars sold by the makers may not be revenue yet.** Two printed facts fit the swing of early 2026, though neither proves the cause. Overseas revenue rose from 16% to 30% of the total between the first halves of 2025 and 2026. Group inventories rose from RMB 16.4bn to 23.9bn between December and June. Cars on ships or in the group's own sales companies would be counted before they are booked. Revenue per own-brand car moves about 12% a quarter on average.
4. **The preliminary figure of 15 March 2026 is most of the answer.** Revenue from making cars, RMB 69.0bn, is 71% of 2025 revenue. For that quarter the useful lead is 67 days, not 79.

## Rivals

"A year ago x latest growth" is the hardest of the four named, as the frozen rule says. Five others were tried afterwards. The hardest for our forecast was "a year ago x half the latest growth": 18 of 36 won, 9.6% against 11.8%, still caution, but with nothing to spare on wins. No revenue guidance was found; GAC's aims are for cars sold. Analysts' forecasts were not checked.

## Does it add to Geely and Great Wall?

Partly. Its misses hardly move with theirs (correlation 0.16 with Great Wall over 50 quarters, 0.20 with Geely over 10), so it is a separate company result. The idea is the same, and it is the weakest of the three. Against this same rival Geely also won only 3 of its last 8. That repeats a warning: car counts have lately not beaten simple growth at either company.

## Changes and requests

Only the status line at the top of results.md was changed. No other mistake was found in it. Two requests went to hkexnews.hk through net.py: one hit the home page by mistake, the other was the 2017 filing.
