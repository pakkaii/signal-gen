# Eternit (ETER3): do customs dollars give the asbestos export revenue? (27 December 2026)

*Draft, not yet independently reviewed.*

## Verdict: build with caution

The forecast came closer than the hardest simple forecast in 20 of 27 quarters, with an average miss of **9.4% against 17.9%**. That meets the bar for "worth building", but with nothing to spare: it won 5 of the last 8, the least allowed. If one of those five had gone the other way, the bar would fail. The rule fixed beforehand holds such a case at caution.

Three warnings:

- **Since 2024 the lead is thin.** Our miss was 13.4%, against 16.7% for the hardest rival. The same rival with the exchange rate added missed by 13.9%, and we beat it in only 6 of 11 quarters.
- **A shorter form does about as well.** Year-ago revenue x growth of customs reais missed by 10.0% and was closer than ours in 16 of 27 quarters. Our four-quarter ratio has not earned its place.
- **Dollars add little to kilos lately.** Over all 27 quarters the same formula on kilos missed by 12.0%. Since 2024 it is 13.7% against 13.4%.

## The idea

Eternit's mine at Minaçu digs chrysotile (white asbestos) and now sells all of it abroad. Brazil's trade ministry publishes the kilos and dollars of these exports each month, by town, a few days after the month ends. Eternit prints the revenue weeks later. An older study here scored only the tonnes. This one scores the money, in reais.

**Formula:** customs dollars of each month x that month's average dollar rate, added up for the quarter, x (revenue of the last four quarters / customs reais of the same four).

**Figure:** 2015 to 2018, the group's export revenue ("Mercado Externo"), because the mine then also sold at home. Since 2020, the revenue of the chrysotile segment. The two are the same thing since home sales ended in early 2019; the 2024 and 2025 releases print the same number under both names, but for rounding.

## Scores

A win means a smaller percentage miss.

| Forecast | 27 counted | last 8 | since 2024 (11) | we win, of 27 |
|---|---|---|---|---|
| **Ours** | **9.4%** | **13.5%** | **13.4%** | |
| *Grade A: no customs file* | | | | |
| Year ago x latest growth (hardest) | 17.9% | 17.5% | 16.7% | 20 |
| The same with the exchange rate | 18.0% | 15.3% | 13.9% | 18 |
| Half last quarter, half a year ago | 18.2% | 18.8% | 18.4% | 19 |
| Last quarter | 19.1% | 32.2% | 28.7% | 20 |
| Average of four quarters | 19.5% | 25.2% | 22.4% | 19 |
| A year ago | 23.3% | 19.7% | 18.4% | 20 |
| *Grade B: shorter forms and side versions* | | | | |
| Year ago x growth of customs reais | 10.0% | 16.2% | 14.5% | 11 |
| Window half a month earlier (26 quarters) | 8.4% | 15.9% | 13.3% | 9 of 26 |
| Our formula on kilos, with the rate | 12.0% | 13.8% | 13.7% | 15 |
| Our formula without the rate | 14.6% | 13.9% | 13.9% | 19 |
| Last quarter x growth of customs reais | 15.1% | 14.6% | 18.3% | 21 |
| **Old tonnes rule:** last quarter x growth of kilos | 15.9% | 14.1% | 17.6% | 20 |
| **Old tonnes rule:** year ago x growth of kilos | 22.4% | 18.3% | 17.8% | 21 |
| Customs reais alone | 23.0% | 27.7% | 25.9% | 23 |

- **Grade A: worth building by the bar, held at caution. Grade B: skip** (11 of 27 against the best shorter form).
- The old tonnes rule beats the hardest simple forecast in 15 of 27 quarters (from last quarter) or 11 (from a year ago).
- Without the two quarters seen beforehand (July to September 2025 and 2026): 18 of 25, 9.2% against 17.4%.
- 2015 to 2018: 13 of 16, 6.7% against 18.7%. From 2020 to 2023 and January to March 2019 (not counted): 10.6% over 14 quarters.
- Direction against last quarter: right in 23 of 27.
- Company plan (45,000 tonnes a quarter, or 180,000 for 2025, x last quarter's price): missed by 31.5% over seven quarters and 24.1% over four. Ours: 15.3% and 14.5%.
- All 25 rivals, four versions and ten shorter forms are in `out_first.txt` and `out_fixed.txt`.

## Why it works, and why not better

Tonnes, dollar price and the exchange rate all swing, and customs sees all three. What it does not see is the day Eternit books the sale. Revenue per customs real is about 0.8 and ranged from 0.64 to 1.01 since 2024. July to September 2018 was missed by 32%, January to March 2024 and October to December 2025 by 25%.

One reason written into the rules was wrong: we expected revenue to be above the customs value because of sea freight. It is about a fifth below. The company speaks of an "ex-works" (at the mine gate) price, so the customs value probably includes transport to the port. The ratio takes care of this.

## How fragile is it?

- Leaving out any one quarter: the bar is still met in 11 cases and falls to caution in 16. It never falls to skip.
- Against three other named rivals the bar would give caution, never skip.
- Rivals thought of after the score: eight tried, none has a smaller miss than ours over the 27. Two are slightly better since 2024 (12.7% and 13.2% against 13.4%).
- Random errors of 5% in each customs month: average miss 9.8%, but the full bar is met in only a quarter of tries.

## Lead

Counted from the 8th of the month after the quarter: **27 to 38 days, usually 33**; for October to December 62 to 109 days. January to March 2018 is dated 28 April, because the release before it came late. **The 8th is assumed for old months.** Only two customs stamps are proven (6 November and 4 December 2026). Customs amounts are today's revised ones, not first prints.

## Next forecast: October to December 2026

- December's customs figures are due about 8 January 2027. Results are expected on 2 March 2027 (Quartr's calendar, read by the older study; not checked again).
- Ratio to use: 0.772. October and November give 74 million reais so far; December is still to be added.
- **Court risk:** Brazil's Supreme Court struck down the state law under which the mine exports; the closing date is not set. Check it before any forecast.

## Data and terms

- **Customs:** Comex Stat, Brazil's trade ministry, code 2524, Minaçu (credited, amounts unchanged; Creative Commons BY-ND as noted by an earlier study). Read from `studies/c_eternit`.
- **Revenue:** 49 releases from ri.eternit.com.br, already on disk; its terms hold no ban on scripts (read by the older study). Every counted figure stands in its own release; quarters add up to the printed totals of all twelve years checked. No figure was only rough. Three uncounted ones (July 2020 to March 2021) were read by eye from pictures.
- **Exchange rate:** Brazil's central bank, series 3698, on disk; within 0.43% of the ECB's rates in every month.
- No web request and no Quartr call was made.

## Order and slips

Commits (UTC, 27 December): rules 642fa8a 16:07, revenue 687c006 16:09, customs 4f6de2a 16:10, first score 2a63f08 16:11.

- The steps are in order, but only one to two minutes apart. The commits alone cannot rule out an early look.
- The tester had seen all export tonnes, the older verdict on them, one revenue figure, and the idea note's headline that simple forecasts miss by about 18%.
- The scorer crashed after the six deciding tables, in a table for information. The first output is kept; the corrected one starts with the same text (`frozen_amendment.json`).

*Forecasts of a reported figure, not investment advice.*
