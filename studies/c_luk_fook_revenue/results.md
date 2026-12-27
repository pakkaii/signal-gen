# Luk Fook (0590 Hong Kong): half-year revenue from its own shop-sales updates

*27 December 2026. Independently reviewed: the verdict stands. See [review.md](review.md). The first score (`out_first.txt`) is unchanged.*

## Verdict

**Skip.** You can forecast Luk Fook's revenue about as well without reading Luk Fook's own updates: take last year's revenue and apply the growth that Chow Tai Fook, a larger jeweller, prints in the same weeks. Our forecast was closer in only 9 of 19 half-years (47%), and the lowest passing grade, "build with caution", needs at least half.

- **The updates are good, but not needed.** Our average miss is 5.5% of revenue. The best simple forecast that ignores Chow Tai Fook misses by 15.2%.
- **The rival is good too.** Chow Tai Fook's growth alone misses by 6.8%. In two half-years Luk Fook had also printed its own number for revenue, and then that number is the one to beat.
- **Second grade, our extra steps: skip.** A simpler version of our own formula misses by 5.4%, a shade less.
- **Found in review:** Chow Tai Fook's mainland growth is in yuan. Turning it into Hong Kong dollars is a free step that the first rules left out. With it, we win only 8 of 19.

## What was tested

Luk Fook sells gold and jewellery in Hong Kong, Macau and mainland China. It runs some shops itself. Many more in the mainland are **licensed**: another owner runs the shop, buys goods from Luk Fook (wholesale) and pays it fees.

- **Figure:** group revenue for April to September, and for October to March (full year less first half), as first printed.
- **Early data:** the company's update, one to three weeks after each quarter. To 2022 it gave mainly growth at shops open in both years ("same-shop growth") and the number of shops. Since then it gives growth of all its shop and online sales.
- **Formula, fixed first:** last year's revenue in three parts, each times the average growth of the two quarters: Hong Kong and Macau; its own mainland shops; licensed mainland shops. It is Chow Tai Fook's rule (`../c_chow_tai_fook/`) with the mainland cut in two.
- **Counted:** 19 different half-years ending outside 2020 to 2023: September 2013 to September 2019, and March 2024 to September 2026.

## Scores

| Main formula against | Won | Our miss | Rival's miss | Last 8 won |
|---|---|---|---|---|
| **Chow Tai Fook's growth, or Luk Fook's own number where printed (decides)** | **9 of 19** | **5.5%** | **6.5%** | **3** |
| Chow Tai Fook's growth alone | 10 of 19 | 5.5% | 6.8% | 4 |
| Half last half, half a year ago | 15 of 19 | 5.5% | 15.2% | 5 |
| *Added in review:* Chow Tai Fook's growth with the yuan step, or Luk Fook's own number | 8 of 19 | 5.5% | 6.4% | 3 |
| Same half a year ago | 18 of 19 | 5.5% | 18.4% | 7 |
| The deciding rival, all 27 half-years | 13 of 27 | 6.3% | 7.2% | 1 of the last 8 by calendar |

| Part of the record (deciding rival) | Won | Our miss | Rival's miss |
|---|---|---|---|
| September 2013 to September 2019 (old wording) | 8 of 13 | 4.5% | 6.6% |
| March 2024 to September 2026 (fuller wording) | 1 of 6 | 7.6% | 6.4% |
| Without March and September 2024 (year-ago half inside the pandemic years) | 9 of 17 | 4.9% | 6.5% |
| Without September 2025 (company range) | 9 of 18 | 5.3% | 6.9% |
| Without September 2019 | 8 of 18 | 5.5% | 5.5% |
| March and September 2026 (after what we knew from memory) | 0 of 2 | 5.4% | 3.7% |

The gold price did not help the simple forecasts. The best with it was "half and half" with half the price change, at 16.2%.

**Second grade, do our extra steps pay?** No. The best shorter form lets licensed shops grow like the company's own mainland shops. It misses by 5.4%, a shade less than ours. Counting changes in shop numbers does help: without them the miss is 7.2%.

**One odd half-year.** Without September 2019, where the rival was 24.6% too high, the two average misses are equal. That 24.6% comes from a company sentence about the whole year, which the rules, fixed first, apply to the half. On the first score one more win would have made it "build with caution". The review shows that this is less close than it looks: with the yuan step two more wins are needed, and if the whole-year sentence is not used, our miss is only 9% smaller, where the bar asks for 10%.

## Why it fails

- **The licensed shops.** Since 2024 the updates give the group's own mainland shops almost exactly: the forecast was off by 1.6% of group revenue or less. Goods sold to licensed shops are booked on delivery, not when the shopper pays. That part alone put us wrong by 4% to 9% of group revenue each time, too high in three halves and too low in three. It was 14% to 23% of the year-ago revenue.
- **Uneven quarters.** In the half to March 2024, Hong Kong grew very fast in the first quarter and slowly in the second. A plain average of the two came out too high.
- **Everybody hears the same news.** Gold rushes and gold strikes hit all jewellers at once, so a bigger rival's update says nearly as much.

From 2023 on, much of a good forecast is arithmetic: the company prints the growth of most of its own revenue. What stays unknown is the wholesale part, and the updates do not show it.

## Company numbers before results

| Half | Printed | What it said | Off by |
|---|---|---|---|
| September 2019 | 27 June 2019 | revenue about flat for the year (used for the half) | 24.6% |
| September 2025 | 20 November 2025, 7 days before results | revenue up 20% to 30% | 0.5% |

Outside the count there were also numbers for September 2020 and September 2023. The one of 24 June 2022 came 4 days before results, after our cut-off of 5 days. "Double-digit" growth or decline without a figure was not turned into a number.

## Lead and timing

The update for the second quarter came 35 to 43 days before the September results and 65 to 71 days before the March results. Every date is the filing date on the exchange's news site (`updates_used.csv`, `revenue.csv`).

Chow Tai Fook's update was out on the same day or earlier in 15 of 19 half-years, and 1 to 7 days later in the other 4. That is allowed: the rules, written first, let rivals use anything printed up to 5 days before results, and say that rivals may therefore know more than we do. The latest one still came 30 days before that limit.

What if a rival could use only what was out on our own forecast day? This was worked out after the score and does not count:

| Chow Tai Fook's second update not out yet, so use | Won | Our miss | Rival's miss | Word |
|---|---|---|---|---|
| a simple forecast without Chow Tai Fook (tester's check) | 12 of 19 | 5.5% | 11.1% | caution |
| its first quarter alone (review) | 10 of 19 | 5.5% | 6.6% | caution |
| its first quarter alone, with the yuan step (review) | 9 of 19 | 5.5% | 6.5% | skip |

## How it was done

- **Order, UTC times of the commits on 27 December:** rules and scorer 15:46 (`99ee714`), inputs 15:52 (`1b9d6a7`), first score 15:56 (`646c84a`). No amendment. `checks.py` was written after the score.
- **Growth table:** typed from the updates, then read a second time by a program (`check_growth.py`). The 11 differences were traced to the program: for example, it took a net change in shops for a count. The first pages of 16 updates were checked by eye, as were the scanned ones for April, July and October 2013 and January 2014. No error was found in the table. The reviewer read 263 entries again with a separate program and about 25 updates by eye, and found none either.
- **Revenue:** the parts add up to the total in every paper, and all 34 totals match the older study. The upside-down page of November 2013 was read by eye.
- **Not printed, so filled by rule:** shop counts for June and December 2012 are the middle of their neighbours. "Low double-digit" was read as 12%. The group's same-shop growth for April to September 2013 was not printed, so the side form that needs it has 18 half-years.
- **Shop counts of September 2019** cover all the group's brands, those of a year before only the Luk Fook brand. Counting alike moves our miss there from 5.0% to 4.6% and changes no win.
- **Versions:** one main form, three side forms, five other shorter forms, one other reading of currency. The currency reading changes nothing (5.5%).

## Limits

- Hong Kong's monthly jewellery sales statistics were a planned rival. They are not on disk and were not fetched.
- **Seen before the rules:** Chow Tai Fook's growth table, which was already on disk; the average misses of some simple forecasts, from the idea note, and a general memory of yearly revenue up to about March 2025. No number in the formula is fitted. The two half-years after that memory were both lost. The idea's author had also read in words which way sales went in the halves to September 2018 and September 2026. Without those two: 8 of 17, still skip.
- **Sources:** no web request was made. All papers came from hkexnews.hk for earlier studies, under a permission from the exchange that the owner reported on 21 December 2026; we have not seen it. The growth table stays on this computer. It is not a secret, though: from the misses and revenues printed in this folder a reader can work back to a rough average growth for each half-year, and since 2024 for each market.

## What comes next

The next update, for October to December 2026, should come in mid-January 2027 and the one after in mid to late April. Results should follow in late June 2027. These dates follow past years; none has been announced to our knowledge. With a "skip", no live forecast is made. A way to see wholesale deliveries to licensed shops would be the reason to look again.

Forecasts of a reported figure, not investment advice.
