# The importer's clock: does the old dollar rate tell a shop's gross margin? (26 December 2026)

**Verdict: skip.** Tested on 74 quarters of three Nordic shop groups. The forecast missed by 1.07 points on average. The hardest simple rival missed by 1.08, and our forecast was closer in only 36 of 74. No firm beat its own hardest rival under the fixed rule (Europris had the smaller miss, but was closer in only 10 of 27). An independent review rebuilt the scores and agrees (review.md; its corrections are marked below).

**Gross margin** is what is left of each 100 of sales after paying for the goods sold.

**The idea.** A shop that buys in dollars and sells in kronor or kroner should feel a currency move about one stock life plus 60 days later.

**The formula, fixed before any counted margin was read.** Margin a year ago, plus part of the effect of the older dollar rate, plus half of what last quarter's change left unexplained. The dollar share, hedging (rates fixed ahead) and stock days come from each firm's oldest reports. The part that shows up in the margin is learned from earlier quarters.

## Scores (counted quarters end outside 2020 to 2023)

| | Quarters | Our miss, points | Hardest rival's miss | Ours closer |
|---|---|---|---|---|
| **Pool** | 74 | 1.07 | 1.08 (plain dollar change on the year-ago margin) | 36 of 74 |
| Clas Ohlson (krona) | 24 | 1.11 | 1.05 (plain dollar, own fit) | 13 of 24 |
| Kid (krone) | 23 | 1.27 | 0.94 (average of last four) | 14 of 23 |
| Europris (krone) | 27 | 0.83 | 0.84 (plain dollar) | 10 of 27 |
| Last eight of each firm | 24 | | | 12 of 24 |
| All, with 2020 to 2023 | 118 | 1.37 | 1.34 | 59 of 118 |

- **By currency, against the pool's hardest rival:** 14 of 24 in kronor, 22 of 50 in kroner.
- **What the dollar adds:** 0.04 points over the same formula with no currency at all (1.11).
- **What stock days and hedging add:** 0.01 points over a plain dollar change.
- **Stock age:** own stock days give 1.07. Flat ages of 3, 4, 5 and 6 months give 1.08 to 1.09. So each firm's own clock hardly matters.
- **Lead:** the forecast is ready on the 7th of the month after the quarter. Results follow 22 days later at Europris, 30 at Clas Ohlson and 38 at Kid (middle values).

## Why it fails

- **Shops change their prices.** The learned share of the currency effect was about a quarter until 2019, then fell to zero from 2023. Since then the formula has made no use of the dollar.
- **One unusual period did this.** In 2020 to 2023 margins moved against the formula. Kid's reports blame dear freight for the fall in 2022. Learning without those years gives a miss of 1.06, still a skip.
- **There is a faint link.** In 2016 to 2019 the full effect went with the margin change (correlation 0.36). From 2024 it did not (-0.04), though Clas Ohlson and Europris alone still show some.

## Checks

- **Leaving out any quarter, single result, year or firm:** skip every time.
- **Side versions:** no hedging 1.10, full effect 1.49, nothing carried over 0.99. The last was closer in 41 of 74 and beat two firms' own rivals, but is still a skip. It was picked out after the scores were seen, so it proves nothing. *Added by the review:* with the left-out quarters counted (see below) its miss is 1.05 against 1.03, so even that small lead goes.
- **Kid's own remark:** in May 2019 it said margins for the rest of 2019 would be at 2017 levels. That covers three counted quarters; ours was closer in one. With it in the rival's place, ours is closer in 36 of 74 and the rival's miss falls from 1.08 to 1.05, below ours.
- **Seen beforehand:** none of the margins seen before the freeze is a counted quarter. *Added by the review:* the two Clas Ohlson figures without a period in the idea notes are the quarter May to July 2025 and its restated year-ago figure. So the idea was partly suggested by a quarter that the rule leaves out.
- **A stronger plain rival (added by the review):** halfway between the year-ago margin and the average of the last four misses by 0.96. It was not named beforehand, so it does not decide, but it points the same way.
- **Separate stories:** six dollar swings of 10% or more against the krone since 2014, seven against the krona. Krona and krone moved together (correlation 0.83), so this is nearer one story than two.

## Quarters left out, by the fixed rule

- **Clas Ohlson, May 2025 to April 2026:** new cost layout; the year-ago margin was restated by 6.8 points.
- **Kid, October 2016 to September 2017:** new hedge accounting; restated by up to 2.1 points.
- **Correction by the review, 26 December 2026:** seven of these eight quarters could have been forecast fairly. Clas Ohlson printed all four year-ago margins on the new layout on 12 June 2025, before the first of these forecasts. Kid printed its restated 2016 quarters on 13 February 2017, in time for three. Leaving them out follows the fixed rule, but it was not forced by missing figures. **With the seven counted: our miss 1.05, hardest rival 1.03, ours closer in 38 of 81 (14 of 28 in kronor, 24 of 53 in kroner). Still a skip.**
- After Kid bought Hemtex and Europris bought ÖoB, the old business's own printed margin is used.

## Next forecasts (a record only, given the verdict)

| Firm | Quarter | Forecast |
|---|---|---|
| Europris, segment Norway | October to December 2026 | 46.3% |
| Kid, segment Kid Interior | October to December 2026 | 60.5% |
| Clas Ohlson | November 2026 to January 2027 | 47.2% |

The dollar plays no part in these, because the learned share is zero. A year ago the results came on 29 January, 11 February and 11 March. The 2027 dates were not looked up.

## Sources and terms

- **Clas Ohlson, Europris:** Quartr, licensed for internal research. About 75 calls.
- **Kid:** 46 quarterly reports from investor.kid.no. Its robots file allows everything. No terms of use were found, only a privacy page. Some results dates and stocks are from Quartr.
- **Exchange rates:** European Central Bank, from the file already used in the c_stock_clock study.
- Margins and quarter-by-quarter scores stay in the local data folder. Their fingerprints are in local_files.sha256.

## Order and slips

- Rules were committed first (695012a), then inputs (d3257ff), then the first scoring run (4958c6b, out_first.txt, unchanged). The request log shows the first Kid report covering a counted period was fetched eight seconds after the rules. For the Quartr reports there is no log, so their order rests on the tester's word. The score followed the inputs by 28 seconds.
- **Change before scoring, but after the margins were collected:** one rival no longer mixes old and new accounting (frozen_amendment.json). It helped that rival (miss 1.30 instead of 1.43), which is not the hardest one either way.
- **Slip 1:** once, two Quartr calls went out in one message.
- **Slip 2:** the central bank's data site now bars AI agents in its robots file. That file was read twice; nothing else was fetched there. Its terms were not re-read.
- **Slip 3:** a note on how many Europris margins were worked out gave the wrong count; corrected, no figure changed.
- **From the earlier session:** Kid's home page was opened before its privacy page. Mr Price's terms were opened without a separate look at that address's robots file. Lovisa's robots file held text aimed at AI agents; it was ignored and the shop dropped.
- **Limits:** the dollar share and hedging are kept as in the oldest reports, though Clas Ohlson later hedged three to nine months ahead. Other shops had too little history (list in the first version of this file, in git).
