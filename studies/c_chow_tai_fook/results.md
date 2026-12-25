# Chow Tai Fook Jewellery: half-year revenue from its own quarterly shop-sales updates (25 December 2026)

**Verdict: build with caution, close to a pass** (one independent reviewer, who lowered it from "worth building"; see [review.md](review.md)). The numbers were rebuilt from the original papers without a difference. The record sits exactly on the bar when the company's own number is the one to beat, and our rule says a pass that hangs on one period is held at caution.

**Question.** Every quarter Chow Tai Fook (1929 Hong Kong) prints how much its shops' sales grew on a year earlier, in Mainland China and in Hong Kong, Macau and other markets. Does that give the half-year's revenue before the results?

**Short answer: yes, closely.** On the 16 counted half-years the average miss was **1.5%**. The hardest simple forecast missed by 13.4%.

| Half-years | Our miss | Hardest simple forecast | Won | With the company's own numbers put in | Won |
|---|---|---|---|---|---|
| **Counted (outside 2020 to 2023)** | **1.5%** | **13.4%** | **14 of 16** | **11.7%** | **12 of 16** |
| September 2014 to September 2019 | 1.2% | 14.5% | 10 of 11 | 13.9% | 9 of 11 |
| September 2024 on | 2.0% | 11.1% | 4 of 5 | 6.8% | 3 of 5 |
| Last 8 counted | 1.5% | 12.3% | 7 of 8 | 8.8% | 5 of 8 |
| Last 8 of the calendar (March 2023 on) | 2.9% | 10.1% | 6 of 8 | 7.5% | 5 of 8 |
| Pandemic halves (not counted) | 4.3% | 22.7% | 8 of 9 | 20.0% | 8 of 9 |
| All 27 | 2.3% | 17.5% | 24 of 27 | 13.6% | 20 of 27 |

- **Hardest simple forecast:** the average of the same half one and two years ago. The others missed by 13.8% (a year ago), 15.7% (a year ago x latest growth) and 25.1% (last half). We won 14, 15 and 16 of 16 against them.
- **Company's own numbers:** in two counted halves the company printed a revenue number the same evening as its update. There, that number is the one to beat. It won both times (0.6% and 0.5% against our 0.7% and 1.7%).
- **The last two columns decide.** A pass needs 12 of 16 and 5 of the last 8, and the record is exactly that. One more loss would fail, so the verdict is held at caution.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any figure was put in a table. Nothing is fitted.

**Forecast = mainland revenue a year ago x shop-sales growth x currency x VAT + other revenue a year ago x shop-sales growth**

- **Growth** is the plain average of the two quarters.
- **Currency:** since mid-2016 the company states mainland growth in yuan, so we multiply by the change in the yuan against the Hong Kong dollar. Before that it was in Hong Kong dollars.
- **VAT:** shop sales include it and revenue does not, so the cuts of May 2018 and April 2019 lift revenue a little.

Three side versions, fixed beforehand, which cannot decide the verdict:

| Version | Miss | Won (company numbers in) |
|---|---|---|
| Corrected for half of last half's gap | 1.3% | 13 of 16 |
| Corrected for all of last half's gap | 1.5% | 15 of 16 |
| Year-ago group revenue x group shop-sales growth, nothing else | 2.3% | 12 of 16 |

## When is the sale booked?

The worry was that sales to franchisees are booked when gold is delivered to them. That was true once. From the year to March 2015 the company moved franchisees, in stages, to a scheme where it owns the stock until the shopper pays, and books its wholesale revenue only then. Its 2025 bond circular says this now covers most franchised shops. So shop sales and revenue mostly move together.

## Doubts

1. **The update nearly gives the answer to everyone.** The one-line version above misses by only 2.3%. We beat simple forecasts, but did not compare with analysts, who read the same update. This matters most for any use.
2. **Company numbers are more exact, and more may come.** In October 2024 the update itself said revenue fell "18% to 22%".
3. **Some errors cancel.** By region the average gap was 2.5% on the mainland and 3.4% elsewhere, often in opposite directions.
4. **Recent forecasts run high:** seven of the last eight halves on the calendar were too high, including each of the last four (by 0.9% to 2.9%).

**One unusual half.** Leaving out any single counted half keeps the ratio of our miss to the hardest simple forecast's between 0.10 and 0.13. Without the two halves whose revenue we partly knew beforehand (September 2025 and 2026): 12 of 14, or 10 of 14 with company numbers, but then only 4 of the last 8. With March 2024 put back: 15 of 17, or 13 of 17.

**After-the-fact checks** (`out_checks.txt`): weighting the quarters 40/60 or 60/40, or dropping the currency or VAT step, still gives 12 or 13 of 16. With 1% random error in the forecast, the 12-win bar held in 91% of trials.

## What is counted

- **Figure:** group revenue as first printed. October to March is the full year less the first half. It matches the company's own second-half column in the nine years checked.
- **Pandemic:** a half is out if it holds any month of 2020 to 2023: March 2020 to March 2024. The half to March 2024 is out because it includes October to December 2023. That goes against our usual rule, which looks only at the date a period ends; putting it back does not change the verdict.
- **September 2013 and March 2014 are not counted.** The updates then printed growth in revenue itself, so the answer was already public. Counted as losses, they would make it 12 of 18, still a caution.
- **September 2012 and March 2013 are not scored:** the quarterly updates or year-ago figures were missing.

## Timing

Every update and result has a dated notice on HKEXnews: see [updates_used.csv](updates_used.csv), [revenue.csv](revenue.csv) and [periods.csv](periods.csv).

| Half | Update | Results | Lead, days (middle value) |
|---|---|---|---|
| April to September | 8 to 22 October | 21 to 29 November | 33 to 47 (40.5) |
| October to March | 9 to 24 April | 5 to 17 June | 49 to 69 (56) |

- **Early news.** The 64 different updates and 14 alerts and other papers downloaded were searched for revenue. After 2014, three print a revenue number or range: October 2019 (flat for five months, with a loss on gold loans of around 3% of revenue), April 2020 (down 11% to 13% for eleven months) and October 2024 (down 18% to 22%). All came on the day of the update, so none shortens the lead. The profit alerts of 2013, 2015, 2016 and 2026 give none.
- **Guidance.** We searched the results papers, slides and call transcripts and found no revenue target in numbers. The five recent transcripts we read stop before questions, so an answer given there could be missed.
- **Not checked:** analysts' forecasts, papers only in Chinese, and notices whose titles did not point to sales or profit.

## Sources

- [HKEXnews](https://www.hkexnews.hk/): updates, alerts, results. Its terms forbid scripts without permission. This rests on an owner-reported permission (21 December 2026), which we have not seen. The table of growth rates is not published, though the average growth in a half can be worked out from the forecasts in `periods.csv`. The table's fingerprint is in `updates_used.csv`.
- [European Central Bank](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html): daily rates, file already in the project.
- Quartr: searched for guidance only.
- **Seen before the rules were fixed:** April to September 2026 revenue and its growth (idea list), the words "flat" for the five months to August 2019, and a general memory of yearly revenue since about 2019.
