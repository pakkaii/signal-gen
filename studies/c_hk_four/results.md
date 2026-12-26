# Geely, China Eastern, Air China and Cathay Pacific: revenue from their own monthly notices (23 December 2026)

**Later note (26 December 2026): Geely is lowered to "build with caution".** Once simple forecasts know the working days and the usual season, ours won 18 of 30 periods and only 1 of the last 8. See the [recheck](../recheck_passes/findings/geely.md).

**Question.** Each month Geely (a Chinese carmaker) publishes how many vehicles it sold, and the three airlines publish how much passenger and cargo traffic they carried. Do those counts give revenue before the results?

**Short answer: worth building for Geely, with one warning. Caution for China Eastern and Air China. Skip Cathay.**

| Company | Won outside 2020 to 2023 | Last 8 | Our miss | Hardest simple forecast's miss | Verdict |
|---|---|---|---|---|---|
| **Geely** | **25 of 30 (83%)** | 7 of 8 | 5.8% | 12.4% | **Worth building** |
| **China Eastern** | 16 of 26 (62%) * | 3 of 8 * | 3.4% | 7.4% * | **Caution** |
| **Air China** | 17 of 26 (65%) | 5 of 8 | 5.1% | 7.3% | **Caution** |
| **Cathay Pacific** | 8 of 19 (42%) | 3 of 8 | 5.8% | 6.8% | **Skip** |

\* Against a different simple forecast from the one our frozen rule picked. See "China Eastern" below.

- **The warning on Geely: vehicle counts have not beaten simple growth lately.** The simple forecast fixed for Geely is "same as last period". Against another one, "same period a year ago times latest growth", Geely still wins 22 of 30 overall, but only 3 of the last 8, with a larger miss (7.1% against 6.4%).
- **Cathay was closer on average but lost more often than it won.**

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any volume or revenue was read, and carried over unchanged from the [Great Wall and China Southern tests](../c_hk_trio/results.md). Nothing is fitted.

- **Geely:** last period's revenue x the change in vehicles sold. Vehicles sold by its joint-venture brands (Lynk & Co until the end of 2024, and Livan) are left out, because their sales are not in Geely's revenue. Periods are half-years up to 2023 and quarters from April 2024, when quarterly results began.
- **The airlines:** revenue in the same period a year ago x the growth in traffic, with each kind of traffic counted at last year's average fare, x last period's yearly change in revenue per unit of traffic. Quarters for the two Chinese airlines, half-years for Cathay.

The forecast date is the day the notice for the period's last month comes out. A **win** means our miss was smaller than the hardest simple forecast's.

| Periods | Geely won | Miss, ours / rival's | China Eastern won, frozen rival | Miss | Air China won | Miss | Cathay won | Miss |
|---|---|---|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **25 of 30** | **5.8% / 12.4%** | **23 of 26** | **3.4% / 7.6%** | **17 of 26** | **5.1% / 7.3%** | **8 of 19** | **5.8% / 6.8%** |
| Last 8 | 7 of 8 | 7.1% / 11.8% | 6 of 8 | 5.6% / 6.9% | 5 of 8 | 4.7% / 5.4% | 3 of 8 | 28.1% / 21.1% |
| 2020 to 2023 | 7 of 8 | 7.9% / 25.5% | 13 of 16 | 11.6% / 66.1% | 14 of 16 | 13.4% / 58.7% | 6 of 8 | 35.5% / 45.5% |

Cathay's last 8 include 2022 and 2023, when travel restarted.

**Lead before the results:** Geely 28 to 84 days, usually about 47. China Eastern 9 to 76, usually about 29. Air China 4 to 76, usually about 30. Cathay 14 to 62, usually about 36.

## China Eastern: why a pass is recorded as caution

By our frozen rule China Eastern passes: 23 of 26 and 6 of the last 8 against "same quarter a year ago". That rival was picked because the other candidate, "a year ago times latest growth", had one terrible quarter: it was 84% off in January to March 2024, just after flying restarted. Leave out that one quarter and the pick changes.

Against the growth forecast China Eastern wins 16 of 26 and 3 of the last 8. An older project rule says the simple forecast that was harder on the scored periods decides, and that is the growth one (7.4% against 7.6%). So it is caution. Switching rivals after the scores were known is only acceptable here because it lowers the verdict.

## How fragile is Geely?

- "Same as last period" stays the hardest rival however we pick it, except on the last 8 alone.
- No era carries it: 8 of 10 in 2010 to 2014, 8 of 10 in 2015 to 2019, 9 of 10 from 2024.
- Four wins were by less than one point. Losing all four would give 21 of 30 (70%) and 5 of the last 8, just enough.
- It still meets both win conditions with every forecast shifted by up to 2%, and in 93% of trials with random errors of about 3% added. Shifted down 3%, it falls to 20 of 30.
- Counting the joint-venture brands or not makes little difference (24 or 25 of 30).

## Weak points

- **Prices and mix are not in Geely's forecast.** Its revenue per vehicle rose from about RMB 47,000 to 122,000, so it tends to run low when prices rise. January to March 2025 was 18% too high.
- **The airlines' fares are assumed to carry on.** For July to September 2026 Air China's forecast was 14% too high and China Eastern's 11%, after fares jumped the quarter before. China Southern missed the same way, by 13%.
- **The three Chinese airlines are not separate evidence.** They share a market. Pooled, they won 58 of 78 quarters outside 2020 to 2023 against each one's own rival, but only 16 of the last 24 (5.1% against 5.7%).
- **Changes in what is counted:** Air China dropped its freight airline from its traffic in 2019 and added Shandong Airlines in 2023; China Eastern sold its freight arm in 2017; Lynk & Co joined Geely's revenue in 2025. Without those periods: Geely 22 of 26, China Eastern 18 of 21, Air China 15 of 21.
- **Cathay's group revenue includes other airlines** (HK Express since 2019, and Air Hong Kong) that are not in the traffic used.
- **Air China's 2015 fares** use traffic worked back from a notice of January 2017, though they feed two 2016 forecasts. The total agrees with the printed average fare within 0.1%.
- We did not compare with analysts' forecasts, or read documents published only in Chinese.

## Other rival forecasts looked for

No revenue target, range or early figure was found in 54 profit alerts and updates, 7 Geely share-plan notices, the results documents or Quartr. Geely's targets are for vehicles sold. Ten China Eastern "results estimates" were first missed by our title filter; the reviewer spotted this. Opened afterwards, they give profit only.

## Checks

An independent reviewer rebuilt every forecast with separate code and matched all of them. They checked samples of revenue, volumes and fares against the source PDFs and found no wrong number. They recommended caution on China Eastern. First outputs are kept (`out_*_first.txt`), and nothing in them changed after review. `robust.py` and `out_robust.txt` were added after it.

Before scoring we caught one error of our own: Cathay's cargo traffic for early 2012 was first worked out from group cargo revenue, which includes another airline. See `frozen_amendment.json`.

## Sources

- Notices, results and alerts: [HKEXnews](https://www.hkexnews.hk/). The site's terms forbid scripts without permission. The owner reports written permission from HKEX for academic research (21 December 2026), which we have not seen. Volume and fare tables are not republished.

## Live forecasts

Forecasts of October to December 2026 will be saved before the results by `forecast_live.py`: Geely on 7 January 2027, Air China and China Eastern on 18 January. Rehearsed on October to December 2025 and July to September 2026, the script gave the same forecasts as the study. All three are on the [scoreboard](../scoreboard/SCOREBOARD.md). Geely is shown against both rivals: "same as last quarter", which counts, and "a year ago times latest growth", which has been the tougher one lately.
