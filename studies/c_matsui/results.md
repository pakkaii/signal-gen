# Matsui Securities: quarterly revenue from its own monthly figures (25 December 2026)

**Verdict: not testable until the owner rules on the site's policy.** The idea itself was not scored. Even with a yes, only **11 quarters** outside 2020 to 2023 can be read today, and a verdict needs 12.

**Question.** Matsui is a Japanese online broker. Each month it posts customers' share trading, margin loans (money lent to customers to buy shares) and accounts. Do they give quarterly revenue before the results?

## What stopped it

- **Robots file:** does not bar the investor pages.
- **[Site policy](https://www.matsui.co.jp/utility/rule/policy.html):** 「当社の許可なく転用・販売することを禁じます」. In our translation: reuse for another purpose, or sale, is prohibited without the company's permission. It does not mention scripts and makes no exception for private use.
- We read this as a possible bar, so we stopped after three requests (robots file, front page, policy). No monthly file was opened in this study. See [access.md](access.md).

## What could be measured without the site

Revenue was read by hand from the results papers on Quartr, for 18 quarters from April 2022.

**Simple forecasts, 11 quarters from January 2024:**

| Simple forecast | Average miss | Last 8 | From January 2025 (7) |
|---|---|---|---|
| **Same as last quarter** | **9.4%** | **8.8%** | **8.6%** |
| A year ago x latest growth | 13.4% | 12.2% | 12.4% |
| Same as a year ago | 20.0% | 21.6% | 23.8% |

"Last quarter x change in trading value" needs the monthly file, so it is not scored. It may be harder than these.

**From January 2025 the company gives away more than half.** It then began printing commission and currency revenue each month. These made up 53% to 61% of quarterly revenue in 2025 and 2026. So the fair rival is that printed revenue plus last quarter's remainder.

We could not score that rival, but the results papers show about how good it would be:

| Stand-in (uses figures printed only with the results, so **not a forecast**) | From January 2025 (7) |
|---|---|
| Commission and currency revenue + last quarter's remainder | 4.2% |
| The same, but the remainder keeps its latest growth | 2.5% |

The second line was thought of after seeing the figures.

## Does the idea still add anything?

**Before January 2025, possibly. Since then, little as written:**

- **Commission needs no forecast now,** and last quarter's rate would do it badly. The printed rate fell from 3.2 to 2.5 to 2.1 hundredths of a percent over the first three quarters of 2026. Using last quarter's rate would have put share commission about 28% too high in April to June and 19% too high in July to September.
- **Only the remainder is left,** mostly interest. The first stand-in was too low in all seven quarters, by 2.4% to 6.3%, because interest kept rising. A plain trend already removes much of that.
- **Margin loans explain only part of the interest.** Income on invested deposits rose from 399m yen (October to December 2024) to 2,397m (July to September 2026). That is about half of the rise in interest income, and it follows interest rates and deposits, not margin loans.

A better question for a new test: do margin loans, deposits and the policy rate forecast the remainder better than its own trend? Room to gain: about 2.5% of revenue.

## Points settled

- **History:** the scouts saw a workbook running from July 2002 to November 2026. When each old month was first posted is unverified.
- **Lead:** results come 25 to 29 days after quarter end. The November notice's file name suggests 1 December, which would leave about 24 to 28 days. Posting dates are unverified.
- **Early revenue:** no preliminary quarterly revenue was found among the results events Quartr lists since July 2022. Other notices and earlier years were not checked.
- **Guidance:** none. The results reports say the company posts monthly figures instead.
- **Free day trading:** one-day margin trades generally carry no commission. The company blames their growing share for part of the fall in the rate. The date they became free was not found.
- **Other changes:** no commission in the new NISA (tax-free) accounts, announced with the January 2024 results; narrower currency spreads made permanent in 2026.
- **Accounting change:** from April 2024, currency swap points paid to customers are netted off. January to March 2024 went from 11,308m yen to 10,336m. Without the quarter this distorts (April to June 2024), "same as last quarter" misses by 8.9%.

## What the owner can decide

1. **Rule that this is private use,** as for Nagoya: files stay on this computer, only results are published.
2. **Or ask Matsui's investor relations** (contact on the last page of its results decks): "May I download your monthly disclosure workbook and past results reports for private, non-commercial research, keep them on my computer, and publish only my own forecasts and scores, with credit?"
3. **Or allow Quartr as the route.** The results decks also print each quarter's trading value and average margin loans, which the company had posted monthly before. That would score the main formula on up to 11 quarters without the site, but not the printed-revenue rival.

**Our advice: low priority.** A yes opens the long history, but since January 2025 the original formula has little left to add. The twelfth quarter is due on 27 January 2027.

## Checks

- **Lines add up:** commission, trading and interest income equal revenue in 23 of 25 quarters. The last two are 5m and 6m yen short, which looks like a small line not shown in the deck.
- **Totals:** quarters match the printed year-to-date figures in all four periods checked, within 1m yen.
- **Order kept:** rules and scorer, then figures, then first score (`out_first.txt`, unchanged). The accounting fix and the trend line were added before the first score, in `frozen_amendment.json`.
- **Seen in passing:** the decks show trading value and margin loans beside revenue. We did not record them or put them in the formula, but a later test is not fully blind. The commission-rate point above also uses figures printed with the results.
- **Versions:** four fixed (one main, three side), none scored.

## Sources

Matsui's results papers on [Quartr](https://web.quartr.com/m/companies/20988), one link per figure in `revenue.csv`. Used here: [results report, October 2026](https://web.quartr.com/m/sources/s84990352013) (free one-day trades), [deck, October 2026](https://web.quartr.com/m/sources/s63227048209) (commission rate), [same deck](https://web.quartr.com/m/sources/s81164326046) (income on deposits), [deck, April 2025](https://web.quartr.com/m/sources/s48388197330) (monthly commission and currency revenue), [deck, July 2024](https://web.quartr.com/m/sources/s59032867086) (accounting change).

Forecasts of a reported figure, not investment advice.
