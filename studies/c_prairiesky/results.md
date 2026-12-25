# PrairieSky Royalty: royalty revenue from Canadian oil and gas prices (25 December 2026)

**Question.** PrairieSky Royalty (Toronto PSK) owns oil and gas land in western Canada and takes a share of what others produce there. Can public oil and gas prices give its quarterly royalty production revenue before it reports?

**Verdict: not testable for now.** Two things stopped it, and nothing was scored:

1. **The company's website.** Its legal notice warns against unauthorized copying. The 2015 to 2019 reports would have to come from there.
2. **Too few quarters elsewhere.** Quartr starts at January to March 2020. Only **11** quarters outside 2020 to 2023 have been reported, and the rule asks for at least 12.

This says nothing about whether the idea works. No forecast was made and no company report was opened.

## The website's terms

The robots file allows everything and asks for 60 seconds between requests. The [legal notice](https://www.prairiesky.com/legal-notice/) says, near the end:

> "Any unauthorized use regarding publication, copying or modification of information on this website, including trademarks, tradenames and design marks, may violate applicable legislation and may result in legal action."

It gives no permission for private use and does not mention scripts. It also says that using the site means agreeing to the notice. This is stronger than "all rights reserved" but weaker than a plain ban. We took the strict reading and stopped. The owner may rule otherwise.

## What Quartr holds

A list of titles and dates only.

| Quarters | Count | Counted? |
|---|---|---|
| 2020 to 2023 | 16 | No |
| 2024 | 4 | Yes |
| 2025 | 4 | Yes |
| January to September 2026 | 3 | Yes |
| **Outside 2020 to 2023** | **11** | One short |

The 2020 reports may show 2019 figures for comparison. Those are not first prints, so they would not count.

## How it can be reopened

- **By permission (better).** PrairieSky could allow scripted private copying of its quarterly reports from 2015 to 2019. That could give about 31 quarters, if the site still holds them. We did not look.
- **By a ruling.** The owner could decide that the notice above does not bar private copying.
- **By waiting.** October to December 2026 would be the 12th quarter. Quartr's calendar shows 8 February 2027. Twelve is the bare minimum, all from three years, so a pass would be weak evidence.

## What we learned about the price data

**Oil: the timing problem can be mostly repaired.** The government's [oil par prices](https://www.alberta.ca/oil-par-prices) are used to work out its own royalties, by grade: light, medium, heavy and ultra heavy. They are not the price PrairieSky receives.

- The [letter of 23 December 2026](https://www.alberta.ca/system/files/em-information-lettter-2026-44-par-prices-for-feb-2027-production-month.pdf) sets February 2027. Its worksheet starts from the "January Contract Month" benchmark at Edmonton or Hardisty, then adjusts for transport and quality.
- So each month's par price reflects the contract month before it. July to September would use the par prices labelled August, September and October.
- The January benchmark was already in print before January began. It cannot contain any price move during January. The US oil price for the month itself is still needed.
- On this timetable the inputs for a quarter are complete about a week before its last month starts. That rests on one dated letter.
- The page links to letters back to 2012. The older ones sit on inform.energy.gov.ab.ca, which did not answer today. Its robots file and terms are unread.

**Gas: probably too late for the last month or more.** The [gas reference price](https://www.alberta.ca/alberta-natural-gas-reference-price) table runs from 1994. On 25 December 2026 October was filled in and November was blank, so a month takes more than 25 days. Results come 13 to 26 days after the quarter ends in July and October. The quarter's last month would then be missing, and in July perhaps the last two. This was seen on one day only.

**Gas liquids: blocked.** These prices are in monthly files on open.alberta.ca, which answered with a bot check (403).

**Weights.** Oil was C$135.8m of C$153.4m in July to September 2026 (89%), by the idea's entry. Gas and liquids together are 11%, so losing their last month matters less than getting oil right.

## To settle before any figure is read

These are proposals, not a frozen design. No `frozen_choices.json` or scorer was written.

- **Main form:** last quarter's oil royalties x change in Canadian oil price, plus last quarter's gas and liquids royalties x change in the gas reference price for the months in print.
- **Canadian oil price:** the US oil price in Canadian dollars for the month itself, less a local discount taken from the par price labelled one month later. The mix of light and heavy must come from something the company prints.
- **Volumes:** last quarter's.
- **Purchases of land:** add the company's own printed estimate, only if printed before the forecast date. Give the same help to the rivals.
- **Rivals:** last quarter x change in US oil in Canadian dollars (the one to beat); the same with a gas part; last quarter; year ago; year ago x change in that oil price; year ago x latest growth.
- **Main doubt:** the one to beat already holds most of the signal. The free data adds only the local discount and a late gas price.

## Seen beforehand

From the idea's entry and the task: royalty production revenue of C$153.4m, total revenue of C$165.0m and oil royalties of C$135.8m for July to September 2026. Any later score should also be shown without that quarter.

## Sources and requests

- **PrairieSky's site:** two requests, 60 seconds apart: robots file and legal notice.
- **alberta.ca:** six requests. Its [terms](https://www.alberta.ca/disclaimer) allow copying "for non-commercial use without charge or further permission", unmodified. The owner ruled this is private use. Its files are kept local.
- **open.alberta.ca:** two requests, both refused (403).
- **inform.energy.gov.ab.ca:** one request, timed out.
- **Quartr** (owner's standing permission): two calls, one at a time, none refused.
- **World Bank prices and European Central Bank rates:** cleared and already on disk. Only the World Bank's column names were checked: it has US oil and US gas, but no Canadian gas.

**Rules broken:**

- The alberta.ca robots file, terms and two price pages were fetched in one run, without stopping to read the first two. Both turned out to allow it.
- The second request to open.alberta.ca was already queued when the first was refused. It should not have gone out.

Forecasts of a reported figure, not investment advice.
