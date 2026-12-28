# Independent review: CITIC Securities, 28 December 2026

**I agree: skip.** Own code: `review.py`, output `out_review.txt`.

| | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Won | 24 of 44 | 21 of 44 |
| Last 8 | 4 | 2 |
| Average miss, ours against the hardest simple forecast | 12.8% against 13.9% | 14.1% against 14.3% |

## What I rebuilt
- **Turnover:** all 46 quarters from the 2,796 saved day pages. Same totals and day counts.
- **Score:** the 44 forecasts and all 744 simple forecasts. Counts, misses and hardest forecasts match on both measures.
- **Fees:** all 73 entries read directly from saved Hong Kong papers match to the last digit, and their dates match the papers' links. I also read the lines of 12 quarterly reports, among them those behind the first halves of 2012 to 2019.
- **First halves from October reports:** I found no August report either. Profit worked out the same way matches the July notices within 0.4%, except 2016 (1.5%). That speaks against restated figures, but does not prove it for fees. Without those eight third quarters: still skip.
- **2017:** I read the page Quartr had refused. It differs by 0.01 million yuan from the 2018 report. No effect.

## Is "skip" firm?
- **Yes.** The hardest forecasts use only published fees, share prices, trading days and monthly notices, all in print on the forecast date. Without any company notice it is still skip.
- It becomes "caution" only if share prices are taken away from the simple forecasts. A public price is a free step by our rules.
- **Harder rivals exist and only lower it.** After the score I tried 2,137 half-and-half mixes. On the first measure 8 beat every named forecast, on the second 46. Against each of them: skip. The best of so many looks better than it is.
- **The sister test's rivals:** its mix is weaker here (17.1% / 15.1%). East Money's earlier report was out in time for six quarters and beat our formula in five.

## The side version (half our formula, half last quarter)
- Numbers right: 9.1% / 9.2%; 30 and 26 of 44 won; last 8: 6 and 5. Against all my mixes too it stays "caution" on the lower measure.
- **Worth:** a good hint that turnover helps when its swings are halved. But it is one of four versions, seen on these same quarters, and in 2017 to 2019 it is skip.
- **Fair test:** CITIC's results from the last quarter of 2026 on, with the rule fixed first. Twelve quarters take three years. Untested brokers give an answer sooner, but share the same booms. China Galaxy is used up.

## Slips
1. **For the main session, before any push:** `check_inputs.py` holds typed daily turnover for 14 days, although results.md said daily values stay local. It is in commit 27f3bb1, not pushed at the time of this review.
2. `net.py` after the freeze: it only looks for its turn more often. The shortest gap between requests, both studies together, was 8 seconds on hkex.com.hk and 10 on hkexnews.hk.
3. Profit for the first half of 2024 is missing in `prints.csv`. One guess lacked a value for one quarter. No effect.
4. Shenzhen's number of shares is zero on the last two pages of September 2026. The day before was used. It touches only one shorter version.
5. Reader faults were fixed before the score. Commits are in the right order; rules and scorer are unchanged.
6. No personal details, local paths or headlines. The Hong Kong permission is stated as reported by the owner on 21 December 2026, not seen by us.

Requests: 5, all Quartr. None to Hong Kong.
