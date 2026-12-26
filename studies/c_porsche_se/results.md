# Porsche SE: quarterly profit share from Volkswagen (25 December 2026)

**Verdict: build with caution** (changed 26 December 2026). By [the owner's decision](../recheck_passes/RULES.md), a verdict judges the early data, not our exact formula: against the best forecast made without Volkswagen's report, ours missed by 10.5% against 31.5% and was closer in 11 of 15 quarters and 5 of the last 8. That meets the bar for "worth building", but one lost quarter would break it, so it is held at caution. Use the simpler sum described below. See the [audit](../recheck_passes/findings/older_tests.md).

Independently reviewed: see `review.md`. The reviewer rebuilt the score exactly and agrees.

**Verdict on our exact formula: skip.** It was closer than every forecast that ignores Volkswagen's result, but an even simpler sum with the same input was closer still. That sum is Volkswagen's profit x the share Porsche SE owns, with goodwill write-downs added back. It averaged a 7.0% miss against our 10.5%.

**Question.** Porsche SE owns about 32% of Volkswagen and books that share of its profit. Volkswagen reports about two weeks earlier. Does its profit give Porsche SE's "result from ongoing at-equity accounting, thereof Volkswagen AG"?

**Short answer: yes, but this is largely a bookkeeping link.** A good score mostly shows that the accounting works, and anyone can do the sum. It is a profit line, not revenue.

| Quarters | Our miss | Best without Volkswagen's result (last quarter) | Won | Best of all (share x profit, goodwill added back) | Won |
|---|---|---|---|---|---|
| **Counted (2019, Q1 2024 to Q3 2026)** | **10.5%** | **33.3%** | **13 of 15** | **7.0%** | **8 of 15** |
| Last 8 | 16.8% | 42.6% | 6 of 8 | 11.7% | 4 of 8 |
| Without Q3 2025 and Q3 2026 | 10.5% | 31.7% | 11 of 13 | 6.4% | 7 of 13 |
| 2020 to 2023 (not counted) | 2.3% | 70.5% | 15 of 16 | 2.8% | 12 of 16 |

A miss is the error in euros divided by the average size of the four quarters before. Plain percentages break down when the figure is near zero (EUR 6m in Q3 2026).

**Does it beat both kinds?** The first kind, yes. The second, no.

| Simple forecast | Its miss | We won |
|---|---|---|
| *Without Volkswagen's result* | | |
| Last quarter | 33.3% | 13 of 15 |
| Porsche SE's own yearly forecast | 37.5% | 12 of 15 |
| Year ago x latest growth | 38.4% | 13 of 15 |
| Year ago | 42.4% | 15 of 15 |
| Two-year average | 45.9% | 15 of 15 |
| *With Volkswagen's result* | | |
| Plain one-line version (profit x last quarter's ratio) | 86.7% | 9 of 15 |
| The same, goodwill added back | 9.6% | 8 of 15 |
| Share x profit | 31.0% | 9 of 15 |
| **Share x profit, goodwill added back** | **7.0%** | 8 of 15 |

**The verdict depends on the last group.** The task named only the plain one-line version from it. We added the other three before reading any figure. Against the task's own list alone, the hardest would be last quarter, and the bar would read "worth building". Without the shorter sum alone it is still skip: the plain ratio with goodwill added back misses by 9.6%. We keep "skip", because a formula should beat a shorter sum from the same number.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` and committed before the figures were collected. A few were known already (see the end). Readable copies of 27 reports were on the disk by then; we opened only copies with the digits hidden. Nothing is fitted. The first score is in `out_first.txt`, unchanged; no input was corrected afterwards.

**Forecast = share x (Volkswagen's profit for its shareholders + goodwill write-down) - last known charge**

- **Share:** the last one Porsche SE had printed (30.8% to 31.94%).
- **Goodwill write-down:** Volkswagen's cut in the value of its Porsche business (EUR 2.7bn in Q3 2025, 6.4bn by September 2026), times the 75.4% it owns. Porsche SE does not pass this on.
- **Charge:** what Porsche SE deducts for its own purchase-price sums, taken from the quarter before.

| Side version (cannot decide) | Miss | Won against the best of all |
|---|---|---|
| Average of the last four charges | 10.5% | 6 of 15 |
| Without the goodwill step | 42.2% | 6 of 15 |

## Doubts

1. **The charge step does harm.** It is usually EUR 5m to 30m. Since late 2023 it has been outside that range in half of the quarters (minus 72m to 404m). In the fourth quarters of 2023 and 2024 it jumped to 238m and 404m, because Porsche SE wrote down hidden reserves. Volkswagen's profit does not show these, and we wrongly carried both jumps into the next quarter.
2. **The better sum was named beforehand as a rival, not as our forecast.** It was too high in 31 of 34 quarters, usually by about EUR 15m. It needs its own count from Q4 2026.
3. **We knew about the goodwill step before fixing the rules.** Without those two quarters the verdict is the same.
4. **Small differences decide the wins.** With EUR 25m of random error in our forecast, we win 5 of 15.

**One unusual quarter.** Q4 2024: forecast EUR 987m, reported 595m. Without it our miss is 8.2% and the simpler sum's 4.3%. Leaving out any single quarter still gives "skip".

## Company forecasts and early warnings

Porsche SE's yearly forecast is for its whole group result, so it pins the quarter only in the fourth. There it missed by 58.8% on three quarters. It changes when Volkswagen's does. Notices and reports with a number, or a withdrawal, inside or just after the counted years:

| Date | New range, EUR bn |
|---|---|
| 9 July 2024 | 3.5 to 5.5 |
| 27 September 2024 | 2.4 to 4.4 |
| 13 December 2024 | withdrawn |
| 7 March 2025 | about minus 20.0, or about 3.3 before write-downs (our sum) |
| 13 August 2025 | 1.6 to 3.6 (half-year report) |
| 19 September 2025 | 0.9 to 2.9, with Volkswagen's goodwill warning |
| 18 September 2026 | minus 0.5 to 1.5, with a second goodwill warning |
| 8 December 2026 | 0.4 to 2.4 |

## Timing

Every quarter's two dates and the proof are in `timing.csv`. The shortest lead was 2 days (Q4 2019), the longest 19.

- **Middle lead: 14 days.** Eight of 15 have a same-day file stamp. The rest rely on Quartr's dates.
- **Porsche SE's dates** come from the calendars in its own reports, or Quartr for Q4 2019. They are planned dates, not proof of the day.

## Next result

Porsche SE reports 2026 on 25 March 2027; Volkswagen is due on 9 March. A live forecast needs Volkswagen's full-year profit less its nine-month figure (minus EUR 2,074m), any new goodwill write-down, and the last printed share (31.9%). The Q3 2026 charge was EUR 51m; EUR 10m was the charge of Q2 2026.

**Watch the sale of Everllence.** Porsche SE's 8 December notice counts on a gain of about EUR 5bn at Volkswagen. If the sale slips into 2027, its own range falls by about EUR 1.5bn.

## Sources and terms

- **Porsche SE:** [its reports](https://www.porsche-se.com/) and urgent notices, one link per value in `pse.csv` and `guidance.csv`. The site has no robots file. Its imprint and privacy pages set no limit on copying or scripts.
- **Volkswagen:** its own reports, read on Quartr, one link per value in `vw.csv`. We took no figures from its website, whose terms say users shall "not use them for any commercial purpose".
- **Quartr was only the way we read Volkswagen's reports,** which are free and public, as in our earlier studies of Genmab and Labrador. The project's own rule is not to use Quartr as a signal.
- **Why no 2015 to 2018:** Volkswagen's interim reports for those years are only on its website. Its permission would add up to 16 quarters.
- **Not confirmed:** the dates of Volkswagen's Q1 and Q2 2018 reports and of Porsche SE's 2020 annual report. No counted quarter depends on them.
- **Seen before the rules were fixed:** Porsche SE's nine-month sums for 2025 and 2026, both goodwill write-downs, and the 32% share. Without the six quarters in those sums our miss is 8.0% against 7.1%, with 6 of 9 won.
- **Rule slips:** several Quartr calls were sent at once, about four times. None was refused.
