# Build pathways for the 15 highest-ranked ideas

These 15 were the highest-ranked ideas in batch 1 (the first 97 ideas). Batch 2 added 45 more, so the rank numbers below are batch 1 ranks and no longer match the `rank` column in `ideas.csv`; pathways for 14 batch 2 ideas are in `pathways_batch2.md` for 113 more in `pathways_rest.md`, and for the 85 batch 3 ideas in `pathways_batch3.md`. Ranks 3 to 18 all score 21, so the order inside that group is set by the tie-break (share score, then name). Sands China, Vale and ADP score the same as ranks 3 to 15 and miss this file only on the tie-break.

Every pathway uses the same yardstick. The **simple forecast to beat** is a rule anyone could apply with no data. If your signal is not closer to the reported figure than that rule in at least 60% of past quarters, drop the idea.

---

## 1. PBF Energy (PBF) — gross refining margin per barrel

**Data to collect.** From EIA open data: daily spot prices for petrol, diesel and crude oil at New York Harbor, the US Gulf Coast and Los Angeles, plus Brent and WTI crude. From PBF's quarterly releases: margin per barrel and barrels processed for each of its four regions.

**Build steps.**
1. Get a free EIA key and download the daily price series.
2. For each region, compute the crack spread (the gap between fuel prices and crude): two barrels of petrol plus one of diesel, minus three of crude, divided by three.
3. Average each spread over each past quarter.
4. Fit a straight line from the regional spread to PBF's reported regional margin.
5. Weight the four regions by barrels processed to get one company figure.

**First one-day test.** Use the East Coast only. Compare the quarterly New York Harbor spread with PBF's East Coast margin for the last 12 quarters on one chart.

**What would prove it wrong.** The spread and the reported margin move in the same direction in fewer than 9 of 12 quarters.

**Simple forecast to beat.** Next quarter's margin equals last quarter's margin.

---

## 2. CF Industries (CF) — selling price per ton and margin

**Data to collect.** The World Bank Pink Sheet monthly urea price, the Henry Hub natural gas price from EIA open data, and CF's reported average selling price per ton for urea, UAN and ammonia.

**Build steps.**
1. Download the Pink Sheet Excel file and the gas price series.
2. Average both over each calendar quarter.
3. Fit CF's urea price to the benchmark, trying the same quarter and a one-month delay, because CF sells some tons ahead.
4. Repeat for UAN and ammonia.
5. Compute urea price minus the gas cost of making a ton (about 30 units of gas per ton of urea; confirm in CF's filings) as a margin gauge.

**First one-day test.** Plot the quarterly benchmark against CF's urea price for 20 quarters.

**What would prove it wrong.** The benchmark explains less than 70% of the quarter-to-quarter variation in CF's urea price, or the error is larger than the simple forecast's.

**Simple forecast to beat.** Next quarter's price per ton equals last quarter's.

---

## 3. Duolingo (DUOL) — daily active users

**Data to collect.** Weekly Google Trends for "Duolingo" (worldwide and the five largest countries), daily Wikipedia page views, the app's daily rank from Apple's chart feed, and Duolingo's reported daily users.

**Build steps.**
1. Export Google Trends as one query covering the whole period so values are comparable.
2. Pull page views through the free Wikimedia tool.
3. Start a daily log of chart rank now; it has no history.
4. Convert each series to year-on-year change by quarter.
5. Fit reported user growth to the search and page-view changes.

**First one-day test.** Plot quarterly search interest growth against reported user growth since listing.

**What would prove it wrong.** The two growth rates point in different directions in more than a third of quarters, or re-downloading Trends changes the answer.

**Simple forecast to beat.** User growth next quarter equals the growth rate of the last quarter.

---

## 4. EVgo (EVGO) — stalls in operation

**Data to collect.** The full station file from the Alternative Fueling Station Locator, with network name, port counts and opening date, and EVgo's reported stalls in operation and stalls added.

**Build steps.**
1. Get the free API key and download all US stations.
2. Keep rows where the network is EVgo and the charger is a fast charger.
3. Sum ports by opening date to rebuild the count at each past quarter end.
4. Compare with reported stalls and work out the usual gap (reporting lag, partner-built sites).
5. Save a dated copy of the file every week, because late entries get back-filled.

**First one-day test.** Rebuild the count for the last eight quarter ends and set it beside the reported figures.

**What would prove it wrong.** The rebuilt additions miss reported additions by more than 20% in most quarters, or the gap is unstable.

**Simple forecast to beat.** Stalls added next quarter equal the company's full-year build guidance divided across the remaining quarters.

---

## 5. Paradox Interactive (PDX) — quarterly revenue

**Data to collect.** Monthly average players for its ten largest games from Steam Charts, release dates and prices of expansions, discount history from IsThereAnyDeal, and reported quarterly revenue.

**Build steps.**
1. List the games and copy monthly average players into a sheet.
2. Sum players across games by quarter.
3. Add a column for the list-price value of expansions released in the quarter.
4. Fit revenue to players and expansion value.
5. Add the share of days on deep discount as a third input.
6. Start an hourly log with the Steam Web API for future quarters.

**First one-day test.** Plot quarterly summed players against revenue for 20 quarters.

**What would prove it wrong.** Players plus expansion value explain less than half of the variation in revenue.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

## 6. Avis Budget Group (CAR) — Americas revenue per day

**Data to collect.** The monthly consumer price index for car and truck rental from BLS (also on FRED), and Avis's reported Americas revenue per day and rental days.

**Build steps.**
1. Download the index, not seasonally adjusted.
2. Average it by calendar quarter and compute year-on-year change.
3. Compute the same change for reported revenue per day.
4. Fit one to the other.
5. Check whether the first two months of a quarter already predict the full quarter.

**First one-day test.** Plot the two year-on-year series for 20 quarters.

**What would prove it wrong.** The index change has the wrong sign against reported revenue per day in more than 5 of 20 quarters.

**Simple forecast to beat.** Year-on-year change next quarter equals the change last quarter.

---

## 7. Builders FirstSource (BLDR) — net sales

**Data to collect.** Monthly single-family housing starts from the Census release (or FRED), a lumber price series for context, and reported quarterly net sales.

**Build steps.**
1. Download monthly starts, not seasonally adjusted.
2. Sum by quarter, then also build a version shifted one month earlier, because materials ship after the start.
3. Fit year-on-year sales growth to year-on-year starts growth.
4. Add lumber price change as a second input.
5. Remove quarters with large acquisitions.

**First one-day test.** Plot starts growth against sales growth for 24 quarters.

**What would prove it wrong.** Once lumber prices are included, starts add nothing to the fit.

**Simple forecast to beat.** The midpoint of the company's own sales guidance.

---

## 8. CEZ (CEZ) — generation by source

**Data to collect.** Hourly Czech generation by fuel from the ENTSO-E Transparency Platform, reactor status from IAEA PRIS, and CEZ's reported nuclear and coal generation.

**Build steps.**
1. Request the free ENTSO-E token by email.
2. Download Czech generation by fuel type.
3. Sum nuclear and lignite by quarter.
4. Compare nuclear with CEZ's reported nuclear output, which should match almost exactly.
5. Work out CEZ's usual share of national lignite output.

**First one-day test.** Use the Energy-Charts website to read Czech nuclear output for the last four quarters and compare with CEZ's reports.

**What would prove it wrong.** National nuclear output differs from CEZ's reported nuclear generation by more than 3%.

**Simple forecast to beat.** Generation equals the same quarter last year.

---

## 9. Cameco (CCJ) — average realized uranium price

**Data to collect.** Month-end spot and long-term uranium prices from Cameco's own price page, and its reported realized price each quarter.

**Build steps.**
1. Copy both price histories into a sheet.
2. Build quarterly averages and averages over the previous four and eight quarters.
3. Fit the realized price to a blend of current spot, older spot and the long-term price.
4. Compare with the price-sensitivity table in Cameco's annual report.

**First one-day test.** Fit the blend on 2015 to 2022 and check it on 2023 onward.

**What would prove it wrong.** The fitted blend is no closer than Cameco's own published sensitivity table.

**Simple forecast to beat.** Realized price equals last quarter's.

---

## 10. Cinemark (CNK) — admissions revenue

**Data to collect.** Daily North American box office totals from Box Office Mojo, checked against The Numbers, and Cinemark's reported US admissions revenue and attendance.

**Build steps.**
1. Copy daily totals by hand each week; do not scrape.
2. Sum by calendar quarter.
3. Divide Cinemark's US admissions revenue by the industry total to get its share each quarter.
4. Forecast with the industry total times the average share of the last four quarters.

**First one-day test.** Use the sites' quarterly totals for 12 quarters and compute the share series.

**What would prove it wrong.** Cinemark's share swings by more than a tenth of its own level from quarter to quarter.

**Simple forecast to beat.** Admissions revenue equals the same quarter last year.

---

## 11. D.R. Horton (DHI) — net sales orders

**Data to collect.** Weekly pending sales and share of listings with price cuts from Redfin for its main metro areas, Lennar's quarterly new orders through EdgarTools, and D.R. Horton's reported orders.

**Build steps.**
1. Download Redfin's weekly metro file.
2. Pick the 20 metros in D.R. Horton's largest states.
3. Average pending sales growth over its fiscal quarter.
4. Pull Lennar's order growth for the quarter ending a month earlier.
5. Fit D.R. Horton's order growth to both.

**First one-day test.** Plot Lennar's order growth against D.R. Horton's next reported order growth for 20 quarters.

**What would prove it wrong.** Neither input beats Lennar's number alone; then the housing data is not adding anything.

**Simple forecast to beat.** Order growth equals Lennar's latest order growth.

---

## 12. Landstar (LSTR) — truck revenue per load

**Data to collect.** Weekly van and flatbed spot rates from DAT Trendlines (log by hand), the monthly Cass shipments index, and Landstar's reported revenue per load and loads.

**Build steps.**
1. Start the weekly rate log today; read back what the on-page chart shows.
2. Average rates by Landstar's 13-week quarters.
3. Fit the change in revenue per load to the change in spot rates.
4. Fit load count change to the Cass index.
5. Before each forecast, check for a mid-quarter update from the company.

**First one-day test.** Use Cass alone: plot shipments growth against Landstar's load growth for 24 quarters.

**What would prove it wrong.** Spot-rate changes get the direction of revenue per load wrong in more than a quarter of cases.

**Simple forecast to beat.** The midpoint of Landstar's own guidance.

---

## 13. Murphy USA (MUSA) — retail fuel margin

**Data to collect.** Weekly US retail petrol price and daily Gulf Coast wholesale petrol price from EIA open data, and Murphy's reported retail fuel margin in cents per gallon.

**Build steps.**
1. Download both series.
2. Compute retail minus wholesale minus a fixed tax allowance, weekly.
3. Average by quarter.
4. Fit the reported margin to the spread and to the change in wholesale price over the quarter.

**First one-day test.** Plot the quarterly spread against the reported margin for 20 quarters.

**What would prove it wrong.** The spread explains less than half of the variation in reported margin.

**Simple forecast to beat.** Margin equals the average of the last four quarters.

---

## 14. Okuma (6103) — orders received

**Data to collect.** Monthly Japanese machine tool orders from the JMTBA site and Okuma's reported quarterly orders.

**Build steps.**
1. Copy monthly industry orders into a sheet.
2. Sum by Okuma's quarters (fiscal year ends in March).
3. Compute Okuma's share of the industry total each quarter.
4. Forecast with the industry total times the recent average share.

**First one-day test.** Compute the share series for 16 quarters and see how steady it is.

**What would prove it wrong.** Okuma's share moves by more than a tenth of its level between quarters.

**Simple forecast to beat.** Orders equal last quarter's.

---

## 15. Robert Half (RHI) — contract talent solutions revenue

**Data to collect.** The Indeed Hiring Lab daily US postings index by sector from GitHub, and Robert Half's reported contract revenue.

**Build steps.**
1. Download the sector file.
2. Keep accounting, administrative support and software roles.
3. Average by quarter and compute year-on-year change.
4. Fit revenue growth to postings growth, trying the same quarter and one quarter earlier.

**First one-day test.** Plot accounting postings growth against contract revenue growth since 2021.

**What would prove it wrong.** Postings growth leads revenue growth no better than revenue growth predicts itself.

**Simple forecast to beat.** The midpoint of the company's revenue guidance.

---

## What would most people miss here that an expert would not?

1. **The number to beat is what investors already expect, not last year's figure.** Many of these companies publish guidance, and analysts publish forecasts built on the same free data. A signal that correctly says "margins rose" earns nothing if everyone already knew. It matters because an accurate forecast can still be worthless; test each signal against guidance or analyst forecasts where they exist, and only fall back to the simple rule where they do not.

2. **A market-wide signal measures the market, and the company's share of it moves.** Box office, casino revenue, rig counts, port calls and export totals all describe an industry. Cinemark, Sands China, Helmerich & Payne or Westports then take a share that shifts by a few percent a quarter, which is often as large as the change you are trying to predict. It matters because the share is where most of the forecast error sits; track it as its own series and distrust any idea where it is unstable.

3. **Most of these sources reach price or volume, and profit depends on the part you cannot see.** A utility sells output ahead at fixed prices, a miner's contracts cap what it realises, and a retailer's costs move separately. It matters because the share price reacts to profit; choose ideas where the figure you can reach is the one that surprises investors, such as refining margin or realised price, and treat pure volume signals as a first step only.
