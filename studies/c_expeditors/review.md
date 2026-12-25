# Review: Expeditors ocean net revenue (26 December 2026)

**Agree: skip.** My own code gives a miss of 7.08% against 5.90% for the plain rule using OOCL's price and boxes, with 13 of 31 won. The tester reported 7.07%, 5.73% and 14.

## The rebuild

- **The gap has one cause.** `score.py` drops January to March 2013 from every fitted number without saying so. The frozen text includes it. When I drop it too, I get the tester's numbers exactly (`out_review.txt`).
- **Fragility:** still skip with any one quarter out (31 of 31), any two out (465 of 465), any year out (8 of 8), and in all 25 mixes of price delay and Kuehne+Nagel share.

## Without any outside report in the rivals

| Forecast | Hardest rival | Miss | Won | Last 8 | Word |
|---|---|---|---|---|---|
| Our formula | last quarter | 7.08% against 6.61% | 14 of 31 | 2 | **skip** |
| Plain OOCL rule, as frozen | last quarter | 5.90% against 6.61% | 15 of 31 | 5 | skip |
| Plain OOCL rule, as the tester ran it | last quarter | 5.73% against 6.61% | 16 of 31 | 5 | caution |

**The plain OOCL rule is no pass.** It was promoted after the score, so even "caution" would not count. It also turns to skip when the missing quarter is put back, or when the rival is halfway between last quarter and the four-quarter average (6.44%).

## Rivals nobody named

| Rival | Miss |
|---|---|
| OOCL boxes, with half its price move, nothing fitted | 5.52% |
| OOCL sales growth, nothing fitted | 5.62% |
| Halfway between last quarter and four-quarter average | 6.44% |
| Last quarter with its usual seasonal change | 6.46% |

All four beat our formula. I chose them after the score, so they show only that the skip is safe.

## Dates and figures

- **OOCL:** all 47 dates are printed on the saved notices. **Kuehne+Nagel:** all 44 are on the saved pages. Expeditors' dates match data.sec.gov's list. OOCL was always first, by 4 to 46 days; Kuehne+Nagel always comes after Expeditors for October to December.
- **Expeditors:** I opened eight releases on Quartr: April to June 2015, 2024 and 2026; July to September 2017, 2024 and 2026; October to December 2019 and 2025. Every ocean revenue and cost matched. Reprints a year later differ by at most $2,000 in ocean net revenue.
- **OOCL and Kuehne+Nagel inputs:** box totals match 45 notices by script and two by hand (the text swaps their columns). Kuehne+Nagel's profit matches in 11 sets of accounts.
- **Order:** rules were committed 16 minutes before the inputs, but the inputs only 8 seconds before the score. The commits cannot prove the score was not run earlier.

## What came from Expeditors' own sites

I visited none of them. This is from the request log and saved files.

| Site | Taken |
|---|---|
| investor.expeditors.com | robots file asked for twice (404); press release of 17 January 2020; list of investor answers; ten sets of answers (20 May and 31 August 2022, 24 August 2023, 5 March 2024, 13 January, 14 May and 14 November 2025, 23 March, 20 May and 11 August 2026) |
| www.expeditors.com | robots file, then the home page 11 seconds later |
| web.expeditors.com | robots file (404), then the terms |

- **No scored figure depends on them.** Revenue and cost come from Quartr, dates from data.sec.gov. No company number entered the score.
- **Available elsewhere:** that guidance was given in January 2020 (Quartr's copy of the results release), and the filing dates of that guidance and all ten sets (data.sec.gov).
- **Rests only on the investor site:** the guidance range and its lack of an ocean figure; the words of the ten sets, including "We do not provide guidance"; and so most of the finding that Expeditors gives no ocean hint. If a hint did exist, it could only make the rival harder.
- **My view:** it should not have been used without asking. The company bars Anthropic's robots by name on its main site. Its terms cover all its websites and say content may not be used without permission unless the law allows it.

## Tables in git

**No publisher table is in git,** now or in this folder's history. One small leak: four OOCL totals (boxes and revenue, April to June 2012 and 2013) are typed into `make_oocl.py`. They come from the Hong Kong exchange's site, whose tables we keep local. I left the script alone; removing them would not clear the history.

## Fixed in results.md

Each is dated: the missing quarter; the weaker clue; the sources for company hints; the terms, wrongly described as "copyright only"; the 8 seconds; the four OOCL totals; the source of the 16 February 2027 date.

## Still open

- Expeditors held an investor day on 18 November 2026 and spoke of guidance. I did not read it in full. Read it before any forecast for October to December 2026.
- The Hong Kong exchange's permission is reported by the owner; I have not seen it.
- I did not check the exchange rates against the European Central Bank.
