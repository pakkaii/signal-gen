# Review of the Bonava test, 28 December 2026

**I agree: skip under both readings.** One mistake was found in the past figures; the word holds.

## Rebuilt
My own script gives the same forecasts, counts and misses.

| | Our miss | Hardest rival | Won | Last 8 |
|---|---|---|---|---|
| Reading 1, both measures | 15.1% / 18.7% | 14.3% / 19.2% | 9 / 9 of 20 | 2 / 2 |
| Reading 2, both measures | 15.1% / 18.7% | 14.1% / 17.2% | 8 / 8 of 20 | 3 / 3 |
| **Norway taken out,** reading 1 | 15.2% / 18.9% | 14.6% / 19.9% | 9 / 9 of 20 | 2 / 2 |
| **Norway taken out,** reading 2 | 15.2% / 18.9% | 13.9% / 17.2% | 9 / 8 of 20 | 3 / 3 |

## The mistake: Norway
The rules say past revenue from 2022 on is without Norway. For 2022 and January to March 2023 it still held Norway (2,446 instead of 1,929 for the last of these). So did homes booked, sold and started, and the order book. The company printed the right figures from July 2023 on. One of our forecasts moves (January to March 2024: 891 to 858), and several rivals. Order book values before April 2022 still hold Norway; no hardest rival uses them.

## The removed calendar
Taking it out was right. Proof without the score: its totals fit homes in production at the end of September 2026 within 1%, and miss June's by 5% and 29%. But the score made the tester look. With it (21 quarters) or without it: skip.

## Order of work
Rules and formula were last changed at 18:21:42. The first revenue and calendar tables date from 18:25. The inputs rebuilt from the early commit and the confirmed one have the same fingerprint. After the score only the false calendar went out. The correction was saved 35 seconds after the first output, so the score was probably seen earlier. Git cannot show when.

## Read again
- 14 calendars, colour-matched ones first: agree by eye.
- 11 revenues agree with the reports, 23 report dates with Quartr.
- Sales by country in five quarters equal the first print within 1 million. No restatement there.

## Rivals and formula
Some order book rivals used 2018 values not printed until 2019. The hardest rivals did not.

No mistake causes the skip: the sold share and slippage steps made the formula worse. **Idea for future quarters only:** homes due x revenue per home by country. With Norway out it misses 12.2% / 13.7% against 14.6% / 19.9% and wins 10 of 20 (last 8: 5). That would read "caution", but it cannot raise the word.

## Before any push
- **Must go:** `make_inputs.py`, commit 0a0b2ec, line 97 (page positions). Later versions are clean.
- **Your choice:** `out_first.txt`, commit b4b1759 on, row 2026Q3. It used October's calendar, so it is close to an unpublished forecast for October to December 2026.
- Nothing else found in any version of any file.

Requests: 2, both Quartr.
