# Osaka Gas's "time lag" profit from Japan's customs price of gas

**Verdict: skip, by a narrow margin.** The signal itself works well, but the published billing rule adds little to a quick version of the same idea: average miss 3.3 against 3.5 billion yen (7 percent smaller, 10 needed), 26 of 46 quarters won.

## The question

Japan imports its gas as liquefied natural gas (LNG). City gas companies pay today's import price, but customers' bills follow that price three to five months late, by a published rule. When the price rises, the company loses for a while; when it falls, it gains. Osaka Gas prints this gain or loss each quarter as "time lag" profit. Can we work it out about a week early from Japan Customs' monthly import prices?

**What the figure means:** it is the part of Osaka Gas's profit that comes only from bills running behind gas prices. In July to September 2026 it was a loss of 13.8 billion yen.

## The short answer

Yes, the lag can be forecast early. Our formula got the direction against the quarter before right 44 times out of 46. But the test compares it with the hardest simple forecast, fixed beforehand. That turned out to be a rough version of the same idea: "price four months ago less price now, times a number learned from the past".

Outside 2020 to 2023 (this decides), misses in billion yen:

| Simple forecast | Its miss | Our miss | We won |
|---|---|---|---|
| **Price change, delay and size learned (hardest)** | **3.5** | **3.3** | **26 of 46** |
| Company's yearly lag forecast, updated for oil and yen | 4.4 | 3.3 | 25 of 46 |
| Company's yearly lag forecast as printed | 5.4 | 3.3 | 29 of 46 |
| Company's April-September forecast (2011 to 2016) | 5.8 | 2.6 | 10 of 12 |
| Zero | 7.3 | 3.3 | 33 of 46 |
| Same as last quarter | 8.5 | 3.3 | 37 of 46 |
| Same as a year ago | 11.1 | 3.3 | 42 of 46 |

If only forecasts that ignore customs gas prices counted, the hardest would be the company's own, updated: our miss is 25 percent smaller with 25 of 46 won. That would be "build with caution". The rule written beforehand says otherwise, so the verdict stays "skip".

| Period | Quarters | Our miss | Price change | Company, updated |
|---|---|---|---|---|
| April 2011 to 2019 | 35 | 3.6 | 3.9 | 4.4 |
| 2020 to 2023 (not counted) | 16 | 4.4 | 6.4 | 8.6 |
| 2024 on | 11 | 2.2 | 2.4 | 4.2 |
| Last 8 | 8 | 2.2 | 2.2 (we won 4) | 4.8 (we won 7) |

## How it works

Price inside the bills (average of three, four and five months back) less today's price, times last year's gas volume, times one learned number. That number is the middle of all earlier ratios of reported to calculated lag. It fell from 0.87 in 2011 to 0.57 now: only part of the gas follows the national rule and price.

Four versions of our formula were run. With nothing learned the miss is 4.3; made 40 days early, 3.5; with half the gas taken from the tank, 3.5. The main one was fixed beforehand.

## Timing

| | |
|---|---|
| Customs notice for the quarter's last month | 17 to 27 days after quarter end |
| Results | 1 to 21 days later, usually 7 |
| Version one month earlier | miss 3.5, about 40 days of lead |

**Corrected in review:** the forecast date is the day after the notice, so the usable lead is 0 to 20 days, usually 6. October to December 2013 has no lead (notice 27 January 2014, results the 28th) and by the frozen rule should not have been counted. Without it: 45 quarters, 3.2 against 3.5, 25 won, still 7 percent, still skip.

All 46 notice dates were read from the dated notices, and all result dates from the company's own list. None was inferred.

## Main doubts

- **It is one part of profit.** After the score we looked at whole ordinary profit. Last year's quarter plus our change in the lag missed by 8.0 billion yen against 12.2 for last year alone, 26 of 33 won (corrected in review: 7.8, 12.4 and 27 used an operating profit typed as ordinary profit for the year to March 2014). The company's own profit forecast, less what is already booked, missed by 9.8 to 11.5; ours was closer in 18 to 21 of 33.
- **January to March is weak.** The company's own forecast then covers a single quarter and wins (2.9 against 4.8). We forecast too low by 3.7 on average.
- **Prices are today's.** Corrected in review: first-printed files are still on the Customs site for some recent months, and 43 of the 62 dated notices give the first-printed growth in LNG import value. Usual later change 0.1 percent, largest 1.1; too small to move the verdict. With much larger random 1 percent price errors our miss stays between 3.0 and 3.5; we stayed ahead of the price-change version in 180 of 200 tries and reached the 10 percent mark in 44.
- **From April 2021** the gas part is read out of a total that includes power.
- **One company.** Tokyo Gas, Toho Gas and Shizuoka Gas would repeat the same evidence.

**One unusual quarter:** leaving out any one quarter moves our lead over the price-change version between 4 and 9 percent, never to 10. Without the oil collapse year (April 2015 to March 2016) it is 6 percent.

## Next forecast

October to December 2026. **Early version: a loss of 17.8 billion yen**, assuming December's price equals November's; 16.2 to 19.5 if December is 5 percent cheaper or dearer. The company's October outlook leaves a loss of 4.1 for the whole half-year; updated for oil and yen it gives 15.6 for the quarter. The price-change version says 22.1. Final version: after the December customs notice, about 20 January 2027. Results: 1 February 2027 according to [Quartr](https://web.quartr.com/m/events/785107), not checked with the company.

## How the company was chosen

By a rule fixed before any figure was seen: the most quarters with the lag printed in yen outside 2020 to 2023. Osaka Gas has 46 counted, Shizuoka Gas up to 27 (corrected in review from about 15: its site lists quarterly sheets from January 2016; the 2016 to 2018 ones were not opened), Tokyo Gas 14, Toho Gas 11 (its site was down).

## Sources and terms

- Osaka Gas (Daigas group) results slides and figure tables, 66 releases; link and page for each figure in `lag.csv`. [Its terms](https://www.daigasgroup.com/policy/) allow personal use and otherwise ask for prior permission to copy or distribute; the owner ruled on 25 December 2026 that this project is private use. Documents stay local.
- [Japan Customs](https://www.customs.go.jp/toukei/suii/html/time.htm) trade statistics, monthly LNG file, Public Data License 1.0 ([terms](https://www.customs.go.jp/kyotsu/rules.htm)). Source: Trade Statistics of Japan (Ministry of Finance), processed by us.
- European Central Bank yen and dollar rates.

62 of the 66 lag figures were compared with the year-ago figure printed a year later; all agree within 0.1 billion yen. Some slide files were later replaced. The October 2026 correction concerns another line, not the lag.

## Seen first, changes and slips

- Before the rules were fixed we knew in words that the lag was a loss in 2013 and in April to September 2026, and a gain in 2014 to 2015. No amounts.
- Changes made before the score are in `frozen_amendment.json`: two harder rivals added and one company forecast of March 2015 used. The first run stopped with an error before printing any figure. The first score is `out_first.txt`, unchanged; its heading "2014 to 2019" should read "April 2011 to 2019". Later looks are in `checks_out.txt`.
- Slips: at two sites (the energy ministry's www.enecho.meti.go.jp and www.osakagas.co.jp) one page was requested in the same command as the robots file, which refused. Both refused; neither was asked again. Two pages of home.osakagas.co.jp were read before we saw that its terms sit on the refusing site; nothing from them is used.
- No permission is needed for this result.

Forecasts of a reported figure, not investment advice.

## Corrections, 26 December 2026

Independent review (`review.md`, `review.py`): verdict unchanged, skip. Five statements above were corrected: whole-profit misses, first-printed customs prices, the quarter without a lead, the terms, and Shizuoka Gas's count.

**Files kept locally (26 December 2026).** Some files named here hold publishers' figures under private-use terms and are not on GitHub; `.sha256` files give their fingerprints. Commit names quoted here may have changed: see [the list](../COMMIT_NAMES_2026-12-26.md).
