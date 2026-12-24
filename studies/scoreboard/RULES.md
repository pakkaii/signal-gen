# Scoreboard rules

Fixed on 23 December 2026, before any October to December 2026 result was out. Changes are allowed only for periods not yet reported, and must be listed at the bottom with a date.

1. **Only early forecasts count.** The forecast must be saved on a day before the company reports. If a period was saved twice, the first row counts.
2. **The reported figure is the first one the company prints,** on the study's own definition, confirmed a second way. Later restatements are ignored.
3. **A win** means our forecast was strictly closer than the benchmark. Where the company's own guidance gives a number for the period, we must beat that too. A tie is a loss.
4. **The benchmark is fixed now,** in [registry.csv](registry.csv). It is the hardest simple forecast each study named. Nothing easier or harder is picked afterwards.
5. **Void** only if the company stops printing the figure on that definition. The reason is written down before the figure is compared.
6. **One result never changes a verdict.** A verdict is looked at again after four fresh periods, or three where the study said so earlier (Adani Power, Genmab).
   - **Up** to worth building: at least 70% of the fresh periods won, a smaller average miss on them, and the whole record, old and new, meets every bar in the [protocol](../DEEP_TEST_PROTOCOL.md) even if one won period is flipped.
   - **Down** one step: fewer than half won, or an average miss no smaller than the benchmark's, or the whole record no longer meets the bar for its present verdict.
   - **Otherwise** it stays.
   - Second lines (role `second`) never move a verdict.
7. **All main lines together.** The first live period of each main line forms one joint test.
   - **Pass:** at least 70% won, and a result that good would come from coin flips at most 5% of the time. With all 18 lines that means 13 wins.
   - **Fail:** fewer than half won. Anything between is inconclusive.
   - A forecast that was never saved is left out and named.
   - The coin-flip figure is too kind: some lines are related (three Pakistani vehicle makers, two Embraer lines, four airlines), so luck could do this somewhat more often.
8. **Main lines** (`main`) are the ones each study said it would watch, where the verdict is caution or better, or too few quarters. Each airline has one main line. Studies recorded as skip are shown but not counted.
9. **CD Projekt and 11 bit** are shown but not counted in the joint test: their results were already out when these rules were written.

## Changes

- **23 December 2026, before any October to December 2026 result was out:** three main lines added: Great Wall Motor, BYD and China Southern Airlines (group revenue, October to December 2026; tested the same day in `c_hk_trio`). The joint test in rule 7 now has 21 lines, so a pass needs 15 wins instead of 13. The percentages and every other rule are unchanged. Three related lines (two Chinese carmakers with the same buyers, one airline) add to the caution about luck in rule 7.
- **24 December 2026, before any October to December 2026 result was out:** three main lines added: Geely, Air China and China Eastern Airlines (group revenue, October to December 2026; tested on 23 December in `c_hk_four`). The joint test in rule 7 now has 24 lines, so a pass needs 17 wins. A second line compares Geely with the growth forecast, which beat it in 5 of its last 8 quarters; like every second line it never moves a verdict. China Eastern's benchmark is the harder growth forecast its verdict rests on. The percentages and every other rule are unchanged. Four Chinese airlines and three Chinese carmakers are not separate evidence, which adds to the caution about luck in rule 7.
- **24 December 2026, later the same day, before any October to December 2026 result was out:** two main lines added: TVS Motor (parent-company revenue) and Dom Development (group revenue), October to December 2026; tested that day in `c_dom_tvs_hypoport`. The joint test in rule 7 now has 26 lines, so a pass needs 19 wins. Two second lines are shown for Dom Development: our forecast without the flat-price term, which did better in the test, and our forecast against a rival that uses the same count of flats and beat it in 5 of the last 8 quarters. The percentages and every other rule are unchanged.
- **24 December 2026, evening, before any October to December 2026 result was out:** one main line added: Pakistan State Oil (petroleum segment sales, October to December 2026; tested that day in `c_pso`, verdict too few quarters). Its benchmark is a year ago x latest growth, the hardest over the nine quarters that could be forecast on time; a second line compares it with last quarter x the change in pump prices. The joint test in rule 7 now has 27 lines, and a pass still needs 19 wins (70% of 27 is 18.9). The percentages and every other rule are unchanged. A fourth Pakistani company adds to the caution about luck in rule 7.
- **25 December 2026, before any October to December 2026 result was out:** one main line added: Vibra Energia (fuel net revenue, October to December 2026; tested that day in `c_vibra`, verdict too few quarters). Its benchmark is last quarter's litres at new prices, the hardest over the eleven counted quarters. Two second lines are shown: against last quarter's revenue, which was almost as hard (5.70% against 5.68%), and against national litres x prices, the harder rival named by the reviewer. The joint test in rule 7 now has 28 lines, so a pass needs 20 wins (70% of 28 is 19.6). The percentages and every other rule are unchanged. It uses the same method as Pakistan State Oil, which adds to the caution about luck in rule 7.
