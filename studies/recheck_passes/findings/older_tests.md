# Older tests under the owner's rule (26 December 2026)

**Settled by the main session: three skips rise to caution (Porsche SE, Legend Holdings, Evergreen Marine) and one caution falls to skip (the six European groups). Osaka Gas stays skip; Getlink and Luk Fook stay caution.** A published price is always a free step, as it was for SK hynix (see `RULES.md`). The table and text below are the auditor's, written before that was settled: they list Osaka Gas as a fourth rise.

All 131 company folders were looked at. In 16 tests the deciding rival used the signal, in whole or in part; four more were borderline. The list was committed before scoring: `lists/older_tests.md`. Every recorded score was reproduced first. Code: `older_tests.py`; output: `out_older_tests.txt`.

**Win** = our fixed formula was closer than the hardest forecast without the signal. Periods in 2020 to 2023 are not counted. Misses are in percent unless stated.

| Company | Recorded | Rival that decided it | Won | Miss, ours / rival | Last 8 | New verdict | How sure |
|---|---|---|---|---|---|---|---|
| **Porsche SE** | skip | share owned x Volkswagen's profit | 11 of 15 | 10.5 / 31.5 | 5 | **caution** | fairly; it meets the bar for worth building, but one lost win fails it |
| **Legend Holdings** | skip | Lenovo x last ratio | 9 of 13 | 1.57 / 3.97 | 6 | **caution** | fairly; one win short of worth building |
| **Evergreen Marine** | skip | costs moving with known revenue | 20 of 33 | 3.86 / 4.93 points | 6 | **caution** | less; a freight price index was never saved as a rival |
| **Osaka Gas** | skip | learned rule on the gas import price | 25 of 46 | 3.3 / 4.4 (JPY bn) | 7 | **caution** | fairly; rests on reading the import price as the signal |
| **Six European groups** | caution | last growth, purchases, currency | 83 of 161 | 2.63 / 2.70 | no edge | **skip** | fairly; the rival now has the same working days |
| Getlink | caution | all vehicles | 18 of 23 | 1.61 / 3.09 | 7 | caution (worth building by the list) | **unclear**, see below |
| Luk Fook | caution | gold rule that learns its delay | 18 of 24 | 1.21 / 2.42 points | 8 | caution (worth building if gold is the signal) | **unclear**, see below |
| MTR | caution | total passengers | 12 of 20 | 1.50 / 3.64 | 6 | caution | sure |
| China Merchants Port | caution | headline containers | 10 of 13 | 3.1 / 5.9 | 6 | caution | sure; no win to spare |
| Constellium | caution | aluminium price rule | 17 of 24 | EUR 8.4m / 24.6m | 8 | caution | fairly; no win to spare, and it rests on 2025 and 2026 |
| Expeditors | skip | OOCL's price and boxes | 13 of 31 | 7.1 / 5.2 | 2 | skip | sure |
| Quinenco (Enex) | skip | last quarter x fuel price | 13 of 32 | 5.0 / 5.1 | 6 | skip | sure |
| Chow Sang Sang | skip | gold rule | 7 of 24 | 3.47 / 1.81 points | 1 | skip | sure |
| Importers (three) | skip | plain dollar rule | 36 of 74 | 1.07 / 0.96 points | not worked out | skip | sure |
| Stock clock (ten) | skip | price rule | 91 of 228 | 2.41 / 1.85 points | not worked out | skip | sure |
| Xiaomi | skip | plain memory price rule | 6 of 14 | 1.48 / 1.46 points | not worked out | skip | sure |

## The unclear ones

- **Getlink.** Against every forecast on the list it is worth building, and one lost win would still pass. After the score I tried four more simple forecasts. "Year ago x half of the latest growth" was harder: 16 of 23 (69.6%), miss 1.6 against 2.7. That is one win short. A rival found late that changes the grade counts under the protocol, so I advise caution.
- **Luk Fook.** The formula has one early input, the gold price. If the price is the signal, it is worth building. If the price is a free step, a gold rule that learns its own delay leaves 13 of 24 and caution. The same formula fails at Chow Sang Sang, which is a separate reason for care. **The owner should choose the reading.**

## Where a rival's use of the signal needed thought

- **Osaka Gas.** Without the import price of gas nothing early is left, so that price is the signal. The oil price is a free step. A rule that learns from oil missed by 5.8; the company's own forecast, updated for oil and yen, was harder (4.4). If gas were a free step too, it would stay a skip. Tokyo Gas was never scored.
- **Legend.** The hardest rival uses Lenovo's report on the quarter before. That is old news, so it is allowed. Without it: 13 of 13, and worth building.
- **Porsche SE.** The signal is Volkswagen's report on the same quarter. The hardest rival, halfway between last quarter and a year ago, was added in this recheck. Against the study's own list it won 13 of 15. Volkswagen's guidance and profit warnings were not saved, so they are not scored.
- **Six European groups.** Past growth, currency and working days are free steps. Only the list of purchases is new. The earlier review won 82, not 83, with a corrected holiday calendar; the miss is the same.

**Borderline tests: no change.**

- **Weichai:** caution with or without KION's earlier quarter (11 of 15, no win to spare).
- **ENAV:** caution, because its own early traffic remarks take the last 8 to 4 wins. Against its yearly guidance alone: 22 of 23.
- **Cameco:** too few quarters to settle. **Ipiranga:** still too few.

## Limits

- **Our extra steps do not earn their place** at Porsche SE, Legend and Evergreen: the simpler rule with the same early report was closer. A live forecast should use that rule.
- **Not saved, so not scored:** a freight price index (Evergreen), Volkswagen's guidance (Porsche SE), known purchases (China Merchants Port).
- **Tests whose rival did not use the signal were not rescored.** Some may lack a free step such as working days, which lowered Geely. Great Wall, BYD and GAC are the likeliest.
