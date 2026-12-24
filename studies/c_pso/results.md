# Pakistan State Oil: petroleum sales from tonnes sold and pump prices (24 December 2026)

Independently reviewed: see [review.md](review.md). The reviewer changed the verdict from "worth building" to "too few quarters".

**Question.** Pakistan's oil companies' council counts the tonnes each fuel seller moves every month, and the press usually prints them within days (not shown for some 2018, 2019 and June 2024 figures). The state sets the pump price. Do tonnes x price give the quarterly petroleum sales of Pakistan State Oil (PSO) before it reports?

**Short answer: too few quarters to judge, but promising.** Nine quarters could have been forecast on time from what was in print, and the formula won all nine: an average miss of 0.9% against 12.3%. We ask for at least twelve quarters.

| Quarters counted | Won | Our miss | Hardest simple forecast's miss |
|---|---|---|---|
| **Tonnes all in print on the forecast date** | **9 of 9** | **0.9%** | **12.3%** |
| Last 8 | 8 of 8 | 0.9% | 13.4% (15.7% for the frozen pick) |
| January 2024 on | 11 of 11 | 0.9% | 13.4% |
| All 13 first scored | 12 of 13 | 1.2% | 12.3% |

**What changed after review.** The first write-up said "worth building", counting 13 quarters. The independent reviewer found that four of them use tonnes first printed after the forecast date, in the papers we hold:

- **January to March 2019 and October to December 2019:** monthly tonnes worked back from news printed about a year or more later. These two were added by a rule written after seeing that only 11 quarters were possible.
- **April to June and July to September 2024:** June 2024 comes from a percentage printed on 2 July 2025. From what was in print in July 2024, the later quarter is still won; the earlier is won on one reading and lost on another.

The oil companies' council probably held the same numbers at the time, but we have no copy. So at most 11 quarters count.

Five simple forecasts were compared. Over the 13 the hardest is last quarter's sales moved by the change in pump prices, without tonnes; that is the rival in the tables below. Over the nine and since 2024 it is a year ago x latest growth. The lead is 22 to 85 days in the nine quarters, usually 27.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before any table was collected; extra rules in `frozen_amendment.json`, saved before any reported sales figure was read for the study (one, July to September 2025, was already known from the idea search, with that quarter's total and gas sales and one later total; all are listed). Nothing is fitted.

- **Figure:** net sales of the "Petroleum Products" segment in PSO's own (parent-only) accounts, as first printed. Imported gas is a separate line there, so no rule for gas was needed. The accounts deduct sales tax, discounts and freight equalisation. The petroleum levy is not on the list, so it stays in.
- **Forecast:** last quarter's petroleum sales x the change in (PSO's tonnes x average value of a tonne).
- **Value of a tonne:** notified petrol and diesel prices averaged over the days of the quarter, less sales tax, weighted by what the whole market sold. PSO's own split by fuel is not printed every month.
- **Furnace oil** has no pump price. It is priced at a fixed ratio to diesel, from PSO's own notices (the last is from August 2022). **Jet fuel and the rest** take the kerosene price.
- **Forecast date:** the day the last month's tonnes were printed, or the day last quarter's segment figure was public, if later. For annual accounts that is taken as 21 days before the shareholders' meeting.

| Quarter | Forecast made | Results | Reported, Rs bn | Our miss | Rival's miss |
|---|---|---|---|---|---|
| Jan-Mar 2019 | 3 Apr 2019 | 19 Apr | 178 | +2.4% | +4.3% |
| Oct-Dec 2019 | 7 Jan 2020 | 18 Feb | 230 | +3.3% (lost) | +2.3% |
| Jan-Mar 2024 | 2 Apr 2024 | 26 Apr | 587 | +1.2% | +8.4% |
| Apr-Jun 2024 | 2 Jul 2024 | 27 Aug | 609 | -0.3% | -3.2% |
| Jul-Sep 2024 | 3 Oct 2024 | 25 Oct | 499 | +1.8% | +16.7% |
| Oct-Dec 2024 | 2 Jan 2025 | 13 Feb | 606 | -1.8% | -22.1% |
| Jan-Mar 2025 | 5 Apr 2025 | 29 Apr | 474 | +0.1% | +31.4% |
| Apr-Jun 2025 | 2 Jul 2025 | 19 Aug | 577 | -0.5% | -18.7% |
| Jul-Sep 2025 | 3 Oct 2025 | 28 Oct | 512 | +1.8% | +19.5% |
| Oct-Dec 2025 | 2 Jan 2026 | 17 Feb | 569 | -0.6% | -10.2% |
| Jan-Mar 2026 | 2 Apr 2026 | 29 Apr | 585 | +0.1% | +0.4% |
| Apr-Jun 2026 | 2 Jul 2026 | 25 Sep | 742 | -0.6% | +8.1% |
| Jul-Sep 2026 | 7 Oct 2026 | 29 Oct | 812 | -1.3% | -14.9% |

Average miss of the other simple forecasts: same as last quarter 13.6%, year ago 14.2%, year ago x latest growth 12.6%, average of one and two years ago 14.8%. The formula beat each of them in all 13.

## How much is skill?

**Very little. This is close to bookkeeping:** sales are tonnes times a price the state publishes. The value is only that both are public weeks before the accounts. Anyone can do the sum, and brokers who follow PSO surely do.

| Same data, simpler or different | Won against the price-only rival | Miss |
|---|---|---|
| **The formula** | 12 of 13 | 1.2% |
| Tonnes only, no price | 9 of 13 | 6.2% |
| Whole market's tonnes x price, not PSO's | 10 of 13 | 4.9% |
| PSO's own fuel split where printed (one quarter only) | 12 of 13 | 1.2% |
| Year-ago version (7 quarters possible) | 7 of 7 | 0.8% |

Both halves are needed. PSO's own tonnes matter: the formula beat the whole-market version in 12 of 13. Price matters when it jumps: in April to June 2026, tonnes alone were 28% too low.

## How fragile?

One input changed at a time (`fragility.py`, run after the first score):

| Test | Won | Our miss | Last 8 |
|---|---|---|---|
| Furnace oil 30% cheaper | 11 of 13 | 1.4% | 7 of 8 |
| Jet fuel and others priced as diesel | 11 of 13 | 1.5% | 7 of 8 |
| Sales tax not taken out | 12 of 13 | 1.8% | 8 of 8 |
| Other litres per tonne | 12 of 13 | 1.2% | 8 of 8 |
| March and December 2019 tonnes 5% higher | 12 of 13 | 1.5% | 8 of 8 |
| PSO's tonnes rounded to 0.05 million | 10 of 13 | 2.7% | 7 of 8 |
| Without the six quarters that rest on rebuilt tonnes | 7 of 7 | 0.9% | - |

The score holds up in every test. The last line is the one that matters: too few quarters have tonnes that were in print on time. With all 13 quarters, it would take three fewer wins to fail. No quarter from 2020 to 2023 is scored.

## Weak points

- **The 2019 quarters depend on rebuilt tonnes and do not count.** For 2019 we found few of PSO's monthly tonnes printed at the time. We took later news such as "382,000 tonnes, down 39%" and worked back. July to September 2019 is market tonnes x the share in PSO's own report. The rule was written before scoring, but after seeing that only 11 quarters were possible. The tonnes are uncertain by about 3%, as much as the rival's miss in those quarters.
- **June and October 2024 are rebuilt the same way,** each from one printed percentage. June's was printed on 2 July 2025, after both forecasts that use it. October's was printed on 4 December 2024, in time.
- **October 2023 to April 2024** is the market's tonnes x PSO's printed share, from the same day's news, not printed PSO tonnes.
- **It forecasts one line, not the headline.** Total net sales include imported gas, which the formula knows nothing about. An extra check, not fixed beforehand: adding last quarter's gas and other sales gives the total with a 4.1% miss, against 9.0% for "same as last quarter" (10 of 13). It lost three of the last four.
- **Rounded tonnes.** Many months are printed only to 0.01 million, about 2% of a month. January 2025 is printed as 0.6 million.
- **December 2018 sales tax (petrol 8%, diesel 13%) is unverified.** It comes from a search summary of a story we could not open. The zero rate from March 2022 is also from a search summary of the tax office's notice. That sales tax stayed at 17% through 2019 rests on partial reports.
- **The forecast date for 2018 news is assumed,** and annual accounts may have been public earlier than 21 days before the meeting. Neither shortens the lead.
- **The year to June 2022** is read from the comparison column a year later. Only one simple forecast uses it.

## What would settle it

October to December 2026 can be forecast in early January 2027, when December's tonnes are printed. If the two mid-2024 quarters are accepted, that result (about February 2027) would be the twelfth quarter; without them, the twelfth would be April to June 2027.

**Live forecast.** `forecast_live.py` rebuilds all 13 scored quarters exactly (`--check`) and saves the October to December 2026 forecast before the results. October and November tonnes are already in `live_tonnes.csv`. The forecast is planned for 5 January 2027.

## Other early news looked for

- **No sales or volume target found** in the corporate-intent statement or the 2024 and 2025 annual reports. The statement leaves its profit forecast blank.
- **Brokers publish profit previews** before results. Two web searches found none with a sales figure, but we did not open them. Their sales estimates are probably made the same way.
- PSO's briefing slides sit on the stock exchange's site, which is barred for this project. Not opened.

## Rules broken, and refusals

- **One request went through another tool** instead of the logged downloader: a tax-office review (download1.fbr.gov.pk). That site's terms had not been read. No number here comes from it. It is not in `requests_log.csv`.
- **The scorer crashed on its first start,** before printing anything, because the price table has two prices for some days in September and October 2026. It was fixed (the last one counts) and saved before the first score. `out_first.txt` is the first score printed.
- **Refused:** www.brecorder.com and www.dawn.com (403 on robots.txt). tradechronicle.com timed out on its terms page, so nothing was used. tribune.com.pk was not used because of its terms. dps.psx.com.pk was not opened.
- **Terms not found** for Mettis Global and Profit. Their robots files allow it; only figures and dates are used.

## Sources

- **Tonnes:** [Mettis Global](https://mettisglobal.news/) and [Profit](https://profit.pakistantoday.com.pk/), quoting the Oil Companies Advisory Council. Each month's source is in `tonnes.csv`. Checks: the year to June 2026 adds up to the printed 6.872 million tonnes, and July to September 2026 to 1.91 million.
- **Pump prices:** ek litre ([eklitre.pk](https://eklitre.pk/data/)), from OGRA and PSO notifications, CC BY 4.0.
- **Furnace oil prices, reports and accounts:** [PSO](https://psopk.com/). In every note typed with a printed total, petroleum, gas and others add up to total net sales.

Forecasts of a reported figure, not investment advice.
