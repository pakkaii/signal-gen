# Review: Genesis Energy, thermal output by quarter (28 December 2026)

**Agreed: build with caution.** Own script (`review.py`), own count from the 161 raw files, 8 requests, all to Quartr.

## 1. Score: rebuilt exactly

| Share of | Won | Last 8 | Our miss | Hardest rival |
|---|---|---|---|---|
| average quarter | 12 of 13 | 7 | 0.87% | 10.28% |
| own quarter | 10 of 13 | 5 | 2.07% | 10.75% |

The first alone says "worth building". On the second, one flipped win leaves 9 of 13 (69%), so the frozen rule holds it at caution. The lower word counts; the rule was applied to the right measure.

## 2. September 2020

Huntly's rows are missing. The frozen score stands. The gap touches two uncounted forecasts and the rivals' fitted lines from 2024 on, not the rival that decides. Repaired, the first measure falls to 10 wins (caution); with that quarter dropped, 11. The overall word is caution each time.

## 3. Order

The amendment changed no formula. It dropped lake-storage rivals (data not open) and noted three uncounted year-ago figures. By then (11:14 UTC) all reported figures and 93 monthly files were on disk; the count was saved at 11:28. We saw no sign of an early look but cannot exclude one. The log puts 24 Quartr calls in the two minutes after the rules, so some reports may have been opened earlier. Gaps of 27 and 10 minutes meet the brief.

## 4. Periods and leads

Twelve figures read again, ten of them counted: all agree. October to December 2019 is the same row. Not read again: July to September 2019, January to June 2024. Year-ago columns cannot prove the first print; where both were read, they agree.

- **Proven leads:** five quarters, 9 to 13 days. Alone: 3 of 5 won; 1.2% against 6.6%, 3.2% against 4.9%.
- **File early enough, results date unknown:** three more. All eight: 6 won.
- **File replaced later:** five.

Five or eight are too few for a word. We keep all 13 and call eight leads assumed: without the last 1, 3, 5 or 10 days we still win at least 10. One warning: the report for July to September 2022 is dated 13 October, so an October lead can vanish.

## 5. Rivals

518 more, listed and committed before scoring. Hardest: a line on national coal and gas over 20 quarters (5.9%, we won 10) and a mix (8.8%, we won 11). With replaced files also moved 5% against us, we win 8 of 13. Still caution.

National output by fuel comes from the same file, the same day. Whether the grid operator or ministry is earlier was not checked. Only three other thermal stations matter: subtracting all three *is* the Huntly count. Subtracting only Contact's leaves 8.2%. Naming the units cuts the miss from 6–10% to about 1%.

## 6. Before publishing

No personal details, headlines or closed data in any commit; nothing must go. If the 27 December rule on company figures by period applies, Genesis's can be worked back from `out_first.txt` (6e72022), `checks2.txt` and the quarter table in `results.md` (1242ca9), and `out_review.txt`.

## 7. Live forecast

- **Main:** October to December count × (reported ÷ counted, July to September 2026). **Beside it:** count plus last quarter's difference, never below zero.
- **Rivals:** national thermal without factories × Genesis's four-quarter share; the 20-quarter line.
- **Save:** once the December file appears (10 to 14 January), by 18 January; nothing after 20 January.
- **Files:** keep stamp and fingerprint of July to December; look again on 18 January. Every month needs all days, coal above zero, and a reason for each missing unit.
- **Battery:** count only gas, coal and oil rows. Huntly's present battery row has another network code. Stop if a new fuel row appears.
- **Small quarter:** a few GWh can be a large percentage.
