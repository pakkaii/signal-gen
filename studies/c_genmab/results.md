# Genmab: quarterly Darzalex royalty from Johnson & Johnson's sales (22 December 2026)

**Question.** Genmab, a Danish drug developer, invented the cancer drug Darzalex. Johnson & Johnson (J&J) sells it and pays Genmab a royalty: a share of sales, 12% to 20%, rising in steps through each calendar year. J&J reports about three weeks before Genmab. Does J&J's sales figure, put through the contract's steps, give Genmab's royalty early?

**Short answer: build with caution, close to worth building.**
- The method fixed in advance beat the benchmark in **20 of 23 quarters outside 2020 to 2023 (87%)** and **7 of the last 8**. Its average miss was **1.9% against 10.7%**.
- On the numbers it passes every bar. It is held one step lower, as agreed before the test, because six of the last 8 quarters had been seen beforehand (the method had been tried on four). Among quarters nobody had seen it won 15 of 17.
- **It is arithmetic, not a secret.** Sales and contract steps are public, so analysts can do the same sum on J&J's results day. We did not compare it with analysts' forecasts.

The royalty was 63% of Genmab's revenue in the July to September 2026 quarter. Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any figure was collected. Nothing is fitted.

1. **Contract steps on the year's sales so far:** 12% up to $750m, 13% to $1.5bn, 16% to $2bn, 18% to $3bn, 20% above. This quarter's part is the total to date less the total a quarter earlier.
2. **Correct for deductions:** multiply by last quarter's ratio of actual royalty to step one (0.886 most recently).
3. **Currency:** Genmab reported in Danish kroner until 2024, so older quarters are adjusted by the change in the dollar/krone rate.

A **win** means our miss was smaller than the benchmark's. The benchmark is the hardest simple forecast (last year's figure for the same quarter x latest yearly growth) and, for October to December, Genmab's own yearly royalty guidance less the nine months already reported.

| Quarters | Won | Our miss | Benchmark's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **20 of 23** | **1.9%** | **10.7%** |
| Before the last 8 | 13 of 15 | 2.3% | 13.7% |
| Last 8 (2024Q4 to 2026Q3) | 7 of 8 | 1.1% | 5.0% |
| Outside 2020 to 2023, not seen before | 15 of 17 | 2.1% | 13.0% |
| January to June | 10 of 11 | 2.0% | 10.4% |
| July to December | 10 of 12 | 1.9% | 10.9% |
| 2020 to 2023 | 16 of 16 | 3.1% | 11.6% |

- **Lead:** 14 to 29 days, measured for every quarter.
- **The steps do the work.** Simply growing last quarter's royalty with J&J's sales misses by 13% on average and wins 10 of 23.
- **Against Genmab's guidance alone** (October to December, outside 2020 to 2023): 5 of 6, 1.8% against 9.2%.

## A correction after the first run

The first run showed 20 of 22 (miss 1.8% against 10.4%). The reviewer found that the shared scoring script had compared guidance and the simple forecast on different quarters when choosing the October-to-December benchmark. On the same quarters guidance was harder, so it is now the benchmark there. One win became a loss and one quarter was added as a win. `score_first_run.txt` is kept; `score_corrected.txt` has the figures above.

## Checks (independent reviewer, `review1.md`)

- **Rebuilt with separate code:** all 420 forecast values matched.
- **Figures:** no source figure the reviewer opened was wrong. The 2016 to 2018 royalties, first collected from search summaries, were confirmed on opened pages.
- **No early royalty figure found.** Genmab's notices on J&J's day give sales only.
- **Margins:** no win is by less than 0.5 points; five are by less than 1.
- **Weaker points:**
  - Genmab's guidance of November 2019 (DKK 3,000m) comes from a search summary. If it was wrong, the first run's 20 of 22 stands.
  - Two of the contract steps were found in print only from February 2019. Without the two quarters this could affect: 18 of 21.
  - 2016Q2 and 2016Q3 rest on J&J figures printed a year later. They are not in the counts above.
  - From 2020 on alone there are only 11 quarters outside 2020 to 2023: 9 won.

## Where it goes wrong

- **January resets.** The contract fixes a new exchange rate each year, which may be why two first quarters missed badly: 9.0% too high in 2020 and 9.9% in 2023 (cause not tested).
- **Deductions change.** In 2024Q2 the forecast was 6.4% too low. The share Genmab pays towards the injected version's technology had fallen after European patents expired in March 2024, a likely but unproven cause.
- **J&J overpaid** in some countries and corrected it in January 2024, so 2023Q4 mixes two bases. Using the corrected basis changes no win.

## Sources

Genmab's and J&J's reports were read through the owner's Quartr connection. J&J's release, the signal, is also free on J&J's own site. Exchange rates: European Central Bank. Genmab's investor site refuses scripts and was not used.

## Next step

**One live forecast.** For October to December 2026 the forecast is 17.7% of J&J's Darzalex sales for the quarter, in US dollars (20% x 0.886). Genmab's guidance implies about $773m. J&J should report in late January 2027 and Genmab in February. Two more quarters after that would replace enough of the seen ones to decide whether it is worth building.

## Files

`frozen_choices.json`; `extraction/` (figures with a link each, and notes); `score.py` and `../trio_score.py`; `score_first_run.txt`; `score_corrected.txt`; `periods.csv`; `scores.csv`; `review1.py`, `review1.md`.

## Forward test (set up 22 December 2026, before the quarter ended)

[forecast_live.py](forecast_live.py) uses the frozen method unchanged and reproduces all 42 scored quarters (`--check`). Darzalex sales for the quarter are typed in, exact to the million, from Genmab's own sales notice as reprinted online, and must be confirmed a second way. A run is scheduled for 27 January 2027, the day after Johnson & Johnson is due to report. The benchmark is Genmab's guidance less nine months, US$773m. Genmab should report around 10 February 2027 (unconfirmed).
