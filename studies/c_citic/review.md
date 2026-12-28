# Independent review: CITIC Securities, 28 December 2026

**I agree: skip.** Own code: `review.py`, output `out_review.txt`.

| | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Won | 24 of 44 | 21 of 44 |
| Last 8 | 4 | 2 |
| Our miss against the hardest simple forecast | 12.8% against 13.9% | 14.1% against 14.3% |

## Rebuilt
- **Turnover:** all 46 quarters from 2,796 saved day pages. Same totals.
- **Score:** 44 forecasts and 744 simple forecasts. Everything matches on both measures.
- **Fees:** all 73 entries read directly from saved Hong Kong papers match, and their dates match the papers' links. I read over ten myself.
- **First halves from October reports:** I found no August report either. Profit worked out the same way matches the July notices within 0.4%, except 2016 (1.5%). So restated fees are unlikely, not ruled out. Without the eight third quarters that use them: still skip.
- **2017:** I read the page Quartr had refused. It differs by 0.01 million yuan from the 2018 report. No effect.

## Is "skip" firm?
- **Yes.** The hardest forecasts use only published fees, share prices, trading days and monthly notices, all in print on the forecast date.
- It becomes "caution" only if share prices are taken away from the simple forecasts. Our rules allow them.
- **Harder rivals exist and only lower it.** I tried 2,137 half-and-half mixes after the score. On the first measure 8 beat every named forecast, on the second 46. Against each of them: skip.
- **The sister test's rivals:** its mix is weaker here (17.1% / 15.1%). East Money's report was out in time for six quarters and beat our formula in five.

## The side version (half our formula, half last quarter)
- Numbers right: 9.1% / 9.2%; 30 and 26 of 44 won; last 8: 6 and 5. Against my mixes too: caution.
- **Worth:** a hint that turnover helps when its swings are halved. But it is one of four versions, seen on these same quarters, and in 2017 to 2019 it is skip.
- **Fair test:** CITIC's results from the last quarter of 2026 on, rule fixed first. Untested brokers answer sooner but share the same booms.

## Slips
1. **Before any push:** `check_inputs.py` holds typed daily turnover for 14 days, although results.md said daily values stay local. Commit 7433abb, not pushed at the time of this review. (Done afterwards: the 14 values were moved to a local file and taken out of that commit before anything was published.)
2. `net.py` after the freeze only looks for its turn more often. Shortest gap between requests, both studies together: 8 seconds on hkex.com.hk, 10 on hkexnews.hk.
3. Profit for the first half of 2024 is missing in `prints.csv`. No effect.
4. Reader faults were fixed before the score. Commits are in the right order; rules and scorer unchanged.
5. No personal details or headlines. The Hong Kong permission is stated as reported by the owner on 21 December 2026.

Requests: 5, all Quartr.
