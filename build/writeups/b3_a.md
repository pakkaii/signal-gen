## CarMax (KMX) — used unit sales and profit per car
*Exposure: Medium. Lead: Useful (about 21 days).*

**Data to collect.** The Manheim index of US wholesale used-car prices from 1997, read by hand from the publisher's monthly release because the index page was stale. CarMax's retail used units and retail gross profit per used unit for each fiscal quarter.

**Build steps.**
1. Copy the monthly index values into a sheet and average them over each CarMax fiscal quarter.
2. Compute the change in the index within the quarter and against a year earlier.
3. Fit the change in gross profit per unit to the within-quarter index change.
4. Fit the growth in used units to the year-on-year index change.

**First one-day test.** Check whether gross profit per unit fell in the quarters when the index rose fastest.

**What would prove it wrong.** The sign of the index change matches the sign of the margin change in fewer than six quarters in ten.

**Simple forecast to beat.** Gross profit per unit equals the same quarter last year ($2,105 in the quarter to 31 Aug 2026).

---

## Auto Trader Group (AUTO) — half-year revenue and revenue per retailer
*Exposure: Weak. Lead: Useful (about 30 days).*

**Data to collect.** Monthly readings from Auto Trader's Retail Price Index (used-car advertised prices and speed of sale), copied by hand from the charts. UK new car registrations each month. The company's half-year revenue and average revenue per retailer from each results statement.

**Build steps.**
1. Read the index charts and type the monthly values into a sheet.
2. Average price growth and speed of sale over each half year.
3. Line them up against growth in revenue per retailer.
4. Add the April price rise the company announces each year as a separate column.
5. Test whether the market readings explain anything beyond the announced price rise.

**First one-day test.** Plot the last ten half-years of revenue-per-retailer growth against average used-car price growth.

**What would prove it wrong.** The announced price rise alone forecasts as well as the model with market readings.

**Simple forecast to beat.** Revenue per retailer grows at the same rate as in the previous half year.

---

## Ford Motor (F) — quarterly warranty cost
*Exposure: Weak. Lead: Useful (about 28 days).*

**Data to collect.** Owner complaints and recalls for Ford and Lincoln from the US road safety agency's downloads, by model, part and date, from 1995. Ford's warranty table from each quarterly filing: payments made and changes to the reserve for past sales.

**Build steps.**
1. Download the complaints and recalls files and keep Ford and Lincoln rows.
2. Count complaints per quarter, and vehicles covered by new recalls per quarter.
3. Divide complaints by Ford's US sales over the previous five years to remove the effect of fleet size.
4. Copy the warranty table for the last 40 quarters.
5. Fit the reserve change to recalled vehicles in the same and previous quarter.

**First one-day test.** List Ford's ten largest recalls since 2020 and check whether the reserve rose in the same quarter.

**What would prove it wrong.** Large recalls show no visible mark in the reserve change in most cases.

**Simple forecast to beat.** Warranty payments equal the average of the last four quarters and the reserve change is zero.

---

## Renault Group (RNO) — quarterly sales volumes
*Exposure: Weak. Lead: Short (about 25 days for two countries, about 5 for Europe).*

**Data to collect.** Monthly German registrations of Renault, Dacia and Alpine, opened by hand because the site refused an automated reader. Daily Dutch registrations of the same brands from the open data portal. The Europe-wide monthly table by maker. Renault's quarterly worldwide sales (497,799 in Q3 2026).

**Build steps.**
1. Copy German brand registrations by month for five years.
2. Pull Dutch registrations by brand and month.
3. Add the Europe-wide group figure when it arrives, about three weeks after month end.
4. Compute Renault's quarterly sales divided by the tracked registrations for each past quarter.
5. Forecast with tracked registrations times the average ratio of the last four quarters.

**First one-day test.** Compare year-on-year growth in German plus Dutch registrations with Renault's reported growth for the last eight quarters.

**What would prove it wrong.** The two-country growth rate has the wrong sign in three or more of eight quarters, which is possible because France is missing.

**Simple forecast to beat.** Sales equal the same quarter last year.

---

## Ferrari (RACE) — quarterly shipments by region
*Exposure: Weak. Lead: Little or none.*

**Data to collect.** Italy's monthly exports of passenger cars with the largest engines, by destination country, in units and euros, from the EU trade database. Ferrari's quarterly shipments for its four regions (3,368 in total in Q3 2026).

**Build steps.**
1. Download Italian exports for the large-engine petrol and hybrid car codes, by partner country and month.
2. Compute value per car and keep country-months where it is far above an ordinary car's price.
3. Group countries into Ferrari's four regions and sum by quarter.
4. Compare with reported shipments for each region.

**First one-day test.** Compare Italian exports to the United States with Ferrari's Americas shipments (1,050 in Q3 2026) for the last eight quarters.

**What would prove it wrong.** The export count differs from shipments by more than a fifth in most quarters, because Lamborghini and Maserati sit in the same codes.

**Simple forecast to beat.** Each region's shipments equal the same quarter last year.

Trade data runs six weeks behind, so this is an after-the-fact explanation, not a forecast.

---

## Vertu Motors (VTU) — like-for-like vehicle volumes
*Exposure: Medium. Lead: Short (about 40 days on paper, less in practice).*

**Data to collect.** Monthly UK new car registrations with the private, fleet and business split from the industry body's free headline release. Used-car price direction and speed of sale, read by hand from Auto Trader's charts. Vertu's like-for-like new and used volume changes from each interim, full-year and trading statement.

**Build steps.**
1. Copy monthly registrations by buyer type for ten years.
2. Sum them over Vertu's half years (March to August, September to February).
3. Copy Vertu's like-for-like volume changes for each period.
4. Compute the gap between Vertu and the market each period.
5. Forecast Vertu's change as market growth plus the average gap of the last four periods.

**First one-day test.** Line up private registrations growth against Vertu's like-for-like new retail growth for the last ten half-years.

**What would prove it wrong.** The gap swings widely, as in September 2026 when Vertu was flat and the market rose 13.9%.

**Simple forecast to beat.** The half-year change equals the figure in the company's own five-month trading update.

---

## ChargePoint (CHPT) — ports under management
*Exposure: Weak. Lead: Useful (about 33 days).*

**Data to collect.** The US energy department's station download, filtered to the ChargePoint network, with port counts, charger type, country and opening date. ChargePoint's ports under management each quarter, taken from the earnings call and slides (about 422,000 at 31 July 2026, more than 150,000 of them in Europe).

**Build steps.**
1. Download the full station file today and save a dated copy.
2. Repeat on the last day of each fiscal quarter.
3. Count ChargePoint ports and split fast chargers from slower ones.
4. Back-cast earlier quarters from opening dates, knowing closed stations are missing.
5. Fit the company's quarterly port additions to the change in the database count.

**First one-day test.** Compare today's database count with the company's implied North American figure and see what fraction the database captures.

**What would prove it wrong.** The database captures a small and unstable fraction of the company's count, or its quarterly change has no relation to reported additions.

**Simple forecast to beat.** Ports rise by the same number as last quarter.

---

## Lyft (LYFT) — rides and active riders
*Exposure: Medium. Lead: Useful (about 35 days).*

**Data to collect.** Weekly US and Canadian search interest for Lyft and Uber in a single query, from 2019. The Lyft app's daily rank in Apple's travel chart, logged from today because the feed keeps no history. Lyft's quarterly rides and active riders (273.5 million and 31.6 million in Q3 2026).

**Build steps.**
1. Download the two-name search series in one query and save it; values shift between downloads.
2. Average each name by quarter and compute Lyft divided by Uber.
3. Start a daily log of the app's chart rank.
4. Fit year-on-year growth in active riders to year-on-year change in search interest.
5. Add rank once four quarters of log exist.

**First one-day test.** Plot quarterly active rider growth against search interest growth since 2021.

**What would prove it wrong.** Search interest falls while riders grow at double-digit rates, as may already be true since existing riders do not search.

**Simple forecast to beat.** Rides and active riders grow at the same year-on-year rate as last quarter (10%).

---

## Safran (SAF) — LEAP engine deliveries
*Exposure: Weak. Lead: Little or none.*

**Data to collect.** Airbus's monthly orders and deliveries file and Boeing's monthly delivery table, the Boeing one opened by hand. Safran's quarterly LEAP deliveries (535 in Q3 2026 against 511 a year earlier).

**Build steps.**
1. Count 737 MAX deliveries per month and multiply by two engines.
2. Count A320neo-family deliveries per month, multiply by two, and apply an assumed LEAP share of about half.
3. Sum by quarter.
4. Compare with Safran's LEAP deliveries for the same quarter and for one and two quarters earlier.
5. Keep whichever timing gap fits best.

**First one-day test.** For the last eight quarters, find the gap at which aircraft-implied engines best track LEAP deliveries.

**What would prove it wrong.** No gap gives a stable fit, because spare engines and stock at the plane makers move too much.

**Simple forecast to beat.** LEAP deliveries equal last quarter's.

Engines ship months before the aircraft, so this is a running check, not a forecast.

---

## Kuehne+Nagel (KNIN) — air tonnes and sea containers
*Exposure: Medium. Lead: Short (about 15 days).*

**Data to collect.** The free weekly air cargo summaries sent by email after sign-up, the monthly industry cargo report, and the weekly container spot rate headline, copied by hand into a private log (the series may not be redistributed). Kuehne+Nagel's quarterly air tonnes and sea container volumes.

**Build steps.**
1. Sign up for the weekly summaries, log worldwide tonnage growth each week and fill in past quarters from the report archive.
2. Average weekly growth over each quarter.
3. Compute the gap between the company's air volume growth and the market each quarter.
4. Forecast with market growth plus the average gap of the last four quarters.
5. Log the container rate as a separate read on sea revenue per container.

**First one-day test.** Compare market and company air volume growth for the last eight quarters.

**What would prove it wrong.** The gap swings by more than the market growth itself, as when air volumes rose 10% in Q3 2026 on share gains.

**Simple forecast to beat.** Volume growth equals last quarter's year-on-year rate.

---
