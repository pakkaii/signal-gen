# Independent review: Pakistan State Oil, petroleum sales

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py` or `trio_score.py`). "Miss" is the average miss in percent of the actual figure. The hardest simple forecast is last quarter's sales x the change in pump prices, unless stated.

## Verdict: not "worth building" yet. Promising, but too few quarters to trust.

The formula works very well. But the study does not have twelve quarters that could have been forecast on the dates it shows.

| Quarters counted | Won | Miss, ours v hardest simple forecast |
|---|---|---|
| All 13, as the study counts | 12 of 13 | 1.22 v 12.33 |
| January 2024 on | 11 of 11 | 0.92 v 13.44 (year ago x latest growth) |
| **Only quarters whose tonnes were all in print on the forecast date** | **9 of 9** | **0.89 v 12.28 (year ago x latest growth)** |
| Last 8 (all in print in time) | 8 of 8 | 0.85 v 15.68 |

The brief says to finish with "too few" when twelve quarters cannot be built, "instead of stretching the data". With 9, or at most 11, this is that case. It is not a caution for weak results: nothing here suggests the formula fails.

## 1. Rescoring

All 13 quarters give the same forecasts, simple forecasts, actuals and dates as `periods_first.csv`, apart from rounding. The only loss is October to December 2019 (3.3 v 2.3).

## 2. Inputs against the documents

- **Petroleum sales:** all scored figures agree with PSO's segment notes, by script or by reading the page image. Petroleum, gas and others add up to total sales. One definition throughout, parent company only, and the comparatives a year later are the same. Not checked: nine months to March 2022 (image only), which no scored forecast needs.
- **Tonnes from October 2023:** each figure is in the month's news, except those worked out from a percentage or share and a few small fuel amounts (petrol and furnace oil for August 2026) that I could not find. Totals agree with the printed totals for the years to June 2025 and 2026.
- **October 2023 to April 2024:** PSO's tonnes are market tonnes x a printed share, not printed tonnes. Same-day news, so in time. `results.md` does not say so.
- **2018 and 2019 tonnes are uncertain by about 3%.** For October to December 2018 the study has 1,825 thousand tonnes; PSO's half-year report implies 1,882. For October to December 2019 it has 1,988; the later half-year report implies 1,928.
- **Pump prices:** all rows equal the held price file.
- **Sales tax:** December 2018 (8% and 13%) and zero from March 2022 are unverified. The first touches only January to March 2019. Other rates for it leave 12 of 13. The zero rate is a constant in every later scored quarter.

## 3. Was everything public on the forecast date? No, for four quarters.

| Quarter | Forecast dated | What was not yet in print in the papers held |
|---|---|---|
| Jan-Mar 2019 | 3 Apr 2019 | October to December 2018 (from news of November 2019 to January 2021); March 2019 (from April 2020) |
| Oct-Dec 2019 | 7 Jan 2020 | December 2019 (from January 2021) |
| Apr-Jun 2024 | 2 Jul 2024 | June 2024 (from 2 July 2025) |
| Jul-Sep 2024 | 3 Oct 2024 | June 2024 again, in the base quarter |

The author argues that the council's table held these numbers at the time. That is likely, but unverified: no copy is held.

- **October 2024 is fine.** Its percentage was printed on 4 December 2024, before both forecasts that use it.
- **June 2024, from what was in print:** the news of 2 July 2024 said "flat in June" and "down 9% for the year". The first gives 665 thousand tonnes, and both quarters are still won. The second gives 718, and April to June 2024 is lost (3.5 v 3.2). July to September 2024 is won either way. So 10 is safe and 11 is fair.
- **2019 cannot be rescued.** The rival missed by only 4.3% and 2.3%, so the 3% doubt about the tonnes decides both quarters.
- No scored quarter's own tonnes come from a results document. The July to September 2019 base uses PSO's own report, approved before the forecast.

## 4. Order of work

- Rules at 20:22:49, extra rules and tonnes at 20:33:14, first segment note read at 20:34:09, sales figures saved at 20:37:12, first score at 20:37:41. Later variants were kept out of the verdict.
- The reports were already downloaded when the rules were fixed. The author says digits were masked; git cannot prove it.
- **The rule that brings in 2019 was written after seeing that only 11 quarters were possible.** This is disclosed, and it was not chosen for its score. But it does bend the bar: it turns "too few" into "worth building".

## 5. Skill or bookkeeping?

Close to bookkeeping, as the study says. PSO's own tonnes do matter: the whole market's tonnes x price wins 10 of 13 with a miss of 4.95. Whether brokers print the same sum before results was not checked. The held corporate-intent statement shows no sales or volume target.

## 6. Fragility

| Test | Won | Miss |
|---|---|---|
| One, two, three fewer wins of 13 | 85%, 77%, 69% | pass, pass, fail |
| Without Jan-Mar 2019 | 12 of 12 | 1.11 v 12.86 |
| Without Oct-Dec 2019 | 12 of 12 | 1.04 v 13.13 |
| Without the two quarters using June 2024 | 11 of 11 | 1.25 v 11.52 |
| Furnace oil 30% cheaper | 11 of 13 | 1.43 v 12.33 |
| Jet fuel priced as diesel | 11 of 13 | 1.47 v 12.33 |
| Rs 15 a litre of margins taken off | 11 of 13 | 1.22 v 12.46 |

The result is not fragile. The number of quarters is.

## 7. Sentences in results.md to correct

- "Worth building, with one condition." Should be: too few quarters. Nine could be forecast in time and all were won; two more rest on June 2024, printed a year later.
- "The press prints them within days." Not shown for the months in the table above.
- "The lead is 16 to 85 days." The shortest, 16, belongs to a quarter that could not have been forecast on that date from the papers held. Without the four quarters the range is 22 to 85.
- "June and October 2024 are rebuilt the same way." Add: June's percentage was printed on 2 July 2025, after both forecasts that use it. October's was in time.
- "Rest on tonnes partly rebuilt from percentages printed a year later." Add: so these forecasts could not have been made on the dates shown.
- "It passes each test except the last, which has too few quarters." The last test is the one that matters.
- Add that October 2023 to April 2024 is market tonnes x printed share.

## 8. Caveats that must be printed

- Nine quarters in time, at most 11. The bar is 12.
- It forecasts one line, not total sales.
- It is close to a sum anyone can do.
- October to December 2026 can be forecast in early January 2027. If June 2024 is accepted, its result would be the twelfth quarter.
