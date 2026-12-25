# China Merchants Port: half-year ports revenue from its own monthly volumes (25 December 2026)

**Verdict: build with caution** (not yet reviewed). The frozen test passes, but only just: 15 wins of 21 where 15 are needed. Our rule holds a pass that hangs on one half at caution. Since 2024 the forecast has been no better than the best simple ones.

**Question.** China Merchants Port (0144 Hong Kong) prints containers and bulk tonnes for each terminal every month. Counting only the terminals it consolidates (those whose sales are in its own revenue), does that give half-year ports revenue before the results?

**Short answer: yes, to within about 2.6%.** The hardest simple forecast missed by 5.8%.

| Half-years | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (outside 2020 to 2023)** | **2.6%** | **5.8%** | **15 of 21** |
| Last 8 counted | 2.5% | 6.3% | 6 of 8 |
| Only halves with proven dates | 3.1% | 7.3% | 10 of 13 |
| 2012 to 2019 | 2.3% | 6.6% | 12 of 16 |
| **2024 on** | **3.4%** | **3.2%** | **3 of 5** |
| Without five halves with big purchases or sales | 1.9% | 4.3% | 12 of 16 |
| 2020 to 2023 (not counted) | 7.7% | 7.3% | 6 of 8 |
| All 29 | 4.0% | 6.2% | 21 of 29 |

- **Hardest simple forecast:** last half x the change in the headline container total. Four others missed by 5.9% to 9.0%.
- **Figure:** ports revenue of the company and its subsidiaries, first printed. Chosen over group revenue because the volumes cover ports only.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json`, committed before the revenue tables were opened. Nothing is fitted.

**For each region: last half's revenue x change in volume x change in currency. Then add up.**

- **Volume:** containers, plus bulk at 10 tonnes a container (a round assumption).
- **Counted terminals:** Shenzhen, Zhangzhou, Shantou, Colombo, Lome, Hambantota, Paranagua (Brazil), Jakarta; Shunde, Ningbo Daxie and Chiwan while consolidated. This follows the annual reports.
- **Purchases:** a new terminal counts from its first printed volume, at its region's revenue per container.

Three side versions, which cannot decide the verdict:

| Version | Miss | Won | Last 8 |
|---|---|---|---|
| Same half a year ago as the base (the original idea) | 4.0% | 12 of 21 | 4 of 8 |
| Average of the two | 3.1% | 13 of 21 | 5 of 8 |
| Volumes to May or November only | 3.0% | 15 of 21 | 6 of 8 |

## The parent's quarterly reports

China Merchants Port Group (001872 Shenzhen) consolidates this company and reports January to March and January to September well before our forecast. Two rivals use it:

| | Our miss | Parent, on last half | Parent, on year ago |
|---|---|---|---|
| Counted halves from 2019 (7) | 2.8% | 5.0% (we won 5) | 12.7% (we won 3) |
| 2024 on (5) | 3.4% | 3.4% (we won 3) | 3.2% (we won 1) |
| All from 2019 (15) | 5.4% | 4.0% (we won 6) | 8.4% (we won 5) |

By the frozen rule neither replaces the hardest rival, because the parent's 2019 figures jumped when it took in another port. In calmer years **the parent's report does about as well, and is out months earlier.** This is the main doubt.

## Other doubts

1. **On the bar.** The closest win (July to December 2015) was by 0.13 points. Had it gone the other way, the test would fail. With 1% random error in the forecast, the bar held in only 34% of trials.
2. **The bulk assumption matters.** At 15 or 20 tonnes a container it still wins 15 or 16; at 5 tonnes, 11.
3. **One big miss:** 14% too low in January to June 2018, when the Brazilian terminal joined. Overseas revenue was HK$1,748m against our 1,133m.
4. **One unusual half.** Without that half our miss is 0.38 of the rival's; without July to December 2018, when Chiwan left, 0.57; with all halves, 0.44. No single removal takes wins below 70%.

After-the-fact checks are in `out_checks.txt`. With volumes held flat the miss is 5.2%, so the volumes do add something.

## Timing

Revenue is booked as ships are worked, so volume and sales fall in the same half. Results come at the end of August and March, at noon or later; the parent's come later the same day or after.

| Half | Volumes posted | Lead, days |
|---|---|---|
| January to June (7 proven) | mid-July to 24 August | 4 to 49, middle 16 |
| July to December (6 proven) | mid-February to mid-March | 14 to 46, middle 44.5 |

- **The lead is shorter than the 45 days first thought.** The May and November files (third side version) usually give 46 to 77 days.
- **Proven dates (13 halves):** the date is in each file's address. Three files were replaced later; Internet Archive copies of the page show the first upload. See `timing.csv`.
- **Not proven (8 halves, 2012 to 2015):** the files carry only the date they moved to a new site, July 2016.
- For June 2024 and December 2025 the first files are gone. We used the replacements, posted 4 days before results.

## Sources

- [Operating data](https://www.cmport.com.hk/EN/investor/Operation.aspx?p=6): no robots file, no terms page found, only "Copyright © 2016 China Merchants Port Holdings Co.Ltd. .All Rights Reserved." Volume tables are kept local.
- [HKEXnews](https://www.hkexnews.hk/): results, annual reports, parent's reports. Owner-reported permission (21 December 2026), not seen by us. Links in `revenue.csv` and `parent.csv`.
- [European Central Bank](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) daily rates; [Internet Archive](https://web.archive.org) for upload dates.

**Seen before the rules were fixed:** January to June 2026 (without it: 14 of 20, 2.5% against 5.9%), rough yearly group revenue from memory, and HK$83m of Ningbo Daxie revenue in 2020.

**Changed before scoring:** the parent's October to December sales are not on HKEXnews from 2023 on, so one rival uses twice its third quarter (`frozen_amendment.json`).

**Not checked:** analysts' forecasts, call transcripts, papers only in Chinese, and any early sales notice the parent files only in Shenzhen.
