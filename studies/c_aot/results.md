# Airports of Thailand: charge revenue from its own passenger counts (26 December 2026)

**Verdict: build with caution.** The forecast missed by 2.4% on average over 35 quarters. The hardest simple rival missed by 3.1%. Ours was closer in 22 of 35 (63%), under the 70% needed for "worth building", and in only 4 of the last 8.

**A side version did much better: 1.1%, closer in 29 of 35.** It was written down before scoring but was not the chosen formula, so it cannot decide. It is now under forward test.

This forecasts a reported figure. It is not investment advice.

## What was tested

- **The figure:** the **passenger service charge**, a fixed legal fee each departing passenger pays inside the ticket price. It was 43% of sales in the year to September 2026.
- **The signal:** the company's own passenger counts for its six airports, international and domestic apart.
- **The legal charge:**

| From | International | Domestic |
|---|---|---|
| 1 February 2007 | 700 baht | 100 baht |
| 1 April 2024 | 730 baht | 130 baht |
| 20 June 2026 | 1,120 baht | 130 baht |

- **The formula, fixed beforehand:** half of all passengers x the charge in force each day, times last quarter's ratio of booked to computed revenue. Nothing is fitted.
- **Counted quarters:** those ending outside 2020 to 2023, from December 2013 to September 2026.

## Scores

| | All 35 | To 2019 (24) | From 2024 (11) | Last 8 |
|---|---|---|---|---|
| **Our formula** | **2.40%** | 2.21% | 2.82% | 2.89% |
| Last quarter x total passengers x change in charge (hardest rival) | 3.05% | 2.86% | 3.48% | 3.39% |
| Year ago x total passengers x change in charge | 3.19% | 2.77% | 4.11% | 2.49% |
| Halfway between year ago and last quarter, each x total passengers | 3.67% | 2.13% | 7.06% | 6.70% |
| Last quarter x total passengers | 3.73% | 2.86% | 5.65% | 6.04% |
| Year ago x total passengers | 4.90% | 2.77% | 9.53% | 8.45% |
| Year ago x latest growth | 7.10% | 6.48% | 8.45% | 9.31% |
| Last quarter | 10.78% | 9.05% | 14.56% | 16.84% |
| Year ago | 11.15% | 9.64% | 14.45% | 10.40% |
| *Side version: same signal on the year-ago quarter* | *1.09%* | *0.98%* | *1.34%* | *1.39%* |

Ours was closer than the hardest rival in 16 of 24 quarters to 2019 and 6 of 11 from 2024. The other four rivals also missed by more; see `out_first.txt`.

## What the split and the charge add

- **Plain total passengers:** 3.73%.
- **With the split** into international and domestic: 3.11%.
- **With the charge step as well:** 2.40%.

Each part adds about 0.6 to 0.7 points. The charge matters only in the few quarters a step touches; the split helps in most. On the year-ago quarter the split is worth more: 3.19% without it, 1.09% with it.

## Why the main formula is only fair

**It has a seasonal error I should have foreseen.** It read 4 to 5% low in every counted January to March quarter, and about 2.5% high on average in July to September.

The published counts add arrivals and departures, but only departures pay. More people leave than arrive in January to March. Comparing with the same quarter a year ago removes this, which is why the side version wins.

**Counting departures directly is better still.** The company's yearly workbooks show departing passengers. With them the miss is 1.06% over 31 quarters, and at most 0.14% in the last four it covers. But the workbooks come out each October, so for three quarters in four they were not in print in time.

## Other side version

A new charge applies only to tickets issued from its first day. Assuming travellers book 30 days ahead on average (my guess, not a published fact), the miss is 2.27%. It was within about 1% in both 2026 quarters with the new charge.

## The company's own forecasts

Only two were found, both from February 2026, covering three quarters:

- **Yearly passenger forecast (125.95 million):** three readings missed by 3.5%, 6.9% and 12.3%. Ours missed by 3.8% on those quarters.
- **"About 10 billion baht a year" extra from the new charge:** added to the year-ago figure, it missed by 1.5% and beat ours in all three. Put in place of the hardest rival, ours is closer in 20 of 35, with 2.40% against 2.84%. Still caution.

Forecasts given only to the press for 2024 and 2025 were not collected.

## Lead

The count came out 14 to 39 days before the results, 23 in the middle. Dates come from the file names, checked against the server's own dates, and from the company's list of exchange notices (`pax.csv`, `psc.csv`).

**From October 2025 the company shows traffic only on a dashboard.** For those four quarters I took the counts from later presentations and assumed the 25th of the next month. On 26 December 2026 the dashboard was marked November, which fits. Without those four the verdict is the same (2.34% against 2.99%).

## Checks

- **Leaving out any one quarter:** caution every time.
- **Leaving out a whole year:** skip without 2014 or without 2024, otherwise caution. So the verdict is not firm.
- **To 2019 alone:** skip. Halfway between year ago and last quarter was slightly better (2.13%).
- **1% random error in every count:** caution in 246 of 300 tries, skip in 29.
- **January to March 2019 is not counted.** The file on the site is a third version, saved two days after the results. With it: 2.47% against 3.16%, closer in 19 of 36, still caution.

## Next forecast: October to December 2026

It needs December's passengers, due about 25 January 2027. Results are expected on 12 February. Run `forecast_live.py` with the two counts. What-if cases, in million baht:

| Passengers | Main formula | Side version, year-ago |
|---|---|---|
| Same as a year ago | 10,254 | 10,391 |
| Down as in July to September | 10,037 | 10,171 |

A year ago the figure was 7,026. `forward_test.json` fixes how the side version will be judged: at least 3 of 4 fresh quarters.

**To improve it:** see whether the dashboard shows departing passengers by month. If it does, the best version becomes usable in time.

## Sources and terms

- **Company investor pages** (investor.airportthai.co.th, aot.listedcompany.com): robots files bar only named bots. The only terms found are a cookie policy.
- **www.airportthai.co.th:** the footer says information is "published for public dissemination". The only terms of use found cover its phone app.
- **Charge dates:** the company's presentations. The ticket rule: the Tourism Authority's newsroom.
- **The 10 billion estimate:** The Nation, quoting the company. No terms page found, only a privacy policy.
- **Quartr:** the 2023 and 2026 results dates, and a search for company forecasts.
- **Refused:** the Civil Aviation Authority (www.caat.or.th) answered 403 to the first request, so its notices were not read. The Thai regulator's filing site was not used.

## Order and slips

- Rules (c7ecf9c), inputs (edc16af), first score (902004a, `out_first.txt` unchanged). Files with quarterly revenue were opened before the rules, with digits masked.
- **Seen beforehand:** only the yearly charge revenue for the year to September 2026.
- **Slip 1:** one guessed file name on the company's file host (404).
- **Slip 2:** several requests to one host were queued in one command. None was refused, except the single one to the aviation authority.
- **Versions tried:** one main, three side versions, two steps of the breakdown.
