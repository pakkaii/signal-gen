# Warsaw Stock Exchange (GPW): two revenue lines from its own monthly trading files

*Independently reviewed on 28 December 2026 (`review.md`). First written 27 December 2026 (UTC). The review lowered the share verdict from "worth building" to "build with caution".*

## Verdicts

- **Share trading revenue: build with caution.** The value traded, printed in the first days of the next month, puts this revenue within about 3%, while the best simple forecast without it misses by 8%. But that forecast was still closer in 7 of 23 quarters, so the rule won 16 of 23 (69.6%), just under the 70% a pass needs.
- **Commodity trading and settlement revenue: skip.** The rule missed by 10.6%, more than a plain average of the last four quarters (7.9%), and won 11 of 23. Most of the early error comes from one line, green certificates.

**Why the share verdict changed.** The first score, kept below, was 19 of 23 against the hardest forecast on our list. The reviewer added simple forecasts that were missing and wrote the list down before scoring it. One of them does better than ours did: it also looks at how busy the last month *before* the quarter was. A second, the average of the last two quarters moved by trading days and the share index, gives the same word (15 of 23). It was a narrow miss: 34 of the 39 simple forecasts would still give a pass.

How much of this is plain arithmetic: the exchange charges a fee on each zloty traded and prints the zlotys traded every month. So the share result is almost all "volume x last quarter's fee": trading moved by 11.5% a quarter on average, the revenue per zloty by only 2.3%. Anyone can do that sum. What it tells you early is the size of the line, about 41% of group revenue in Q3 2026. It says nothing about costs, profit or the other lines.

## What was tested

The exchange earns a small fee when shares change hands. It also owns Poland's power and gas exchange and its clearing house, which charge per megawatt-hour (MWh). Volumes for both come out in a monthly file in the first days of the next month. Revenue comes out weeks later.

- **Shares:** last quarter's revenue x (1 + 0.75 x growth in the value traded in the order book). Block trades (large trades agreed privately) are left out, because their fee is capped at 880 zlotys an order. The 0.75 was fixed on logic: the fee table charges less on large orders, and heavy users get a discount.
- **Commodities:** each product's last revenue line x growth in its own volume. Other fees are held. Settlement grows with the total of the product lines. No report says whether settlement is booked at trade or at delivery; trade was assumed. The fee table before 2024 was not found, and this form does not need it.
- **Counted:** 2017 Q1 to 2019 Q4 and 2024 Q1 to 2026 Q3, 23 quarters. Nothing left out. Cut-off: the 15th of the month after the quarter.

## Final score, shares

| Shares against the hardest forecast after review | Won | Our miss | Its miss |
|---|---|---|---|
| **Counted** | **16 of 23** | **2.8%** | **7.9%** |
| Last 8 | 7 of 8 | 2.8% | 10.6% |
| 2017 to 2019 | 7 of 12 | 3.0% | 6.8% |
| 2024 on | 9 of 11 | 2.5% | 9.2% |
| Without 2017 Q1 to Q3 (file dates not proven) | 14 of 20 | 2.6% | 8.1% |

That forecast is last quarter's revenue, moved by three quarters of the change in three things: trading per day in the month before the quarter, the number of trading days, and the share index. Leaving out any one quarter keeps the word at caution. So does one win more or one win fewer.

**If daily turnover counted as common knowledge,** the plain sum below would be the rival and the verdict would be skip. The project's rule, written before the test, says that money traded on an exchange is a signal, as in the Hong Kong exchange test.

## First score (unchanged)

"Hardest" is the simple forecast with the smallest average miss among those that do not use the volumes.

| Shares (hardest: last quarter x trading days x WIG share index, 0.75) | Won | Our miss | Hardest |
|---|---|---|---|
| **Counted** | **19 of 23** | **2.8%** | **8.9%** |
| Last 8 | 8 of 8 | 2.8% | 13.0% |
| 2017 to 2019 | 8 of 12 | 3.0% | 6.5% |
| 2024 on | 11 of 11 | 2.5% | 11.5% |
| 2020 to 2023, not counted | 14 of 16 | 5.1% | 19.3% |
| All | 33 of 39 | 3.7% | 13.2% |
| Without 2018 Q1 to Q3 (direction partly seen before the freeze) | 17 of 20 | 2.8% | 9.8% |
| Without quarters of known fee changes | 16 of 20 | 2.6% | 8.3% |

| Commodities (hardest: average of the last 4 quarters) | Won | Our miss | Hardest |
|---|---|---|---|
| **Counted** | **11 of 23** | **10.6%** | **7.9%** |
| Last 8 | 7 of 8 | 4.3% | 9.8% |
| 2017 to 2019 | 3 of 12 | 16.3% | 7.8% |
| 2024 on | 8 of 11 | 4.3% | 8.0% |
| All | 21 of 39 | 8.5% | 8.3% |
| Without 2018 Q1 to Q3 | 11 of 20 | 9.0% | 8.2% |

**One odd quarter, on this first list.** Removing any single quarter changes neither word. With one win turned into a loss, shares would still pass on it (18 of 23, 7 of the last 8).

**Our extra steps (grade B).** For shares they do not earn their place. Growing revenue one for one with trading missed by 2.3%, less than our 2.8%; our rule beat it in only 8 of 23. A fraction fitted on earlier quarters missed by 2.1%. Grade B is therefore skip. The verdict stays with the fixed rule, but a live forecast should use the plain one-for-one form. **That form was picked after the score.** For commodities, holding certificates flat missed by 7.2%, and the year-ago form by 7.0% (14 of 23). Both were named beforehand, neither can rescue the verdict.

Versions: one main rule and three side versions per line, plus three shorter forms for shares and five for commodities.

## Why it works, and why not

- Share trading value moves a lot from quarter to quarter and the average fee moves slowly. In the 8 quarters that moved most, our miss was 4.3% and the hardest rival's 15.8%.
- For commodities, nearly all the early error comes from one line, green and other certificates (8.5% of the total in 2017 to 2019, 0.5% since 2024). The likely reason, not checked, is that the file adds up certificate types that pay different fees. The good record since 2024 is only 11 quarters, too few for a verdict of its own.

## Timing

Server dates show the file was out by the cut-off in 19 of the 23 quarters. The gap from file to results was 18 to 95 days, usually about 47. For the other four:

- 2017 Q1 to Q3: these files were uploaded again on 13 December 2017, so their timing is **assumed**.
- 2024 Q1: the link is dead, so that quarter was taken from the April 2024 file. That file was out on 2 May 2024, 14 days before the results but after our cut-off.

Without those four, shares won 16 of 19 on the first list (2.7% against 8.0%). Dates by quarter are in `checks_output.txt`.

The exchange published a notice on 20 October 2017 about Q3 2017 results. It came after our cut-off. It was not opened, so whether it printed revenue is unknown.

## Data and access

- **Volumes:** quarter-end files of www.gpw.pl, year-to-date figures as first printed. 2016 comes from the comparison columns of the 2017 files.
- **Revenue:** the exchange's own workbook, a living file last changed in November 2026, so not a first print in itself. The reviewer re-read both lines from the periodic reports on disk for 22 of the 23 quarters, and all were equal.
  - Only the fourth quarter of 2025 rests on the workbook alone. *(Corrected 28 December 2026: the draft said this of four fourth quarters.)* Without it and the next quarter, shares won 14 of 21, still caution.
  - The first and third quarters of 2024 come from the comparison columns of the 2025 reports, headed "restated".
  - The half-years of 2024, 2025 and 2026 were also read on Quartr: documents [422589](https://web.quartr.com/m/documents/422589), [2086644](https://web.quartr.com/m/documents/2086644), [3690681](https://web.quartr.com/m/documents/3690681).
- **Terms.** Robots file of www.gpw.pl: "User-agent: *, Disallow: /pub/NEWCONNECT/DI/EUROSNACK". Its legal notice only disclaims liability: the exchange "nie ponosi żadnej odpowiedzialności" ("accepts no liability"). It has no words on copying or scripts. The owner ruled this is private use. Tables stay local; only scores and file fingerprints (`input_hashes.txt`) are published. tge.pl was not asked for anything.

**What went wrong with the downloads:**

- **A refusal.** At 16:10 UTC on 27 December 2026 www.gpw.pl answered another study's request with a firewall refusal page. This study was told a few minutes later and stopped. Its last request was at 16:15:35; 8 of its requests are logged after 16:10. The site is now closed to this study, and the fetcher blocks it.
- **Broken-off downloads.** Of 119 requests, 30 broke off part-way, touching 18 files. The script asked again for those files 23 times in all, up to three requests per file. That was against the rules: a broken-off answer is an answer. Eleven files then arrived whole and were used for checking. Seven never did: two fee decisions and five reports. No broken-off file was saved or used; the reviewer checked sizes and fingerprints.
- **A dead link asked for twice** (the March 2024 file).

## Order of work

| Step | Commit | UTC |
|---|---|---|
| Rules and scorer | 9bb3414 | 15:20 |
| Inputs, amendment | 4778a22 | 16:17 |
| First score | ae07696 | 16:18 |

The scorer was not changed. The input and score commits are only about a minute and a half apart, closer than the rules like. The Quartr reports, read after the freeze and before the score, print revenue growth beside volume growth for three half-years. Without those six quarters shares won 16 of 17 on the first list, and 11 of 17 against the hardest forecast after review. Earlier checkers' simple-forecast misses were also known before the freeze (`frozen_choices.json`).

## Main doubts

- **Fees.** Search summaries speak of lower share fees for 2026 and 2027. The two fee decisions we do have only drop *listing* fees for exchange-traded funds. The two that may cover share trading never arrived. Revenue per zloty traded fell by 2.9% over the last four quarters, with no sudden break. A cut from January 2027 would make the forecast for that quarter too high. A new trading system started on 5 October 2026, outside the test.
- **The narrow verdict.** The word turns on a few quarters where two forecasts were both close.
- **Use.** Anyone following the exchange can do the same sum, so an early number may surprise nobody.

## Next live forecast (shares)

**Form to use:** last quarter's share revenue x growth in order-book trading, one for one. It missed by 2.3% over the counted quarters and 1.6% since 2024. It was found after the score, so its record is not a test.

Q4 2026. The December file should appear around 2 to 5 January 2027. Results: a call is listed for 24 March 2027 on Quartr's calendar, not confirmed with the company. Needed: the December file's order-book values for the Main Market and NewConnect, and Q3 2026 share revenue (already on disk). Because www.gpw.pl is closed to us, the owner would have to download the file by hand or get the exchange's agreement.

Files: `review.md`, `review_candidates.md`, `review.py`, `out_review.txt`, `score.py`, `out_first.txt`, `checks.py`, `checks_output.txt`, `first_print_checks.txt`, `file_dates.csv`, `requests_log.csv`.

*Forecasts of a reported figure, not investment advice.*
