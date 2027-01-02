# Hoa Phat (Vietnam, steel): quarterly revenue from its own notices of tonnes sold

Tested on 2 January 2027. Independently reviewed the same day (`review.md`): **skip** confirmed. Lines marked "Correction" come from that review.

## Verdict

**Skip.** Hoa Phat tells the public how many tonnes of steel it sold one to four weeks before it gives its revenue. Multiplying last quarter's revenue by the change in tonnes was no better than easy guesses that ignore the tonnes.

| 14 quarters, none from 2020 to 2023 | Share of the average quarter | Share of the quarter itself |
|---|---|---|
| Our average miss | 7.9% | 7.5% |
| Hardest simple forecast | last quarter's revenue, moved by half the change in the steel price | half last quarter, half average of the last two, moved the same way |
| Its average miss | 7.9% | 6.7% |
| Last quarter simply repeated | 8.3% | 6.8% |
| Quarters won against the hardest | 7 of 14 | 8 of 14 |
| Last 8 | 4 | 4 |
| Verdict | skip | **skip** |

"Worth building" needs 70% won, 5 of the last 8 and a smaller miss. "Build with caution" needs a miss at least 10% smaller and half won. Neither measure gets there.

## The words

- **Notice of tonnes:** a news item on the company's own site, usually in the first two weeks after a quarter, saying how much steel it sold.
- **Construction steel:** bars and wire for concrete. Until 2019 this was the only product the notices always covered.
- **Hot-rolled coil:** steel sheet in rolls, made since 2020, now more than half of the tonnes. **Billet:** half-finished steel bars sold to other mills.
- **Free price step:** anyone can look up a steel price, so every simple forecast was also tried with it.
- **Hardest simple forecast:** the best of 191 easy guesses without tonnes, all described before scoring.

## The formula

Last quarter's revenue x (tonnes this quarter / tonnes last quarter). Up to 2019 the tonnes are construction steel. From 2025 they are the headline total of construction steel, high-quality steel, hot-rolled coil and billet. No forecast crosses from one group to the other.

The form by product (tonnes x price of each product) could not be built: the notices print no price per product.

## Which quarters count

A quarter needed a dated notice with its tonnes, the same number for the quarter before, and revenue printed at least 5 days later. **14 quarters pass, so there are enough to judge:** April 2017 to September 2018 (6), April to December 2019 (3), April to December 2025 (3), April to September 2026 (2). The notice came 7 to 27 days before revenue, 20 in the middle.

The rest fell out for these reasons:

- **Before October 2015:** the site was rebuilt, and all older news carries the day it was moved. Nothing can be dated.
- **October 2015 to March 2017:** notices are missing for three quarters. For the other three the quarter before is unknown.
  *Correction, 2 January 2027 (review): the news lists for November and most of December 2016 were not read, so "not found" is right for these quarters, and "never given" in the frozen file says too much. With tonnes worked back from later prints, the two quarters around New Year 2017 would leave the word at skip.*
- **October 2018 to March 2019:** no total for 2018 was found in text before the results.
- **All of 2024:** two quarters had no notice. In one the company printed revenue without tonnes first. The first quarter's revenue came three days after the tonnes, at the shareholders' meeting.
- **First quarters of 2025 and 2026:** left out by a rule fixed beforehand, because the chairman gives the revenue at the April meeting. Adding 2026 changes nothing (still skip).
- **2020 to 2023:** not collected.

## Why it fails

- **Tonnes and revenue do move together, but not one for one.** They went the same way in 8 of 14 quarters (correlation 0.65). Tonnes moved by 10.1% on average, revenue by 7.9%.
- **Prices and other business blur it.** Revenue also holds pipe, coated sheet, farming, property and home appliances. Until 2019 the notices covered construction steel only.
- **Last quarter is already a good guess.** It misses by about 8%, which leaves little to gain.
- **Adding the steel price to our formula made it worse:** a miss of 8.7% with half the price change, 9.9% with all of it.

## How solid the "skip" is

- **Other readings of the inputs:** using the change printed in the notice instead of rounded totals, a second figure for the 2017 total, and less rounded revenue each give skip. So do all three together (7.2% against 7.8%; 6.8% against 6.4%).
- **One quarter left out:** skip in every case on one measure. On the other, leaving out some quarters gives "caution", never more.
- **By time:** 2017 to 2019 (9 quarters): 7.0% against 5.3%, 3 won. 2025 on (5 quarters): 8.3% against 8.6%, 2 won.
- **Quarters not seen on both sides before (8):** 6.4% against 5.1%, 4 won; on the other measure 6.0% against 6.3%, 4 won.
- **Against our own side versions** the main form wins 9, 9 and 10 of 14, on both measures. None of the three passes.
- **A lead for later, not a result:** taking only half the change in tonnes misses by 6.9% and 6.0%, which would be "caution" on both measures. I tried it after seeing the score, so it proves nothing here. Only future quarters could test it.

- *Correction, 2 January 2027 (review):* for April to June 2019 the tonnes were taken as a difference of two rounded totals. All three months were in print by the day of the notice, and the frozen order puts their sum first. Put right, the misses stay at 7.9% and 7.5% and the wins fall by one (6 and 7 of 14; last 8: 3 and 3). Still skip.

## Seen before the test

The scouts had seen revenue and tonnes of six counted quarters (two in 2018, two in 2025, two in 2026), and revenue alone of a few more. I read their notes. Four of the last eight counted quarters were seen on both sides. Until the rules were committed I read the news with the digits hidden.

## Doubts

- Tonnes are often rounded to 0.1 million. For October to December 2017 the quarter is known only to about 50 thousand tonnes.
- The company's news rounds revenue too, in some quarters to 100 or 1,000 billion dong. I did not open the accounts, so none of the revenue was checked against them.
- Revenue for 2016 was worked back from growth rates printed in 2017. It is used only in some simple forecasts.
- The steel price is China's, not Vietnam's. No free Vietnamese price was found. For some quarters before 2019 it rests on two to five ten-day readings.
- Some news lists were read only for the weeks around a quarter's end. A notice outside them may have been missed.

## Slips

1. **Commit 2388575 holds news addresses with tonnes in them** (request log). My change to the log had not taken effect. The next commit removed them. They were taken out of the history too before anything was published.
2. **file.hoaphat.com.vn refused its robots address (403).** One picture was fetched by the next line of the same command before I read the answer. I deleted it unopened and did not ask that host again.
3. The four commits fall within six minutes (06:35 to 06:41 UTC), less time apart than the brief asks for. The order holds, but the time stamps are thin proof of it.

## When things were fixed (2 January 2027, UTC)

| Step | Commit | Time |
|---|---|---|
| Rules, simple forecasts, scorer | 2388575 | 06:35 |
| News titles out of the request log | a69265d | 06:35 |
| Inputs (fingerprints) and amendment | f2ece67 | 06:39 |
| First score, unchanged since (`out_first.txt`) | a7c3dca | 06:40 |
| Later checks (`checks.txt`) and this page | the commit that holds this line | |

## Sources and terms

- **www.hoaphat.com.vn** (84 requests, at least 10 seconds apart). Robots bars only the search page. The terms let users view, extract and download for personal, non-commercial use if the copyright line is quoted: "©2014 Copyright by HÒA PHÁT Corp." The owner ruled this is private use. Pages and tables stay on this computer.
- **Quartr:** list of events only (2 calls).
- **National Bureau of Statistics of China** (rebar and hot-rolled coil prices), **World Bank** (iron ore), **European Central Bank** (exchange rates): files already saved by other studies.

Nothing was worked out for October to December 2026.

Forecasts of a reported figure, not investment advice.
