# MARA: does its own mining pool's on-chain record forecast the bitcoin it produced? (19 December 2026)

**Question.** MARA Holdings, a bitcoin miner, published the bitcoin it produced each month, 0.5 to 5.5 days after the month ended, until September 2025; since then it reports quarterly. MARA mines mostly through its own private pool, "MARA Pool". Every block that pool finds, and its reward, is public on the bitcoin blockchain within minutes; the free mempool.space explorer labels the pool's blocks. Adding up the pool's rewards should count most of what MARA produced.

**Short answer: build with caution, close to worth building.**
- The method fixed in advance beat every simple forecast in almost every month, by a wide margin.
- It is held at caution because two of the last eight months had been seen before the method was fixed.
- That cannot change for the monthly figure, because MARA no longer publishes it.
- The useful next step is a forward test on the quarterly figure, where the lead is about six weeks.

These are forecasts of a reported figure, not investment advice.

| Fixed method: MARA Pool's rewards in the month x last month's ratio of BTC produced to pool rewards | Wins against 'same as last month' | Our average miss | Simple forecast's miss |
|---|---|---|---|
| January 2024 to September 2025 (all months outside 2020 to 2023) | 20 of 21 | 1.47% | 15.45% |
| Same, without April 2024 (the halving of the block reward) | 19 of 20 | 1.39% | 15.96% |
| Same, before the last 8 months | 12 of 13 | 1.85% | 16.98% |
| Last 8 months | 8 of 8 | 0.85% | 12.95% |
| Last 8, the 6 not seen before freezing | 6 of 6 | 0.68% | 11.49% |
| All months, 2021 to 2025 | 42 of 50 | 5.13% | 23.04% |

"Same as last month" was the hardest of six simple forecasts. It was fixed on the months before the last 8. A seventh simple forecast, added on review, scales last month by the number of days; the method beat it in 17 of 21 months (miss 1.47% against 14.2%).

**Why it works.** The release says its block counts are "MARAPool only". In 25 of the 31 months where MARA gave a count, the pool count from mempool.space matches it exactly. In the other six the release is higher by one to four blocks. What MARA produced beyond the pool comes from joint ventures (Abu Dhabi and Paraguay) and some hashrate mined outside its pool. That extra was 7 to 14% of output in 2024 and 2025, and it moved in steps, so last month's ratio carries it. Before mid-2023 MARA mined a large share outside its pool, so the ratio jumped (1.5 to 1.6 in early 2023, and no pool blocks at all from 11 June to 7 August 2022). Those years are inside 2020 to 2023 and do not count for the bar.

**Checks.**
- *Lead.* Measured from release times, read as US Eastern time: 12 to 132 hours after the month ended, median 84. The quickest was June 2025 (released 1 July, 08:05).
- *Last days left out.* With the last 3 days of each month left out (the sum scaled up for the missing days), the method still wins 17 of 21 and 7 of the last 8; with 5 days left out, 15 of 21 and 6 of 8.
- *Month boundaries.* MARA's counts match calendar months in UTC (25 of 31 exact). US Eastern months match worse and score worse (19 of 21).
- *Data then and now.* Blocks cannot change after a few confirmations; none of the 10,121 is stale. Every block carries MARA's own tag or one of its payout addresses. Whether mempool.space labelled every block in real time (for example after an address change on 23 April 2025) is unverified.
- *Rewards.* The reward of every block equals the block subsidy plus its fees.
- *Earlier disclosure.* None found: no daily or weekly production figure from MARA.

**Why only caution.**
- *Seen months.* The idea scout read the July 2025 release, which also prints June 2025. Both are among the last 8 months. The 6 unseen months were all won, but the rules ask for a clean 8, as with Adani Power and Eneva.
- *Short lead.* Monthly, the lead is half a day to five days. The same kind of lead was accepted for Ryanair and Wizz Air, and the result holds with 3 to 5 days left out.
- *Not a market edge.* Anyone watching the pool sees the same count.
- *Cannot be lifted on the monthly figure.* MARA stopped its monthly releases after September 2025.

**Next step.** A forward test on the quarterly figure, which MARA now reports in its quarterly letter about six weeks after the quarter. Sum the pool's rewards for October to December 2026, take the ratio of the third quarter of 2026 (2,247 BTC against 2,025.66 BTC of pool rewards, 1.109), and save the forecast before the fourth-quarter letter (about late February 2027). Too few quarters exist yet to judge.

**Corrections on review.**
- The frozen choices said other months had been seen by the scout. The request log shows only July 2025 (with June 2025 in its comparison column) and the third quarter of 2026.
- The halving was in April 2024, not May; both views are shown above.
- reported.csv is now built by `build_reported.py` from the extractions; a failed first parser was removed.
- The six months where blocks won differ from the pool count are listed in `corrections_output.txt`.
- A simple forecast using MARA's stated hashrate was not scored.

**Data.**
- MARA Pool's blocks from the mempool.space public API (10,121 blocks, May 2021 to 19 December 2026; its terms disclaim warranty and set no limits on use).
- MARA's 56 monthly production releases from ir.mara.com, read twice independently; the two readings agree on all 54 monthly figures.
- First-published figures throughout. December 2024 was later restated from 890 to 865; using 865 changes nothing.

**Files.** `frozen_choices.json`, `get_data.py`, `pool.py` -> `pool_monthly.csv`, `build_reported.py` -> `reported.csv`, `score.py` -> `months.csv`, `scores.csv`, `score_first_run.txt`, `checks.py` -> `checks_output.txt`, `corrections.py` -> `corrections_output.txt`.

**Forward test set up (22 December 2026).** `frozen_quarterly.json` fixes the quarterly form before October to December 2026 ended: MARA Pool's rewards in the quarter x the last published quarter's ratio. `quarterly_reported.csv` holds the quarterly figures: sums of the monthly releases to Q3 2025, then the quarterly letters from Q4 2025, read through Quartr with the owner's standing permission. The pool's block counts equal the letters' blocks won in all four quarterly letters (595, 653, 700, 644). As information on seen quarters, the form missed by -1.8%, -0.5% and -0.9% in Q1 to Q3 2026, against -10.5%, -7.2% and +7.8% for 'same as last quarter'. `forecast_live.py 2026Q4 --fetch` is scheduled for 4 January 2027; MARA's letter is expected in late February 2027.
