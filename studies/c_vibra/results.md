# Vibra Energia: fuel revenue from its own monthly litres and pump prices (25 December 2026)

**Question.** Brazil's fuel regulator, ANP, publishes how much each distributor sold every month, by product, and the average pump price. Do Vibra's litres x prices give its quarterly net revenue before it reports?

**Short answer: too few quarters to judge, but very promising.** Eleven quarters count and the formula won all eleven: an average miss of 1.0% against 5.7%. We ask for at least twelve. The next one, October to December 2026, would be the twelfth, with results expected in late February or March 2027. A loss there would leave 10 or 11 of 12, depending on which simple forecast is then the hardest: the two hardest are almost level (5.68% and 5.70%), and against the second the formula has won 10 of 11.

| Quarters | Won | Our miss | Hardest simple forecast | Its miss |
|---|---|---|---|---|
| **Counted: Jan-Mar 2024 to Jul-Sep 2026** | **11 of 11** | **1.0%** | last quarter's litres at new prices | **5.7%** |
| Last 8, same rival | 8 of 8 | 0.9% | the same | 5.5% |
| Last 8, hardest over those 8 | 7 of 8 | 0.9% | same as last quarter | 4.7% |
| 2019 (not counted, see below) | 3 of 4 | 0.7% | year ago | 3.8% |
| 2019 and 2024 on together | 15 of 15 | 0.9% | last quarter's litres at new prices | 5.4% |
| 2020 to 2023 (never counted) | 14 of 16 | 3.2% | diesel price | 9.4% |

**Lead: 10 to 45 days, usually 12, if the regulator keeps its timetable.** Shown by dated copies, for seven quarters: 1 to 37 days, and one day for three of them. Direction against the quarter before: right in 10 of 11.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json`, with the scorer, before any revenue table. Nothing is fitted. One main formula and three side versions were tried, once each.

- **Forecast** = last quarter's revenue x (litres x prices this quarter) / (litres x prices last quarter).
- **Litres:** Vibra's own monthly sales of petrol, ethanol, diesel, fuel oil and jet fuel.
- **Prices:** national average pump prices; producer prices for jet fuel and fuel oil, which have no pump price.
- **Why last quarter's ratio:** taxes and margins sit inside it and move with the rules, not the season. The season is already in the litres.
- **Revenue:** fuel only, as first printed. Up to 2024 this is the company's net revenue line. From 2025, when the electricity company Comerc came in, it is Retail + B2B adjusted net revenue. That is the consolidated line less Renewables.

| Quarter | Results | Lead, days | Reported, R$ m | Our miss | Rival's miss | Same as last quarter |
|---|---|---|---|---|---|---|
| Jan-Mar 2024 | 8 May 2024 | 13 | 39,771 | -0.7% | +7.6% | +10.3% |
| Apr-Jun 2024 | 6 Aug 2024 | 12 | 42,297 | -1.1% | -4.3% | -6.0% |
| Jul-Sep 2024 | 5 Nov 2024 | 11 | 46,444 | -1.5% | -6.9% | -8.9% |
| Oct-Dec 2024 | 24 Feb 2025 | 30 | 44,447 | +0.4% | +4.2% | +4.5% |
| Jan-Mar 2025 | 6 May 2025 | 11 | 43,838 | -1.3% | +6.2% | +1.4% |
| Apr-Jun 2025 | 11 Aug 2025 | 17 | 44,401 | +0.1% | -4.2% | -1.3% |
| Jul-Sep 2025 | 5 Nov 2025 | 11 | 46,882 | +0.5% | -6.6% | -5.3% |
| Oct-Dec 2025 | 11 Mar 2026 | 45 | 48,717 | -0.6% | -3.4% | -3.8% |
| Jan-Mar 2026 | 6 May 2026 | 11 | 46,664 | +0.2% | +9.1% | +4.4% |
| Apr-Jun 2026 | 14 Aug 2026 | 20 | 55,820 | -2.7% | -5.7% | -16.4% |
| Jul-Sep 2026 | 4 Nov 2026 | 10 | 55,500 | +1.6% | -4.3% | +0.6% (won) |

Other simple forecasts on the eleven: same as last quarter 5.7% (it won once), diesel price 6.2%, year ago x latest growth 6.8%, year ago 7.9%. No company guidance for fuel revenue was found; it only guides on Comerc's profit.

## Were the litres public in time?

This is the main doubt.

- **The timetable:** ANP's page says it updates on the 20th with a preview of the month before, and on the 1st with the final month before that. Dated copies from March 2022 to February 2026 say so. We date each forecast the 25th, the latest preview day seen.
- **January 2025 on (7 quarters):** a dated copy shows an update before each results day. For three of them that is only one day before. On these seven alone: 7 of 7, 1.0% against 5.7% (6 of 7 against "same as last quarter", which is the hardest there at 4.7%).
- **The four quarters of 2024** rest on the printed timetable. We found no copy of the page between January and December 2024. The review found that the regulator's own monthly paper already held national litres for March 2024 on 29 April and for December 2024 on 4 February 2025, both before results. For June and September 2024 nothing dated before results was found.
- **The timetable is not always kept.** Copies of 24 April, 24 August and 23 September 2025 do not yet show that month's preview, and in January 2024 an update came on the 15th.
- **The preview can be trusted, where it could be checked.** Files saved in March 2022 already held January 2022. For fuel and for jet fuel, today's figure for that month is the same. That is one preview only. No earlier month changed by more than 0.04%. The jet fuel file saved in August 2026 has not changed since, but it already held final figures, so it says nothing about previews.
- **2019 is not counted.** We found no proof that the monthly file was public then. The rule was set before scoring: proof had to be found before the first score, so none found later can add these quarters. The review did find that the regulator printed each distributor's share by product in a quarterly bulletin. The two 2019 issues it could date came out after Vibra's results (10 June and 14 August, against 6 May and 31 July).

**Note added 25 December 2026, after the review: a warning from the regulator that this study had missed.**

- **What it said.** A saved copy of ANP's download page, changed on 7 May 2026, carries this notice above the fuel file (translated): "The open data on the movement of liquid fuels show inconsistencies in the recent data (from October 2025 on). The data will be updated soon." It is not on the copy changed on 23 March and is gone from the one changed on 3 August. It does not cover the jet fuel file.
- **What it means.** For October-December 2025 and January-March 2026 the litres then in print may have been wrong, and nobody can now say by how much: no older copy of the file was found. This study uses today's corrected file, which can flatter those two quarters. Their dated copies prove an update, not a sound file.
- **Score without the two:** 9 of 9, 1.1% against 5.6% (last quarter's litres at new prices). Against national litres x prices: 7 of 9, 1.1% against 2.5%.
- **Also without April-June 2026,** whose forecast divides by the January-March litres: 7 of 8, 0.9% against 4.8% (same as last quarter).
- **The two quarters still count under the rules fixed beforehand,** and the first score is unchanged. But a twelfth quarter in 2027 would complete a dozen that includes these two. Worked out in `../c_ipiranga/review.py`.

## How much is skill?

**Very little. This is close to bookkeeping.** Its value is that both halves are public before the accounts. Anyone can do the sum, and analysts may already.

| Version | Won against the hardest rival | Miss |
|---|---|---|
| **The formula** | 11 of 11 | 1.0% |
| Litres only, no price | 9 of 11 | 4.3% |
| Whole market's litres, not Vibra's | 10 of 11 | 2.7% |
| Year-ago ratio | 9 of 11 | 2.4% |

Vibra's own litres and the prices both matter. Set directly against the whole-market version, the formula won 9 of 11.

## How fragile?

Items fixed beforehand (`fragility.py`):

| Test | Won | Our miss |
|---|---|---|
| Last month missing from both quarters | 10 of 11 | 3.1% |
| No jet fuel or fuel oil | 10 of 11 | 1.6% |
| Pump prices less R$0.60 a litre | 11 of 11 | 0.8% |
| 2019 with the litres as saved in 2022 | 4 of 4 | 0.7% |
| Any one quarter dropped (hardest rival picked again) | 9 or 10 of 10 | 0.8% to 1.1% |

**The odd quarter** is April to June 2026, when revenue jumped 20%. It is our worst miss (2.7%). Without it our miss is 0.8% against 4.6%.

## Weak points

- **Revenue is not what moves this company.** Its profit depends on the margin per m3, which this says nothing about.
- **Tax changes break the ratio.** In 2022 and 2023 the misses reached 8%, when federal taxes were cut and restored and the state tax became a fixed amount. A new change would do the same in its first quarter.
- **Pump prices include tax and the station's margin.** Only their change matters here, and taking off a fixed margin changes little.
- **The headline includes electricity.** Adding last quarter's figure for it gives 1.0% against 5.4% over six quarters. This check was added after scoring.
- **Litres are declared by the companies** and may be corrected later.
- **Lubricants, coke and services** are not in the litres; the ratio carries them.
- **Name changes** are no problem: today's file uses "Vibra Energia" throughout, older files "Petrobras Distribuidora".

## Checks and rules

- **Order kept in the record:** rules and scorer, then revenue, then one score (`out_first.txt`). Nothing was amended.
- **What was already seen:** while finding out what exists, some releases were read, so 13 revenue figures were known before the rules were fixed: 6 of the 11 counted quarters and 5 of the last 8. The last 8 are therefore not an untouched test. No forecast had been tried. On the five counted quarters not seen, the formula won 5 of 5 (0.7% against 4.9%). The figures seen are listed in the frozen file.
- **No input rests on a search summary.** Every revenue figure was read on the page of the company's own release, linked in `revenue.csv`. Figures for 2018 are comparatives in later releases, because the 2018 releases were not available.
- **ANP: used with permission reported by the project owner (25 December 2026).** We have not seen the written permission. The terms are linked on its pages, but were read only at the review. The [site terms](https://www.gov.br/anp/pt-br/acesso-a-informacao/termos-de-uso-privacidade-e-seguranca-1) allow non-profit copying with the source named. A [2021 document on its services](https://www.gov.br/anp/pt-br/acesso-a-informacao/termo-uso-politica-privacidade-lgpd.pdf) forbids robots and automatic collection without written permission. It is unclear whether that covers the open data files, so permission was asked for. The test's own downloads came before it.
- **Not confirmed:** the Internet Archive's terms page could not be read.
- **Blocked:** the Internet Archive's search failed four times (error 503, out of service) on different old ANP addresses. No page refused us.

**Independent review:** `review.md`. Every number was reproduced; sentences on lead, timing, 2019 and the figures already seen were corrected.

## Sources

- ANP: [sales files](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/dados-abertos-movimentacao-de-derivados-de-petroleo), [prices](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos). Saved copies: Internet Archive, listed in `requests_log.csv`.
- Vibra's results releases, read in Quartr, for example [Jul-Sep 2026](https://web.quartr.com/m/documents/4030465).
