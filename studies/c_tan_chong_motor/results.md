# Tan Chong Motor: revenue from Malaysia's public car register (24 December 2026)

Checked by one independent reviewer, who rebuilt every forecast with separate code and agreed with the verdict ([review.md](review.md)). Sentences they found wrong are corrected here.

**Question.** Tan Chong Motor sells Nissan cars in Malaysia. A government file lists every car registered in the country, by maker and model. Does counting its cars give the company's quarterly revenue before it reports?

**Short answer: caution.** The count tracks revenue and cuts the average miss by a third, but it wins too few quarters to pass, and it has done worse than "same as last quarter" lately.

| | Won | Our miss | "Same as last quarter" misses by |
|---|---|---|---|
| **Outside 2020 to 2023** | **18 of 31 (58%)** | **6.5%** | **10.0%** |
| Before 2020 | 12 of 20 | 6.6% | 11.6% |
| 2024 on | 6 of 11 | 6.2% | 7.1% |
| **Last 8** | **3 of 8** | **7.3%** | **5.3%** |
| 2020 to 2023 | 12 of 16 | 6.8% | 21.0% |

A pass needs 22 of 31 and 5 of the last 8. It is not close.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any count or revenue table was opened. Nothing is fitted.

- **Forecast:** last quarter's revenue, with 75% of it moved by the change in the group's car registrations and 25% held flat.
- **75% is a guess.** The rest stands for servicing, lending, Vietnam and other countries.
- **Each model has a rough price weight,** set from general knowledge: an Almera counts 1.0, a Serena 1.7, a Navara 1.3. No price list was opened.
- **Forecast date:** ten days after the quarter ends. The usual lead is 47 days; the shortest is 24.
- **Quarters:** January 2015 to September 2026, 47 in all, 31 outside 2020 to 2023. 2014 needs figures from 2012, which our source does not have.

"Same as last quarter" was the hardest simple forecast to beat. "Same quarter a year ago", "a year ago times latest growth" and "average of two years" missed by 15% to 18%.

## What helps and what does not

- **The count sees the company.** Changes in registrations and in revenue move together (correlation 0.81), and the direction was right in 23 of 31 quarters.
- **The model weights add little.** Counting every car alike: 17 of 31, 6.9%.
- **"Same quarter last year x growth in registrations"** does about as well: 18 of 31, 6.6%. It uses the signal, so it is not a simple forecast.
- **Moving all revenue with registrations is worse:** 16 of 31, 8.9%.
- **The first two months are not enough:** 14 of 31, 9.5%, and none of the last 8.

## Why it has weakened

Nissan registrations fell from about 10,000 a quarter in 2016 to about 1,000 in 2026. Revenue fell much less. Revenue per car counted (weighted) went from about RM100,000 to RM245,000, so a growing part of revenue is not new cars in Malaysia. A fixed 75% now overreacts.

With 30% to 50% instead, the same formula wins 21 or 22 of 31 and 4 or 5 of the last 8; at 30% it would meet every mark. **That was tried after seeing the score, so it does not count.** Nothing known beforehand supported a lower share: the reviews put cars, and Malaysia, at about nine tenths of revenue. It is a fair idea to fix now and test on new quarters.

## How fragile is it?

| Test | Won | Miss, ours / rival's |
|---|---|---|
| Without the quarters round the 2015 and 2018 tax changes | 14 of 26 | 5.7% / 7.5% |
| Without July to December 2018 only | 16 of 29 | 6.5% / 8.4% |
| Without 7 quarters whose revenue was seen beforehand | 15 of 24 | 6.8% / 11.3% |
| Forecast made 30 days after the quarter instead of 10 | 18 of 31 | 6.5% / 10.0% |

- **Tax holiday, June to August 2018:** the biggest miss is April to June 2018, 26% too high. Cars were registered in June, but the revenue came the next quarter.
- **The sales-tax waiver** (June 2020 to June 2022) falls inside 2020 to 2023, which the verdict leaves out.
- It could lose two more quarters and still be "caution". Losing three would make it "skip".

## Weak points

- **The scorer was saved to the public record together with the revenue table,** seconds before scoring. Only file times show it was written before revenue was read.
- **Revenue comes from a broker, not from the company.** The company's site terms bar copying and the exchange refuses scripts. We read MIDF's public results reviews instead. The quarters add up to the printed yearly totals within RM0.2m for 2014 to 2025, but no company report was opened.
- **Nine of 55 figures are not from the quarter's own review.** Seven come from a later review's comparison column. Two, for early 2013, are worked out from growth rates and the year's total.
- **Results dates are assumed:** the working day before the review, or two months after the quarter if there is none.
- **Brands are only partly confirmed.** The reviews name Nissan and, from late 2025, TQ Wuling. Renault and Infiniti are from general knowledge and a web search. They are few, and no review we hold names them. UD Trucks, another group brand, is not counted.
- **The register is today's copy.** Corrections since then cannot be seen, and publication dates before December 2026 are not recorded. We cannot show that this open file was online in earlier years, so the older forecasts may not have been possible at the time. Nissan counts differ from the industry's figures quoted at the time by about 5% in most quarters, and by up to 21%.

## Other early news looked for

- No revenue target or early revenue figure appears in the 68 MIDF notes we hold.
- The car industry association publishes Nissan sales each month. That is the same information, so others can make this forecast too.
- The company's own notices and press interviews were not checked.

## Question for the owner

May scripts read reports on tanchonggroup.com? Its terms say content "shall not be modified, copied, distributed".

## Sources

- **Registrations:** [data.gov.my](https://data.gov.my/data-catalogue/registration_transactions_car), Road Transport Department Malaysia, CC BY 4.0. Summed by quarter and weighted by us.
- **Revenue:** results reviews by [MIDF](https://www.midf.com.my/reports) (MBSB Research from 2025). Its disclaimer offers the material for reference and information, not for business or commercial purposes, and does not mention copying. This is private, non-commercial research. The review used for each quarter is named in `revenue.csv`.
- First output: `out_first.txt`. Later runs: `out_late.txt`, `out_two.txt`, `out_checks.txt`.
