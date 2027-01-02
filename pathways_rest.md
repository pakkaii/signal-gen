# Build pathways for 113 batch 1 and batch 2 ideas

Every idea in `ideas.csv` now has a pathway: the batch 1 top 15 are in `pathways.md`, 14 batch 2 ideas are in `pathways_batch2.md`, the 85 batch 3 ideas are in `pathways_batch3.md`, and the other 113 are here, in `ideas.csv` rank order (the number before each heading is the current rank).

How these were written:
- Company facts, figures and dates in each section come only from that idea's row in `ideas.csv`. Nothing new was looked up.
- The thresholds under "What would prove it wrong" (for example "more than a third of quarters") are method choices, not facts. Tighten or loosen them as you learn.
- The yardstick is unchanged: drop an idea if it is not closer than the simple forecast in at least 60% of past periods.

## Where the test is thin

These ideas have a pathway, but the first test is weaker than the others for the reason given.

- **No history yet; the test needs your own log first:** Chipotle, Formosa Petrochemical, China Steel, Nebius, CapitaLand, Fortescue, PLS.
- **Archive depth of the store-list project not confirmed:** Cava, Dino Polska, Dutch Bros, 3i Group.
- **Under about six periods to test on:** Applied Digital, Galaxy Digital, CoreWeave, Airbnb, Cirrus, Textron, Roblox.
- **The company does not report the exact figure the signal reaches:** Nexon, Equinor, Boeing, TUI, Vail Resorts.
- **A detail the build depends on is not in the row and must be looked up first:** Nvidia (which Taiwan suppliers), Nike (which factories), Suzano (which states), Compass (which metros), Booking (which countries), Sao Martinho (mill locations), Sigma Lithium (customs product code), Klaviyo (tracking-code text), Jet2, Ryanair, easyJet (seats per aircraft), Cal-Maine and Suburban Propane (which exact series), Maximus and GEO Group (posting delay of the spending database).

---

## 51. Sigma Lithium (SGML) — tonnes of concentrate sold
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** Monthly export tonnes of lithium ore concentrate (crushed ore sold to refiners) from Minas Gerais state through the port of Vitoria, from Comex Stat (Brazil), and Sigma's tonnes of concentrate sold each quarter since the mine began shipping.

**Build steps.**
1. In Comex Stat (Brazil), find the product code for lithium ore concentrate and check it against a month where Sigma's shipments are known.
2. Download monthly tonnes filtered to that code, Minas Gerais and the port of Vitoria.
3. Sum by calendar quarter.
4. Divide Sigma's reported tonnes by the customs tonnes each quarter.
5. Forecast with customs tonnes times the average of that ratio.
6. Flag Q3 2026, when the mine stood idle under a regulatory suspension.

**First one-day test.** Pull four quarters of customs tonnes and set them beside Sigma's reported sales.

**What would prove it wrong.** Customs tonnes differ from reported sales by more than a fifth in most of the roughly 13 quarters.

**Simple forecast to beat.** Tonnes sold equal last quarter's.

---

## 59. Carvana (CVNA) — retail units sold
*Exposure: Strong. Lead: Useful (about 28 days).*

**Data to collect.** Search interest in 'Carvana' from Google Trends, the daily popularity rank of Carvana's website from the Tranco list, monthly visits from Similarweb, and Carvana's retail units sold each quarter.

**Build steps.**
1. Download the Google Trends series for 'Carvana' and average it by quarter.
2. Download dated Tranco list files from 2018, record the rank of Carvana's website in each, and average by quarter.
3. Start a log now for Similarweb: its free view shows three months only, so copy the visit figure by hand once a month. Do not scrape it.
4. Compute each series against the same quarter a year earlier.
5. Fit year-on-year growth in retail units on the search and rank changes over about 34 quarters.

**First one-day test.** Chart quarterly search interest against retail units sold since 2018 and see whether the turns line up.

**What would prove it wrong.** The year-on-year search change gets the direction of unit growth right in fewer than 60% of quarters.

**Simple forecast to beat.** Retail units equal last quarter's.

---

## 60. Hims & Hers Health (HIMS) — subscribers and revenue
*Exposure: Strong. Lead: Useful (about 40 days).*

**Data to collect.** Search interest in the brand and its main treatments from Google Trends, daily views of the company's page from Wikipedia Pageviews Analysis, the site's daily popularity rank from the Tranco list, and the company's subscribers and revenue each quarter.

**Build steps.**
1. Download each series and average it over every calendar quarter.
2. Turn each average into a change from the prior quarter.
3. Compute the change in subscribers each quarter from the reported totals.
4. Fit subscriber change to the three signal changes.
5. Mark quarters with heavy news about weight-loss drug rules, which lifts searches without lifting demand.

**First one-day test.** Chart quarterly brand search interest alone against subscriber change for the last eight quarters.

**What would prove it wrong.** Over the roughly 20 testable quarters, a rise or fall in search interest matches a rise or fall in subscriber additions in fewer than six quarters out of ten.

**Simple forecast to beat.** Subscribers grow by the same number as last quarter.

---

## 67. Sands China (1928) — quarterly net revenues
*Exposure: Strong. Lead: Short (about 20 days).*

**Data to collect.** Monthly Macau gross gaming revenue (casino winnings before costs) from Macau monthly gaming statistics, back to 2010, and Sands China's quarterly total net revenues in US dollars.

**Build steps.**
1. Copy the monthly table from 2010 into a sheet.
2. Sum the three months of each calendar quarter.
3. Divide Sands China's net revenues by the market total to get its share each quarter.
4. Forecast with the market total times the average share of the last four quarters.
5. Mark 2020 to 2022 as distorted by border closures and leave them out of the scoring.

**First one-day test.** Compute the share series for the last 12 quarters and see how far it moves from one quarter to the next.

**What would prove it wrong.** The share moves by more than a tenth of its own level in most quarters, because play shifts between the six operators or high-roller luck swings the result.

**Simple forecast to beat.** Net revenues equal last quarter's.

---

## 73. Recruit Holdings (6098) — HR Technology segment revenue
*Exposure: Medium. Lead: Useful (about 40 days).*

**Data to collect.** The daily index of US job postings on Indeed from Indeed Hiring Lab data, and Recruit's quarterly HR Technology segment revenue (the Indeed and Glassdoor job sites).

**Build steps.**
1. Download the US postings file from Indeed Hiring Lab data; the files are also on GitHub.
2. Average the daily index by quarter, from 2020.
3. Compute the change against the prior quarter and the prior year.
4. Divide segment revenue by the index to get revenue per posting, and track its trend, because Indeed has been raising prices.
5. Forecast revenue as the new quarter's index times the trend in revenue per posting.

**First one-day test.** Plot year-on-year change in the postings index against year-on-year change in segment revenue for about 26 quarters.

**What would prove it wrong.** Revenue per posting moves so much that the forecast beats the simple one in fewer than 60% of quarters.

**Simple forecast to beat.** Segment revenue equals last quarter's.

---

## 76. Wyndham Hotels (WH) — US RevPAR
*Exposure: Medium. Lead: Short (about 8 days).*

**Data to collect.** The monthly consumer price index for hotel and motel stays from BLS data (also charted on FRED), the national pump price from AAA gas prices, monthly road traffic from FHWA Traffic Volume Trends, and Wyndham's US RevPAR (revenue per available room) each quarter.

**Build steps.**
1. Download the hotel and motel price index and average it by quarter.
2. Compute the change against the same quarter a year earlier.
3. Copy the pump price from AAA gas prices into a sheet each week.
4. Add road traffic for the months available; it runs two months behind.
5. Fit year-on-year RevPAR growth on the index change over about 33 quarters, then test whether pump prices and traffic improve the fit.

**First one-day test.** Chart the index change against RevPAR growth for the last 12 quarters.

**What would prove it wrong.** The index change explains less than a third of the variation in RevPAR growth.

**Simple forecast to beat.** RevPAR equals the same quarter last year.

---

## 96. NIO (NIO) — monthly vehicle deliveries
*Exposure: Strong. Lead: Little or none (about 1 day).*

**Data to collect.** Weekly Chinese insurance registrations (a car must be insured before it is driven away) of NIO-group cars from CnEVPost, and NIO's monthly deliveries.

**Build steps.**
1. Copy by hand the weekly registration figure from CnEVPost each week into a sheet.
2. Split weeks that straddle two months by days.
3. Add the weeks up through the month.
4. Divide reported deliveries by the registration sum for each past month.
5. During a month, project the total from registrations so far, the days elapsed and that ratio.

**First one-day test.** Add up the October 2026 weeks and compare with the 34,246 the company reported. The use is a running check during the month, not a forecast, because the company reports the next morning.

**What would prove it wrong.** The summed registrations miss reported deliveries by more than a tenth in most of the last 12 months.

**Simple forecast to beat.** Deliveries equal last month's.

---

## 99. Suburban Propane (SPH) — retail propane gallons sold
*Exposure: Strong. Lead: Long (about 40 to 47 days).*

**Data to collect.** Daily temperatures across the eastern and western US from Copernicus Climate Data Store (with Open-Meteo for a quick trial), propane prices from EIA open data, and the company's retail gallons sold each quarter.

**Build steps.**
1. Open a free Copernicus Climate Data Store account and request daily temperatures; requests queue, so start early.
2. Turn temperatures into heating degree days (a count of how cold it was, the standard measure of heating need) for each region and fiscal quarter.
3. Guess regional weights, since the customer map is not public, and combine into one number.
4. Fit gallons sold to that number, with the propane price as a second input.
5. Use Open-Meteo only for testing; it is free for non-commercial use only.

**First one-day test.** Plot heating degree days against gallons sold for the last ten winter quarters.

**What would prove it wrong.** Weather explains less than half the variation in winter-quarter gallons.

**Simple forecast to beat.** Gallons equal the same quarter last year.

---

## 103. ZIM (ZIM) — average freight rate per TEU and revenue
*Exposure: Strong. Lead: Long (about 49 days).*

**Data to collect.** Weekly headline spot rates (prices for immediate shipment) from Freightos Baltic Index and Drewry World Container Index, ship fuel prices from Ship & Bunker prices, and ZIM's average freight rate per TEU (a 20-foot container) and revenue each quarter.

**Build steps.**
1. Start a log now: each week, copy by hand the headline figure of both indices into a private sheet. Both restrict storing and republishing, so do not scrape or share it.
2. Read back about 12 quarters by hand from the on-page charts.
3. Average by quarter, and again a few weeks earlier for the lag.
4. Fit ZIM's rate per TEU on the index average.
5. Multiply by last quarter's boxes carried for revenue; log fuel prices as a cost check.

**First one-day test.** Compare index and ZIM rate changes for four quarters.

**What would prove it wrong.** The index gets the direction of ZIM's rate change wrong in more than three of the 12 quarters.

**Simple forecast to beat.** Rate per TEU equals last quarter's.

---

## 104. Compass (COMP) — quarterly total transactions
*Exposure: Strong. Lead: Short (about 15 to 20 days).*

**Data to collect.** Homes sold by metro area (a city and its suburbs) from Redfin Data Center, the matching sales counts from Zillow Research data as a second reading, and Compass's quarterly total transactions.

**Build steps.**
1. List the metro areas where Compass is strongest, from its own reports.
2. Download homes sold for those metros from Redfin Data Center and sum by quarter.
3. Do the same with Zillow Research data and average the two year-on-year changes.
4. Type in Compass's transactions per quarter.
5. Mark 9 January 2026, when the Anywhere merger closed, and fit the quarters before and after it separately.
6. Forecast with last year's transactions times the market change.

**First one-day test.** On pre-merger quarters only, compare the market's year-on-year change with Compass's.

**What would prove it wrong.** The gap between Compass's change and the market's change varies by more than 10 percentage points from quarter to quarter.

**Simple forecast to beat.** Transactions equal the same quarter last year (for 2026, last quarter's, because of the merger).

---

## 107. Komatsu (6301) — equipment segment sales
*Exposure: Strong. Lead: Short (about 9 days).*

**Data to collect.** Average monthly working hours of Komatsu machines by region from Komatsu demand, orders and KOMTRAX, and quarterly sales of the construction, mining and utility equipment segment, parts and service in particular.

**Build steps.**
1. Copy the monthly hours by region into a sheet.
2. Average by quarter, treating January and February together so Chinese New Year does not distort one month.
3. Compute the change against the same quarter a year earlier.
4. Do the same for segment sales and for parts and service.
5. Fit sales change to hours change with hours shifted back by zero, one, two and three quarters, and keep the best shift.

**First one-day test.** Chart year-on-year hours beside year-on-year segment sales for the last 20 quarters.

**What would prove it wrong.** No shift between zero and three quarters gives a correlation above 0.3, which would mean dealers' stocks hide the link.

**Simple forecast to beat.** Segment sales equal the same quarter last year.

---

## 108. PACCAR (PCAR) — quarterly truck deliveries
*Exposure: Strong. Lead: Long (about 27 days; orders point one to two quarters ahead).*

**Data to collect.** Preliminary monthly North American heavy-truck orders from the ACT Research press archive, PACCAR's quarterly deliveries (40,100 in Q3 2026, of which 23,800 in the US and Canada), and its own guide for each next quarter.

**Build steps.**
1. Copy by hand the headline order number from each monthly ACT Research press release; only the headlines are free, the rest is sold.
2. Sum orders by quarter.
3. Fit US and Canada deliveries to orders from one and two quarters earlier, since trucks are built to order three to six months ahead.
4. Add deliveries elsewhere at last quarter's level.
5. Record the company's guide and the actual result for each past quarter.

**First one-day test.** Build the table for about 12 quarters and plot lagged orders against US and Canada deliveries.

**What would prove it wrong.** The forecast misses by more than 2,000 trucks, the accuracy of the company's guide, in most quarters.

**Simple forecast to beat.** The company's own guide for next quarter's deliveries.

---

## 110. Subaru (7270) — quarterly consolidated unit sales and revenue
*Exposure: Strong. Lead: Little or none (about 1 day).*

**Data to collect.** Monthly US sales by model from GoodCarBadCar, and Subaru's quarterly consolidated unit sales and revenue.

**Build steps.**
1. Open GoodCarBadCar each month and copy by hand the US sales by model; exports are paid, so do not scrape.
2. Sum the three months of each quarter.
3. Type in consolidated unit sales (all units sold worldwide by the group) and revenue per quarter.
4. Divide US sales by consolidated units to get the US share each quarter.
5. Estimate the quarter's units as US sales divided by the average share of the last four quarters.

**First one-day test.** Compute the US share for the last eight quarters. Treat the result as a running check during the quarter, not a forecast, since the source repackages Subaru's own monthly release.

**What would prove it wrong.** The US share moves by more than a tenth of its own level in most quarters.

**Simple forecast to beat.** Units equal the same quarter last year.

---

## 111. Suzano (SUZB3) — quarterly pulp sales volume
*Exposure: Strong. Lead: Useful (about 25 to 35 days).*

**Data to collect.** Monthly export tonnes of wood pulp (the fibre paper is made from) by Brazilian state from Comex Stat (Brazil), and Suzano's quarterly pulp sales volume in tonnes.

**Build steps.**
1. List the states where Suzano runs mills, taken from its own reports.
2. Download monthly wood pulp export tonnes for those states from Comex Stat (Brazil), from 2019.
3. Sum by calendar quarter.
4. Type in reported pulp sales volume for each quarter.
5. Fit reported volume on export tonnes, then try exports shifted one month earlier, since pulp sits on ships and in overseas warehouses before it is sold.
6. Note the day each month's export data appears, to confirm the lead.

**First one-day test.** Compare the last eight quarters of export tonnes with reported volume, which runs at about 2.9 to 3.2 million tonnes.

**What would prove it wrong.** Over about 30 quarters, the fitted forecast misses by more than "equals last quarter" in over 40% of them.

**Simple forecast to beat.** Volume equals last quarter's.

---

## 112. Verbund (VER) — hydropower generation and hydro coefficient
*Exposure: Strong. Lead: Useful (30 to 43 days).*

**Data to collect.** Austria's run-of-river hydro generation (power from river plants without large reservoirs), hourly from 2015, from the ENTSO-E Transparency Platform, with Energy-Charts as a visual cross-check, and Verbund's quarterly hydropower generation in GWh and hydro coefficient (river-plant output divided by its long-run average, where 1.0 is a normal year).

**Build steps.**
1. Request the free ENTSO-E Transparency Platform token by email.
2. Download hourly Austrian run-of-river generation from 2015 and sum by quarter.
3. Divide each quarter by the average of the same quarter in earlier years.
4. Fit Verbund's reported coefficient to that ratio.
5. Multiply the forecast coefficient by normal output to get GWh.

**First one-day test.** Read eight quarterly totals off Energy-Charts and compare the ratio with the reported coefficient.

**What would prove it wrong.** The ratio and the reported coefficient differ by more than 0.05 in most quarters, which would point to Verbund's plants on the German side of the Inn or to other owners.

**Simple forecast to beat.** The hydro coefficient equals 1.0.

---

## 114. Westports Holdings (WPRTS) — quarterly container throughput
*Exposure: Strong. Lead: Short (about 16 days).*

**Data to collect.** Daily container-ship calls and estimated trade volume at Port Klang from IMF PortWatch, back to 2019, and Westports' quarterly container throughput in TEUs (the standard 20-foot box unit).

**Build steps.**
1. Download the Port Klang daily file from IMF PortWatch.
2. Sum ship calls and estimated volume by calendar quarter.
3. Compute the change against the same quarter a year earlier.
4. Fit Westports' year-on-year throughput change to those two changes.
5. Apply the fitted change to last year's throughput for the forecast.

**First one-day test.** Compare the year-on-year change in Port Klang container-ship calls with Westports' throughput change for the last eight quarters, ending with the 3.04 million TEUs of Q3 2026.

**What would prove it wrong.** The port's change and Westports' change differ by more than five percentage points in most quarters, which would mean shipping alliances moving between the two terminals swamp the port total.

**Simple forecast to beat.** Throughput equals the same quarter last year.

---

## 115. e.l.f. Beauty (ELF) — quarterly net sales
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** Weekly search interest in the brand and its hit products from Google Trends, the same from Pinterest Trends, the count of US sea shipments from ImportYeti, and quarterly net sales ($520.8m in the quarter ended 30 Sep 2026).

**Build steps.**
1. Export weekly Google Trends for the brand name and for the best-selling products the company names in its releases.
2. Export the same terms from Pinterest Trends; it holds about two years.
3. Copy by hand the monthly shipment counts from ImportYeti; it refuses automated readers.
4. Average each series over the fiscal quarters (the year ends 31 March) and compute year-on-year change.
5. Fit net sales growth to search growth, with shipments of the prior quarter as a second input.

**First one-day test.** Plot year-on-year search growth against net sales growth for 20 quarters.

**What would prove it wrong.** Search growth and sales growth move in opposite directions in more than 40% of quarters.

**Simple forecast to beat.** Net sales growth equals last quarter's growth.

---

## 117. Boeing (BA) — Commercial Airplanes revenue
*Exposure: Medium. Lead: Short (about 14 days).*

**Data to collect.** Deliveries by model for each quarter from Boeing orders and deliveries, and Boeing's quarterly Commercial Airplanes revenue.

**Build steps.**
1. Open the page by hand, since the site refused an automated reader, and copy by hand the deliveries for each model and quarter. Save a dated copy.
2. Type in Commercial Airplanes revenue for 40 quarters from the earnings releases.
3. Fit revenue on deliveries by model. The fitted weights act as an average price per model, because the row gives no prices.
4. On the day of the quarterly deliveries release, multiply the new counts by the weights.

**First one-day test.** Using total deliveries only, fit a line to revenue for the last 12 quarters and look at the misses.

**What would prove it wrong.** The fitted estimate misses reported revenue by more than 10% in most quarters.

**Simple forecast to beat.** Commercial Airplanes revenue equals last quarter's.

---

## 118. Booking Holdings (BKNG) — quarterly room nights booked
*Exposure: Medium. Lead: Useful (about 34 days).*

**Data to collect.** Search interest in "booking.com" by country from Google Trends, the site's daily popularity rank from Tranco list, daily European flight counts from Eurocontrol performance data, screened passengers from TSA passenger volumes, and Booking's quarterly room nights booked.

**Build steps.**
1. Download Google Trends monthly series for the company's main European countries.
2. Download the Tranco list daily files from 2018 and pull out the rank of booking.com.
3. Download the Eurocontrol performance data flight files from 2016.
4. Copy by hand the figures from TSA passenger volumes; the site refuses automated readers.
5. Average each series by quarter and compute the year-on-year change.
6. Fit the change in room nights on these changes.

**First one-day test.** Fit room nights on European flights alone for the quarters since 2016.

**What would prove it wrong.** The fit loses to the simple forecast in most of the last eight quarters, as app bookings leave no search trace.

**Simple forecast to beat.** Room nights grow at the same year-on-year rate as last quarter.

---

## 121. Cal-Maine Foods (CALM) — selling price per dozen and net sales
*Exposure: Medium. Lead: Short (about 17 days for the full quarter).*

**Data to collect.** The monthly average US retail price of a dozen large eggs from BLS data or FRED, laying-flock figures from USDA NASS Quick Stats, bird-flu outbreaks from WOAH WAHIS, and Cal-Maine's net average selling price per dozen and net sales.

**Build steps.**
1. Download the monthly egg price series from FRED.
2. Average it over each fiscal quarter, weighting months by days (the latest quarter ended 29 Aug 2026).
3. Fit the company's price per dozen to that average, and try a one-month shift.
4. Multiply by last year's dozens sold for net sales.
5. Count new outbreaks in laying flocks each month as an early warning.

**First one-day test.** Plot the fiscal-quarter average retail price against the reported price per dozen for 20 quarters.

**What would prove it wrong.** The forecast beats the simple one in fewer than 60% of the last eight quarters.

**Simple forecast to beat.** Price per dozen equals last quarter's.

---

## 124. Helmerich & Payne (HP) — average active rigs, North America
*Exposure: Medium. Lead: Useful (about 30 to 49 days).*

**Data to collect.** The weekly US land drilling rig count from Baker Hughes rig count, and H&P's average active rigs in its North America Solutions division for each quarter.

**Build steps.**
1. Download the weekly rig count file by hand and keep the US land rows.
2. Average the weekly count over each of H&P's fiscal quarters (the latest ended 30 September).
3. Divide H&P's average active rigs by the national average to get its share each quarter.
4. Forecast with the national average times H&P's mean share over the last four quarters.
5. Update the national average each week as the quarter runs.

**First one-day test.** Compute the share series for the last 12 quarters and see how far it moves between quarters.

**What would prove it wrong.** H&P's share moves by more than a tenth of its own level in most quarters, so the national count tells you little.

**Simple forecast to beat.** Average active rigs equal last quarter's.

---

## 125. Krafton (259960) — PC platform revenue
*Exposure: Medium. Lead: Useful (about 35 days).*

**Data to collect.** Monthly average and peak players for PUBG: Battlegrounds from Steam Charts, the live player count from Steam Web API, and Krafton's quarterly PC platform revenue.

**Build steps.**
1. Copy by hand the monthly average players from Steam Charts back to 2017.
2. Start a log now with Steam Web API: it gives the current count only, so save it hourly with a small script, under Valve's terms.
3. Average players by quarter and compute the change on the prior quarter and prior year.
4. Type in PC revenue for about 20 quarters.
5. Fit the revenue change on the player change.
6. Mark quarters with brand tie-in items or new PC releases, which player counts do not see.

**First one-day test.** Chart quarterly average players against PC revenue for the last eight quarters.

**What would prove it wrong.** From Q2 2026, when PC revenue rose 155%, the fit misses by more than a fifth in most quarters, meaning PUBG no longer explains PC revenue.

**Simple forecast to beat.** PC revenue equals last quarter's.

---

## 126. Minerva Foods (BEEF3) — export revenue and sales volume
*Exposure: Medium. Lead: Useful (about 30 days).*

**Data to collect.** Brazil's monthly beef export tonnes and dollars per tonne from Comex Stat (Brazil), back to 1997, and Minerva's quarterly export revenue and sales volume.

**Build steps.**
1. Download monthly beef export tonnes and dollar value from Comex Stat (Brazil).
2. Divide value by tonnes for the price per tonne.
3. Sum tonnes and average the price by quarter.
4. Compute the change against the same quarter a year earlier for both.
5. Fit Minerva's year-on-year export revenue change to the national changes.
6. Note each quarter in which Minerva bought plants, since its share of exports shifts then.

**First one-day test.** Chart the national year-on-year change in export dollars beside Minerva's export revenue change for 12 quarters.

**What would prove it wrong.** The two changes point in opposite directions in more than four quarters out of ten, which would mean plants in neighbouring countries and share shifts dominate.

**Simple forecast to beat.** Export revenue equals the same quarter last year.

---

## 127. Norwegian Cruise Line (NCLH) — quarterly net yield growth
*Exposure: Medium. Lead: Useful (about 30 days).*

**Data to collect.** Carnival's reported net yield growth and onboard spending from its earnings releases, fetched through SEC EDGAR APIs with EdgarTools, and Norwegian's reported net yield growth. Net yield is net revenue per passenger day.

**Build steps.**
1. Use EdgarTools to list both companies' earnings releases since 2009 through SEC EDGAR APIs, staying within request limits.
2. Read net yield growth from each release; where it is not available as data, copy by hand.
3. Pair each Norwegian quarter with the Carnival quarter that ended one month earlier.
4. Drop 2020 to 2022, when ships were shut down.
5. Fit Norwegian's growth on Carnival's and record how often the sign matches.

**First one-day test.** Line up the last eight pairs by hand and compare directions.

**What would prove it wrong.** Signs match in fewer than 60% of about 30 pairs. This may well happen: in 2026 Carnival reported record yields while Norwegian's fell.

**Simple forecast to beat.** Net yield growth equals last quarter's growth.

---

## 128. Sweetgreen (SG) — same-store sales and traffic
*Exposure: Medium. Lead: Useful (about 39 days).*

**Data to collect.** Weekly office attendance in ten big US cities from the Kastle Back to Work Barometer, daily subway entries at business-district stations from MTA ridership (New York), the change in seated diners from OpenTable State of the Industry, and Sweetgreen's quarterly same-store sales (sales at restaurants open over a year) and traffic.

**Build steps.**
1. Copy by hand the weekly attendance figure and the diner change, since the diner dashboard has no download.
2. Download the subway file and keep a fixed list of business-district stations, weekdays only.
3. Average all three over Sweetgreen's fiscal quarter dates.
4. Compute each change against the same quarter a year earlier.
5. Fit reported traffic change to the three changes.

**First one-day test.** Chart the year-on-year change in weekday subway entries against reported traffic for eight quarters.

**What would prove it wrong.** The fitted traffic change misses by more than three percentage points in most quarters, set against moves like the 4.9% fall in Q3 2026.

**Simple forecast to beat.** Traffic change equals last quarter's.

---

## 130. American Airlines (AAL) — average fuel price per gallon
*Exposure: Weak. Lead: Useful (about 22 days).*

**Data to collect.** The daily US Gulf Coast jet fuel price from EIA open data, the weekly price shown on IATA Jet Fuel Price Monitor and the fuel cost figures in Airlines for America data as cross-checks, and American's reported average fuel price per gallon each quarter.

**Build steps.**
1. Get a free EIA open data key and download the daily Gulf Coast jet fuel series.
2. Average it over each calendar quarter.
3. Type in American's reported price per gallon for each quarter.
4. Subtract to get the allowance for delivery and taxes.
5. Forecast with the quarter's average market price plus the average allowance of the last four quarters.

**First one-day test.** Compute the allowance for the last 12 quarters and see how much it varies.

**What would prove it wrong.** The allowance moves by more than 10 cents a gallon between quarters in most cases.

**Simple forecast to beat.** The company's own fuel assumption when it updates one mid-quarter; otherwise last quarter's price.

---

## 149. Roblox (RBLX) — daily active users, hours and bookings
*Exposure: Strong. Lead: Useful (about 29 days).*

**Data to collect.** Platform-wide players online at once from RoMonitor Stats, and Roblox's daily active users, hours engaged and bookings (the value of what users bought in the quarter) from each shareholder letter.

**Build steps.**
1. Start a log now: copy by hand the platform-wide player count at fixed times each day. The site states no permission for automated collection, so do not scrape it.
2. Check by hand how much history the free view shows and copy back what is there, aiming for about 12 quarters.
3. Average the counts by quarter.
4. Fit hours engaged on the average first, then daily active users.
5. Turn forecast hours into bookings with the recent ratio of bookings to hours.

**First one-day test.** Find out how many past quarters the free view covers.

**What would prove it wrong.** The quarterly player average moves the opposite way to reported hours engaged in more than a third of quarters.

**Simple forecast to beat.** Daily active users equal last quarter's.

---

## 151. Samyang Foods (003230) — quarterly overseas sales
*Exposure: Strong. Lead: Useful (about 29 days).*

**Data to collect.** South Korea's monthly export value of instant noodles from Korea Customs Service trade data, the early headline reads from Korea trade ministry releases, and Samyang's quarterly overseas sales (about KRW 660.8bn in Q3 2026).

**Build steps.**
1. Find the instant noodle product line in Korea Customs Service trade data; the site is mostly in Korean, so use a browser translator.
2. Download monthly export value from 2000 and sum by quarter.
3. Compute year-on-year change.
4. Fit overseas sales to exports of the same quarter and of the quarter before, because goods count as exports when shipped to Samyang's own overseas sales arms.
5. Note each month's figure from Korea trade ministry releases as an early read.

**First one-day test.** Plot quarterly noodle exports against overseas sales for the last 12 quarters.

**What would prove it wrong.** The prior quarter's exports fit better than the same quarter's and neither beats the simple forecast in 60% of about 30 quarters.

**Simple forecast to beat.** Overseas sales equal last quarter's.

---

## 161. Cirrus Aircraft (2507) — half-year aircraft deliveries
*Exposure: Strong. Lead: Long (about 57 days).*

**Data to collect.** The full file from FAA aircraft registry download, filtered to aircraft made by Cirrus, and the company's half-year delivery count.

**Build steps.**
1. Download the register and save a dated copy. Start a log now by saving a new copy each month, because only the current register is published.
2. Keep rows where the maker is Cirrus.
3. Compare each month's copy with the previous one and count newly added aircraft with a recent build year.
4. Sum the additions over each half year.
5. Divide by reported deliveries to get the US share, then forecast with additions divided by that share.

**First one-day test.** In today's file, count Cirrus aircraft built in 2026 and registered between January and June, and set that against the 405 deliveries reported for the six months to 30 June 2026.

**What would prove it wrong.** The count is under half of 405, or the ratio differs by more than a fifth between halves.

**Simple forecast to beat.** Deliveries equal the same half last year.

---

## 162. Denso (6902) — quarterly revenue
*Exposure: Strong. Lead: Little or none (none for the last month).*

**Data to collect.** Toyota's monthly worldwide production from Toyota sales, production and export results, a monthly production table from JAMA as a cross-check, and Denso's quarterly revenue.

**Build steps.**
1. Copy Toyota's monthly worldwide production into a sheet.
2. Sum by quarter and compute the change against a year earlier.
3. Fit Denso's year-on-year revenue change to it.
4. When two months are in, estimate the quarter from those two months' year-on-year change.
5. Update when the third month arrives.

**First one-day test.** Chart the two year-on-year series for the last 12 quarters. Treat the use as a running check during the quarter, not a forecast: the first two months are known 4 to 8 weeks ahead, but the last lands with Denso's own results.

**What would prove it wrong.** The two-month estimate is no closer to reported revenue than the simple forecast in more than four quarters out of ten.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

## 166. Greggs (GRG) — like-for-like sales growth
*Exposure: Strong. Lead: Little or none (none; Greggs reports first).*

**Data to collect.** Weekly high-street and retail-park footfall (counts of people walking past) and card spending from ONS real-time indicators (UK), daily rain and temperature from Open-Meteo, and Greggs's like-for-like sales growth (growth in shops open in both periods).

**Build steps.**
1. Download the ONS bundle spreadsheet each month.
2. Pull daily rain and temperature for a handful of large UK cities from Open-Meteo, which is free for non-commercial use only.
3. Average each series over Greggs's 13-week trading periods.
4. Fit like-for-like growth on footfall change, rainy days and temperature over about 24 periods.
5. During a period, update the weather part weekly. This is a running check, not a forecast: footfall arrives after Greggs has reported.

**First one-day test.** Using weather alone, see what the fit says for the 13 weeks to 26 Sep 2026 against the reported +3.4%.

**What would prove it wrong.** Weather alone explains less than a fifth of the variation in like-for-like growth.

**Simple forecast to beat.** Like-for-like growth equals last period's.

---

## 169. Rio Tinto (RIO) — Pilbara iron ore shipments
*Exposure: Strong. Lead: Short (about 10 days).*

**Data to collect.** Daily bulk-carrier calls (ships built for loose cargo such as ore) and estimated export tonnes at Dampier and Port Walcott from IMF PortWatch, and Rio's quarterly Pilbara iron ore shipments.

**Build steps.**
1. Download the daily port file for both ports from 2019.
2. Keep bulk carriers only, because Dampier also handles gas and salt.
3. Sum estimated export tonnes by calendar quarter.
4. Fit reported shipments on the summed tonnes over about 30 quarters.
5. After each quarter ends, sum the latest data and apply the fit.

**First one-day test.** Sum the two ports for Q3 2026 and compare with the 85.7 million tonnes Rio reported.

**What would prove it wrong.** The ratio of port tonnes to reported shipments varies by more than 5% from quarter to quarter, which would suggest other cargo or other ports are involved (that Rio uses only these two ports is not confirmed).

**Simple forecast to beat.** Shipments equal last quarter's.

---

## 171. Toast (TOST) — quarterly gross payment volume
*Exposure: Strong. Lead: Useful (about 25 days).*

**Data to collect.** The restaurant line of Fiserv Small Business Index, the year-on-year change in seated diners from OpenTable State of the Industry, and Toast's gross payment volume (the total value of card payments it handles) and location count each quarter.

**Build steps.**
1. Copy by hand the monthly restaurant readings from Fiserv Small Business Index; there is no download.
2. Start a log now for OpenTable State of the Industry, copying the seated-diner change each week.
3. Average both by quarter.
4. Divide Toast's payment volume by its locations to get volume per location.
5. Fit the year-on-year change in volume per location on the index change.
6. Forecast with fitted volume per location times the latest location count.

**First one-day test.** Compare the index change with the change in volume per location for eight quarters.

**What would prove it wrong.** The two changes move in the same direction in fewer than 60% of about 20 quarters.

**Simple forecast to beat.** Payment volume grows at the same year-on-year rate as last quarter.

---

## 174. Airbnb (ABNB) — quarterly nights and seats booked
*Exposure: Medium. Lead: Useful (about 36 days).*

**Data to collect.** Listing calendar files for every available city from Inside Airbnb, search interest in "Airbnb" from Google Trends, and the company's quarterly nights and seats booked (155 million in Q3 2026).

**Build steps.**
1. Download every calendar file from Inside Airbnb today and start a log now; only the last 12 months are free.
2. For each city, compute the share of nights marked unavailable in each quarter.
3. Average across cities and compare with a year earlier.
4. Export Google Trends from 2004 and average by quarter.
5. Fit year-on-year growth in nights booked to search growth, and use the calendar share as a second check; the newest file may predate the quarter.

**First one-day test.** Plot year-on-year search growth against growth in nights booked for 23 quarters.

**What would prove it wrong.** Search growth gets the direction of change in booking growth right in fewer than 60% of quarters.

**Simple forecast to beat.** Nights booked equal the same quarter last year, raised by last quarter's year-on-year growth.

---

## 175. Block (XYZ) — Square gross payment volume
*Exposure: Medium. Lead: Useful (about 25 days).*

**Data to collect.** The monthly US small-business sales index for restaurants and retail from Fiserv Small Business Index, monthly retail and food-service sales from Census economic indicators, and Square's gross payment volume (the value of card payments its sellers took) each quarter.

**Build steps.**
1. Copy by hand the monthly index values from 2019; the site refuses automated readers.
2. Download the Census monthly sales figures as a cross-check.
3. Blend the restaurant and retail indices, average by quarter, and compute the change on a year earlier.
4. Fit year-on-year growth in payment volume on that change over about 27 quarters.
5. Note the day each monthly index comes out, since the release day is unverified.

**First one-day test.** Chart the index change against payment volume growth for the last eight quarters.

**What would prove it wrong.** The index change is no closer than the simple forecast in at least 60% of quarters.

**Simple forecast to beat.** Year-on-year growth in payment volume equals last quarter's.

---

## 176. Carnival Corporation (CCL) — customer deposits and booking volumes
*Exposure: Medium. Lead: Useful (about 29 days).*

**Data to collect.** Search interest in "cruise" and in Carnival's brand names from Google Trends, page views of the same brands from Wikipedia Pageviews Analysis, ship schedules from CruiseMapper, and Carnival's customer deposits (money paid ahead for future cruises) each quarter.

**Build steps.**
1. Download monthly Google Trends series for each term.
2. Download monthly page views from Wikipedia Pageviews Analysis.
3. Average both over Carnival's fiscal quarters, which end in February, May, August and November, and compute the year-on-year change.
4. Open CruiseMapper and note by hand any idle ships; do not collect it automatically.
5. Type in deposits per quarter and drop 2020 to 2022.
6. Fit the deposits change on the search change.

**First one-day test.** Chart the "cruise" search change against the deposits change for eight quarters.

**What would prove it wrong.** The largest search spikes line up with bad news rather than with rising deposits, and directions match in fewer than 60% of about 30 quarters.

**Simple forecast to beat.** Deposits equal the same quarter last year.

---

## 177. Caterpillar (CAT) — Construction Industries segment sales
*Exposure: Medium. Lead: Short (about 9 days).*

**Data to collect.** Monthly working hours of a rival's machines by region and its demand figures from Komatsu demand, orders and KOMTRAX, US construction spending from Census economic indicators as a check, and Caterpillar's quarterly Construction Industries segment sales.

**Build steps.**
1. Reuse the hours sheet built for Komatsu.
2. Average hours and demand figures by quarter and compute the change against a year earlier.
3. Add the year-on-year change in US construction spending.
4. Fit the year-on-year change in segment sales to those inputs.
5. Compare the fit's misses with the dealer retail statistics Caterpillar publishes on results day.

**First one-day test.** Chart year-on-year hours in the region where Caterpillar sells most against segment sales for 12 quarters, ending with the $7,983m of Q3 2026.

**What would prove it wrong.** The fit misses in step with dealers building or cutting their stock of machines in most quarters, so hours add nothing once stock changes are known.

**Simple forecast to beat.** Segment sales equal the same quarter last year.

---

## 179. CoreWeave (CRWV) — active power and revenue
*Exposure: Medium. Lead: Long (about 41 days).*

**Data to collect.** Capacity and switch-on dates for each CoreWeave-tenanted site from Epoch AI data centres, site checks from Open Infrastructure Map, and the company's active power (data-centre capacity switched on, over 1.7 GW at Q3 2026) and revenue.

**Build steps.**
1. Download the site table and save a dated copy, because its estimates get revised.
2. Keep the sites where CoreWeave is the tenant; the tracker names sites after the tenant.
3. Sum capacity shown as online by each quarter end.
4. Look up each site on Open Infrastructure Map to confirm a power connection.
5. Compare the sum with reported active power, then fit revenue to active power one quarter earlier.

**First one-day test.** Build the quarter-end sums and set them beside reported active power for about 6 quarters.

**What would prove it wrong.** The change in the tracker's sum differs in size from the reported change by more than half in most quarters.

**Simple forecast to beat.** Active power equals last quarter's plus the previous quarter's increase.

---

## 180. Daimler Truck (DTG) — Trucks North America unit sales
*Exposure: Medium. Lead: Long (about 8 days for the quarter; orders point one to two quarters ahead).*

**Data to collect.** Preliminary monthly North American heavy-truck orders from the ACT Research press archive, and Daimler Truck's quarterly unit sales for Trucks North America.

**Build steps.**
1. Copy by hand the headline order number from each monthly press release. Only the headlines are free; everything else is sold.
2. Sum orders by quarter.
3. Type in Trucks North America unit sales for about 12 quarters.
4. Fit unit sales on orders summed over the previous two quarters, and try lags of one and two quarters separately.
5. Forecast the next quarter and the one after. Skip the current quarter, which the company publishes within about a week.

**First one-day test.** Chart quarterly orders, shifted forward two quarters, against unit sales for eight quarters.

**What would prove it wrong.** Lagged orders are no closer than the simple forecast in most of the 12 quarters.

**Simple forecast to beat.** Unit sales equal last quarter's.

---

## 181. Huntington Ingalls (HII) — new contract awards in the quarter
*Exposure: Medium. Lead: Useful (about 29 days).*

**Data to collect.** Daily notices from US Defense Department contract announcements that name the company or its shipyards, the matching records in USAspending, and the company's reported contract awards each quarter.

**Build steps.**
1. List the company's name and the names of its shipyards.
2. Save each business day's announcement page from 2014 and search the text for those names.
3. Record the date and dollar value of each match.
4. Sum values by calendar quarter.
5. Type in reported awards and compare.
6. Use USAspending only as a later check on values, because it delays defence contracts by 90 days.

**First one-day test.** Add up the announcements for Q3 2026 and compare with the $32.4bn reported.

**What would prove it wrong.** The sum differs from reported awards by more than a third in most quarters, which would mean ceilings and options (the maximum a contract could reach, not what was committed) distort the announced values too much.

**Simple forecast to beat.** Awards equal the average of the last four quarters.

---

## 183. Live Nation Entertainment (LYV) — concert attendance and tickets sold
*Exposure: Medium. Lead: Useful (about 36 days).*

**Data to collect.** Search interest in 'Ticketmaster' from Google Trends, its site's daily popularity rank from the Tranco list, views of the year's biggest tour pages from Wikipedia Pageviews Analysis, the standing of touring acts on YouTube Charts as a cross-check, and Live Nation's quarterly attendance and tickets sold.

**Build steps.**
1. Download search interest, site rank and page views and average each by quarter.
2. Copy the YouTube Charts standings by hand.
3. Compute each change against a year earlier.
4. Fit tickets sold to the same quarter's interest.
5. Fit attendance to interest one and two quarters earlier, since fans attend months after on-sale.

**First one-day test.** Chart quarterly 'Ticketmaster' search interest beside attendance for 12 quarters, ending with the 61 million fans of Q3 2026.

**What would prove it wrong.** A plain count of scheduled tour dates forecasts attendance as well as the fitted signal does.

**Simple forecast to beat.** Attendance equals the same quarter last year.

---

## 188. Whitbread (WTB) — Premier Inn UK sales and RevPAR growth
*Exposure: Medium. Lead: Short (0 to 5 days for the official bundle; search is live).*

**Data to collect.** Weekly footfall, card spending on travel and flight counts from ONS real-time indicators (UK), search interest in 'Premier Inn' from Google Trends, and Premier Inn UK accommodation sales and RevPAR growth (revenue per available room) from each trading update.

**Build steps.**
1. Download the Google Trends series for 'Premier Inn' in the UK from 2004.
2. Download the ONS bundle spreadsheet each month.
3. Average every series over Whitbread's 13-week quarters and compute the change on a year earlier.
4. Fit RevPAR growth on the search change alone, since only search arrives before the update.
5. Add the ONS series and see whether they improve the fit over about 24 quarters.

**First one-day test.** Chart the search change against reported RevPAR growth for the last eight quarters.

**What would prove it wrong.** Search alone gets the direction of RevPAR growth right in fewer than 60% of quarters.

**Simple forecast to beat.** RevPAR growth equals last quarter's.

---

## 189. Whitehaven Coal (WHC) — quarterly managed coal sales and realised price
*Exposure: Medium. Lead: Short (about 18 days).*

**Data to collect.** Daily bulk-carrier calls and estimated export tonnes at Newcastle and Gladstone from IMF PortWatch, the monthly Australian coal price from World Bank Pink Sheet, and Whitehaven's quarterly managed coal sales and realised price (the average price it actually received).

**Build steps.**
1. Download the Newcastle and Gladstone daily files from IMF PortWatch.
2. Check whether Hay Point, another port the company uses, is in the dataset and add it if so.
3. Sum export tonnes by quarter and compute the year-on-year change.
4. Download the World Bank Pink Sheet monthly file and average the Australian coal price by quarter.
5. Fit sales tonnes on port tonnes, and realised price on the benchmark price, separately.

**First one-day test.** Fit realised price on the benchmark for 12 quarters.

**What would prove it wrong.** Port tonnes and Whitehaven's sales move in the same direction in fewer than 60% of about 30 quarters, because larger miners dominate the ports.

**Simple forecast to beat.** Sales and price equal last quarter's.

---

## 190. Xiaomi (1810) — quarterly smartphone shipments
*Exposure: Medium. Lead: Short (about 19 to 35 days).*

**Data to collect.** The research firms' estimates of Xiaomi's quarterly shipments from IDC smartphone market share and Counterpoint Research, and Xiaomi's own reported smartphone shipments.

**Build steps.**
1. Copy by hand the estimates for recent quarters from both pages.
2. Fill older quarters from press coverage of each estimate, noting the publication date.
3. Set each estimate beside the reported figure and compute the gap.
4. Forecast with the newest estimate adjusted by the average gap.
5. Log the day each estimate appears, to verify the lead.

**First one-day test.** Compare both firms' estimates with reported shipments for the last four quarters, including the 31.2 million of Q2 2026.

**What would prove it wrong.** Over the roughly 16 quarters, the adjusted estimate misses reported shipments by more than 3% on average.

**Simple forecast to beat.** Shipments equal the same quarter last year.

---

## 194. Nexon (3659) — revenue from Western PC and console games
*Exposure: Weak. Lead: Long (about 41 days).*

**Data to collect.** Monthly average players at once for ARC Raiders and The First Descendant from Steam Charts and Steam Web API, hours watched on Twitch from SullyGnome, and whatever revenue Nexon gives for these games each quarter.

**Build steps.**
1. Copy by hand each game's monthly players since launch from Steam Charts.
2. Set up Steam Web API to record current players each hour; use it, not Steam Charts, for automated collection.
3. Copy monthly hours watched from SullyGnome.
4. Average each series by quarter and compute the change on the prior quarter.
5. Compare the direction with what Nexon says about these two games.

**First one-day test.** For about 8 quarters, check whether quarters with rising players match quarters where Nexon reported growth in these titles.

**What would prove it wrong.** Player change and reported change disagree in direction in three or more of eight quarters. The big earners (Dungeon & Fighter, MapleStory, FC Online) are invisible on Steam.

**Simple forecast to beat.** Revenue equals last quarter's.

---

## 195. Nintendo (7974) — Switch 2 console unit sales
*Exposure: Weak. Lead: Useful (about 36 days).*

**Data to collect.** Weekly console units sold in Japan from Famitsu sales (via Gematsu), and worldwide Switch 2 unit sales by quarter from Nintendo sales data.

**Build steps.**
1. Copy by hand the weekly Switch 2 units from each post in the archive.
2. Sum the weeks over each of Nintendo's quarters.
3. Take worldwide units for the same quarters from Nintendo sales data.
4. Divide Japan's units by worldwide units to get a ratio each quarter.
5. Forecast worldwide units as Japan's sum divided by the recent ratio.
6. Repeat with the earlier console to get more than about six quarters.

**First one-day test.** Compute the ratio for the quarters available and see how steady it is.

**What would prove it wrong.** The ratio moves by more than a quarter of its level between quarters, which is likely because the company counts consoles shipped to shops and the weekly figures count consoles sold to people.

**Simple forecast to beat.** Unit sales equal the same quarter last year.

---

## 197. Cheniere Energy (LNG) — LNG cargoes exported
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** Ship positions near the Sabine Pass and Corpus Christi terminals from the MarineCadastre vessel traffic (US) archive and the live AISStream feed, port calls from IMF PortWatch, and Cheniere's quarterly count of cargoes of LNG (gas chilled to a liquid for shipping), 184 in Q2 2026.

**Build steps.**
1. Read the AISStream terms before commercial use; it allows three connections and promises no uptime.
2. Start a log now of the live feed, because it has no history.
3. Draw a box around each Cheniere berth, not the port, since other companies' terminals share the waterways.
4. Count gas tankers leaving each box per quarter in the MarineCadastre vessel traffic (US) archive.
5. Compare with reported cargoes, using IMF PortWatch as a rough check.

**First one-day test.** Count departures for one past quarter in the archive and compare with the cargoes reported for it.

**What would prove it wrong.** The berth count misses reported cargoes by more than 5% in most tested quarters.

**Simple forecast to beat.** Cargoes equal last quarter's.

---

## 199. Dutch Bros (BROS) — new shop openings and total shops
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** The weekly count of Dutch Bros shops from All The Places, which reads the company's own store finder, and the shops opened and total shops in each quarterly results release.

**Build steps.**
1. Check how far back old weekly builds are kept; this is unverified.
2. Start a log now: download the Dutch Bros output from each weekly build and save the shop count with its date.
3. Count unique shops by address.
4. Flag any week where the count falls sharply as a probable broken scraper, not closures.
5. Take openings as the last week's count minus the first week's count in the quarter.

**First one-day test.** Count shops in the latest build and compare with the total in the most recent results release.

**What would prove it wrong.** The quarter's rise in listed shops differs from reported openings by more than a fifth, for example because the finder lists shops before they open.

**Simple forecast to beat.** Openings equal last quarter's.

---

## 203. PLS (PLS) — realised price for spodumene concentrate
*Exposure: Strong. Lead: Useful (about 28 days).*

**Data to collect.** The Chinese spot price of lithium carbonate (a refined lithium chemical) from SMM metal prices and Trading Economics commodities, and the quarterly realised price PLS reports for spodumene concentrate (lithium ore sold to refiners).

**Build steps.**
1. Start a log now: copy by hand the price from both pages each day, with the date shown on the page, and keep the log private.
2. Check the page date each time, since the free table has been weeks stale.
3. Average the price by quarter.
4. Compute the change from the prior quarter.
5. Fit the change in realised price to the change in spot price, trying a lag of a few weeks.

**First one-day test.** Read the on-page charts back for about four quarters and compare the quarterly price changes with the realised price changes.

**What would prove it wrong.** After four logged quarters, the spot change gets the direction of the realised price change wrong more than once.

**Simple forecast to beat.** Realised price equals last quarter's.

---

## 208. Venture Global (VG) — LNG cargoes exported
*Exposure: Strong. Lead: Long (about 41 days).*

**Data to collect.** Ship positions near the Calcasieu Pass and Plaquemines terminals from the MarineCadastre vessel traffic (US) archive and the live AISStream feed, Plaquemines port calls from IMF PortWatch, and the quarterly count of cargoes of LNG (gas chilled to a liquid for shipping), 124 in Q3 2026.

**Build steps.**
1. Read the AISStream terms before commercial use; it promises no uptime.
2. Start a log now of the live feed, which must be recorded from day one.
3. Load the archive files into DuckDB (a free database that runs on a laptop).
4. Draw a box around each berth and count gas tankers leaving per quarter.
5. Check Plaquemines against IMF PortWatch; Calcasieu Pass was not found there.

**First one-day test.** Count departures for one past quarter and compare with reported cargoes.

**What would prove it wrong.** The count misses reported cargoes by more than 5% in most of about 8 quarters.

**Simple forecast to beat.** Cargoes equal last quarter's.

---

## 215. GrainCorp (GNC) — grain received for the season
*Exposure: Strong. Lead: Long (about 30 days before the first harvest update).*

**Data to collect.** Crop greenness (a satellite measure of healthy plant cover) for New South Wales, Victoria and Queensland from NASA GLAM and USDA Crop Explorer, rainfall from Open-Meteo, the El Nino outlook from NOAA ENSO Diagnostic Discussion, and GrainCorp's yearly grain receivals.

**Build steps.**
1. Download greenness by state from NASA GLAM, from 2000.
2. Average August to October for each year.
3. Add spring rainfall; Open-Meteo is free for non-commercial use only, so use it for testing.
4. Note each year's outlook from NOAA ENSO Diagnostic Discussion as wet, dry or neutral.
5. Fit receivals (12.0 million tonnes in the year to 30 Sep 2026) to greenness.

**First one-day test.** Rank the seasons by August to October greenness and by receivals, and compare the two orders.

**What would prove it wrong.** Greenness puts fewer than 60% of seasons on the right side of the average.

**Simple forecast to beat.** Receivals equal the average of the last five seasons.

---

## 219. Orsted (ORSTED) — quarterly offshore generation and wind speed
*Exposure: Strong. Lead: Useful (about 36 days).*

**Data to collect.** Hourly wind speed at each farm's coordinates from Copernicus Climate Data Store, farm locations and capacity from EMODnet Human Activities, offshore wind output by country from ENTSO-E Transparency Platform as a cross-check, and Orsted's quarterly offshore generation in GWh (a unit of electricity produced) and average wind speed.

**Build steps.**
1. Download the wind-farm layer from EMODnet Human Activities and keep Orsted's farms.
2. Open a free Copernicus account, accept the licence for the dataset, and request hourly wind at each location.
3. Average by quarter, weighting each farm by capacity.
4. Fit the company's reported wind speed on your average.
5. Fit generation on wind speed, allowing output to rise more steeply than wind.

**First one-day test.** Reproduce one quarter: see how close you get to the 8.5 m/s reported for Q3 2026.

**What would prove it wrong.** Your average differs from the reported wind speed by more than 0.3 m/s in most quarters.

**Simple forecast to beat.** Generation equals the same quarter last year.

---

## 220. Polestar (PSNY) — quarterly retail sales volume
*Exposure: Strong. Lead: Short (about 8 days).*

**Data to collect.** New registrations of Polestar models from RDW open data (Netherlands), daily, KBA new registrations (Germany) and OFV registration statistics (Norway), monthly, with EU-EVs as a cross-check only, and Polestar's quarterly retail sales volume.

**Build steps.**
1. Write code to count Polestar first registrations by day from RDW open data (Netherlands).
2. Download the German monthly file and copy the Norwegian figures by hand.
3. Sum the three countries by quarter.
4. Divide reported global sales by that sum each quarter.
5. Forecast with the sum times the average ratio of the last four quarters.
6. Flag quarters when a new model launched in one market first.

**First one-day test.** Sum Q3 2026 registrations in the three countries and compare with the 14,371 cars reported.

**What would prove it wrong.** The ratio of global sales to tracked registrations moves by more than a fifth between quarters in most of the roughly 16 quarters.

**Simple forecast to beat.** Retail sales equal the same quarter last year.

---

## 222. Sonos (SONO) — quarterly revenue and gross margin
*Exposure: Strong. Lead: Useful (about 38 days).*

**Data to collect.** Amazon price history for Sonos's main speakers from camelcamelcamel and Keepa, the count of US sea shipments from ImportYeti, new device approvals from FCC ID search, and quarterly revenue and gross margin (the share of sales left after the cost of making the goods).

**Build steps.**
1. List about 20 main products.
2. Each week, copy by hand each product's price from camelcamelcamel or Keepa; do not scrape.
3. For each quarter, count the days below list price and the average discount.
4. Copy by hand shipment counts from ImportYeti and new approvals from FCC ID search.
5. Fit gross margin to discount days and depth, and next quarter's revenue to shipments.

**First one-day test.** For five products, read discount days from the price charts for eight past quarters and plot against gross margin.

**What would prove it wrong.** Quarters with more discount days do not show lower gross margin more often than not.

**Simple forecast to beat.** Revenue equals the same quarter last year; gross margin equals last quarter's.

---

## 224. Vale (VALE3) — quarterly iron ore sales
*Exposure: Strong. Lead: Useful (about 20 to 25 days).*

**Data to collect.** Monthly iron ore export tonnes for the states of Para, Maranhao and Espirito Santo from Comex Stat (Brazil), calls by bulk carriers (ships that carry loose cargo such as ore) at Tubarao and Itaqui from IMF PortWatch, and Vale's quarterly iron ore sales in tonnes.

**Build steps.**
1. Download monthly export tonnes by state from 1997 and sum by quarter.
2. Download port calls for both ports from 2019 and sum by quarter.
3. Fit Vale's reported sales to the export tonnes with a straight line.
4. Record the gap each quarter; Vale blends and stores ore in Asia.
5. Until the third month's customs figure arrives, estimate it from port calls.

**First one-day test.** Plot quarterly export tonnes from the three states against reported sales for the last 20 quarters.

**What would prove it wrong.** The export-based forecast is closer than the simple forecast in fewer than 60% of past quarters.

**Simple forecast to beat.** Sales equal the same quarter last year.

---

## 229. ADP (ADP) — US pays per control growth
*Exposure: Medium. Lead: Useful (about 23 days).*

**Data to collect.** Monthly US private payroll employment from BLS data, the monthly jobs estimate from Revelio Labs public labor statistics, daily tax withheld from pay from US Treasury Fiscal Data, and ADP's pays per control growth (the change in the number of employees paid at existing clients) for each quarter.

**Build steps.**
1. Download monthly private payroll employment from BLS data and average it over ADP's fiscal quarters (the year ends 30 June).
2. Compute year-on-year growth for each quarter.
3. Repeat with the Revelio Labs estimate and the quarterly sum of tax withheld, as cross-checks.
4. Type in ADP's reported growth for 40 quarters.
5. Fit ADP's figure on BLS growth with a straight line, then round to the nearest percent, as ADP does.

**First one-day test.** For 12 quarters, count how often rounded BLS growth matches ADP's figure.

**What would prove it wrong.** After rounding to the nearest percent, the fitted line is right no more often than ADP's yearly guidance.

**Simple forecast to beat.** The company's own guidance for the year.

---

## 230. AutoZone (AZO) — domestic same-store sales growth
*Exposure: Medium. Lead: Useful (about 24 days for weather).*

**Data to collect.** Daily high and low temperatures for US cities from Copernicus Climate Data Store and Open-Meteo, miles driven from FHWA Traffic Volume Trends, pump prices from AAA gas prices, and AutoZone's domestic same-store sales growth (growth at shops open in both periods).

**Build steps.**
1. Pick about 20 large US cities.
2. Pull daily temperatures from the Copernicus archive (free account) and, for recent days, Open-Meteo (non-commercial use only).
3. Count very hot and very cold days in each AutoZone quarter. Quarters are 12, 12, 12 and 16 weeks, ending in late August.
4. Compute the change in each count on a year earlier.
5. Fit same-store growth on those changes over 40 quarters, then add miles driven (two months behind) and pump prices.

**First one-day test.** Count extreme days for the last 12 quarters and chart them against growth.

**What would prove it wrong.** The fitted weather effect changes sign when the first and second halves of the history are fitted separately.

**Simple forecast to beat.** Same-store growth equals last quarter's.

---

## 233. Capcom (9697) — launch-quarter unit sales of a new game
*Exposure: Medium. Lead: Useful (about 27 days or more).*

**Data to collect.** For each launch: peak and average players in the launch month from Steam Charts, hours watched from SullyGnome, the review score from OpenCritic, page views from Wikipedia Pageviews Analysis, Japanese boxed sales from Famitsu sales (via Gematsu), and the units Capcom reports for the title in its launch quarter.

**Build steps.**
1. List about 10 major past Capcom launches.
2. For each, copy by hand the five measures above; none of these sites allows bulk scraping.
3. Type in first-quarter units from Capcom's results, which list each title above one million.
4. Fit units on peak players alone.
5. Add the other measures only if they reduce the error.

**First one-day test.** Chart peak players against launch-quarter units for the past launches.

**What would prove it wrong.** Leaving each launch out in turn, the fit misses its units by more than a third on average, because console sales vary too much.

**Simple forecast to beat.** Units equal the average of earlier Capcom launches.

---

## 238. Hyundai Motor (005380) — monthly global vehicle sales
*Exposure: Medium. Lead: Short (about 10 days for the 20-day count).*

**Data to collect.** South Korea's car export value for the first 10 and 20 days of each month from Korea Customs Service trade data, full-month car exports from Korea trade ministry releases, and Hyundai's monthly global vehicle sales.

**Build steps.**
1. Copy the part-month car export values into a sheet. The detail is in Korean, so use a browser translator.
2. Divide each value by the number of working days in the window, for this year and last year.
3. Compute the change on the same days a year earlier.
4. Type in Hyundai's monthly sales notices for 40 months.
5. Fit year-on-year sales growth on the 20-day export change.

**First one-day test.** For the last 12 months, compare the direction of the 20-day export change with the direction of sales growth.

**What would prove it wrong.** After the working-day adjustment, the export change gets the direction of sales growth right in fewer than 60% of months.

**Simple forecast to beat.** Sales equal the same month last year.

---

## 239. Kioxia Holdings (285A) — quarterly revenue
*Exposure: Medium. Lead: Useful (about 30 days).*

**Data to collect.** Micron's reported flash-memory revenue and price change each fiscal quarter through SEC EDGAR APIs, price notes from TrendForce press centre, spot prices from DRAMeXchange, and Kioxia's quarterly revenue. Flash memory is the storage chip used in phones and data centres.

**Build steps.**
1. Pull Micron's earnings releases through SEC EDGAR APIs, within request limits, and record flash revenue and price change.
2. Pair each Kioxia quarter with the Micron quarter that ended a month earlier.
3. Type in Kioxia's revenue for its roughly 8 listed quarters.
4. Copy by hand the quarterly price direction from TrendForce press centre notes.
5. Copy by hand the DRAMeXchange spot price for your own private log, checking the page date since it may be stale.
6. Fit Kioxia's revenue change on Micron's.

**First one-day test.** Compare the direction of revenue change across the 8 pairs.

**What would prove it wrong.** Directions disagree in 3 or more of the 8 pairs.

**Simple forecast to beat.** Revenue equals last quarter's.

---

## 241. Lululemon (LULU) — quarterly gross margin
*Exposure: Medium. Lead: Useful (about 32 days).*

**Data to collect.** The number of sale and markdown emails Lululemon sent each fiscal quarter and the depth of discount they advertise, counted from Milled, and the company's quarterly gross margin (the share of sales left after the cost of goods).

**Build steps.**
1. Set the fiscal quarters, which end around the start of May, August, November and February.
2. Search Milled and count by hand the sale emails in each quarter.
3. Note the deepest discount each email advertises.
4. Compute both counts against the same quarter a year earlier.
5. Fit the year-on-year change in gross margin to them, after removing known one-offs such as the 5.6 points tariff refunds added in one 2026 quarter.

**First one-day test.** Count sale emails for the quarter ended 2 Aug 2026 and the same quarter a year earlier.

**What would prove it wrong.** Across the roughly 16 quarters, more sale emails go with lower margin in fewer than six out of ten.

**Simple forecast to beat.** Gross margin equals the same quarter last year.

---

## 243. MongoDB (MDB) — Atlas revenue growth
*Exposure: Medium. Lead: Useful (about 32 days).*

**Data to collect.** Daily downloads of the official MongoDB library for Python from PyPI Stats, the JavaScript library's download chart from npm trends, and the reported growth of Atlas (its cloud database service), about 29% in the quarter ended 31 Jul 2026.

**Build steps.**
1. Download the Python series from PyPI Stats and start a log now; the site holds only about 6 months.
2. Read the five-year JavaScript chart on npm trends by hand, noting one value per month; it blocks automated readers.
3. Average by fiscal quarter (ending April, July, October and January).
4. Compute year-on-year growth; only the trend matters, since build systems and mirrors inflate the level.
5. Fit Atlas growth to download growth.

**First one-day test.** Plot year-on-year JavaScript download growth against Atlas growth for about 20 quarters.

**What would prove it wrong.** Download growth speeds up or slows down in the same direction as Atlas growth in fewer than 60% of quarters.

**Simple forecast to beat.** Atlas growth equals last quarter's.

---

## 244. Nike (NKE) — Nike Brand footwear revenue
*Exposure: Medium. Lead: Useful (about 21 days, plus the factory-to-shelf lead).*

**Data to collect.** Monthly sales of the listed Asian factories that make Nike's shoes from Taiwan MOPS and HKEXnews (Hong Kong), Nike's US sea-shipment count from ImportYeti, and Nike Brand footwear revenue each quarter.

**Build steps.**
1. List the listed factories and check that each still publishes monthly sales, which is unverified.
2. Collect by hand: Taiwan's filing site and ImportYeti both refuse automated readers.
3. Sum factory sales over three-month windows set one, two and three months before each Nike quarter (quarters end in August, November, February and May).
4. Compute the change on a year earlier.
5. Fit year-on-year footwear revenue growth on each lag and keep the best.

**First one-day test.** For one factory, compare its sales change with footwear revenue growth over the last eight quarters.

**What would prove it wrong.** No lag between one and three months gets the direction of footwear growth right in at least 60% of quarters.

**Simple forecast to beat.** Footwear revenue equals the same quarter last year.

---

## 245. Pop Mart (9992) — quarterly revenue growth
*Exposure: Medium. Lead: Useful (about 27 days).*

**Data to collect.** Search interest in "Labubu" and "Pop Mart" outside China from Google Trends, page views from Wikipedia Pageviews Analysis, resale prices of new releases from StockX, the app's chart rank from Apple RSS feed generator, and the growth range Pop Mart gives each quarter.

**Build steps.**
1. Download monthly Google Trends series for both terms, by country outside China.
2. Download page views from Wikipedia Pageviews Analysis.
3. On StockX, copy by hand the premium over shop price for each new release; no automated collection.
4. Save the Apple RSS feed generator chart daily and start a log now of the app's rank.
5. Average by quarter and compute year-on-year changes.
6. Fit the midpoint of the reported growth range on the search change.

**First one-day test.** Chart the "Labubu" search change against the midpoint of reported growth for about 12 quarters.

**What would prove it wrong.** Search and reported growth move in the same direction in fewer than 8 of 12 quarters.

**Simple forecast to beat.** Growth equals last quarter's range.

---

## 249. SK hynix (000660) — quarterly revenue
*Exposure: Medium. Lead: Useful (about 22 days).*

**Data to collect.** South Korea's monthly semiconductor export value from Korea Customs Service trade data, the 10-day and 20-day counts from Korea trade ministry releases, and SK hynix's quarterly revenue.

**Build steps.**
1. Download monthly chip export value from 2000; the detail is in Korean, so use a browser translator.
2. Sum the three months of each quarter and compute year-on-year change.
3. Fit revenue growth to export growth.
4. Log each 10-day and 20-day count and divide by the working days it covers before comparing with last year.
5. Track revenue divided by exports each quarter, because the figure is shared with Samsung.

**First one-day test.** Plot year-on-year export growth against revenue growth for 20 quarters.

**What would prove it wrong.** Revenue divided by exports moves by more than a tenth of its level in most quarters, so the split between the two makers swamps the signal.

**Simple forecast to beat.** Revenue equals last quarter's.

---

## 273. Cava Group (CAVA) — net new and total restaurants
*Exposure: Strong. Lead: Useful (about 31 days).*

**Data to collect.** The weekly count of Cava restaurants from the All The Places builds (weekly snapshots of store finders), a second count of mapped restaurants from Overpass Turbo as a cross-check, and Cava's reported net new and total restaurants each fiscal quarter.

**Build steps.**
1. Start a log now: each week, download the Cava file from All The Places and save the count with the date.
2. See how far back older builds can be fetched and add them.
3. Set the fiscal quarter dates, which are uneven: 16 weeks, then three of 12.
4. Subtract the first week's count from the last week's for net new restaurants.
5. Treat a sudden drop as a broken scraper, not closures.

**First one-day test.** Count the restaurants in the build nearest 4 Oct 2026 and compare with the 500 reported.

**What would prove it wrong.** The count differs from the reported total by more than the quarter's net openings, 24 in Q3 2026.

**Simple forecast to beat.** Net new restaurants equal last quarter's.

---

## 282. Port of Tauranga (POT) — half-year container volume and trade tonnes
*Exposure: Strong. Lead: Useful (about 30 to 55 days).*

**Data to collect.** Daily ship calls and estimated import and export tonnes for the port of Tauranga from IMF PortWatch, from 2019, and the company's half-year container volume in TEUs (the standard 20-foot box unit) and total trade tonnes.

**Build steps.**
1. Download the daily Tauranga file from IMF PortWatch.
2. Sum ship calls and tonnes over each company half year (the financial year ends 30 June).
3. Compute the change against the same half a year earlier.
4. Type in reported TEUs and tonnes and compute the same change.
5. Fit a straight line of the reported change on the signal change, once for tonnes and once for TEUs.

**First one-day test.** Chart the two changes for the roughly 14 half-years and count how often they point the same way.

**What would prove it wrong.** The signal and reported tonnes move in the same direction in fewer than 9 of 14 half-years.

**Simple forecast to beat.** Volume equals the same half last year.

---

## 284. Ryanair (RYA) — monthly passengers
*Exposure: Strong. Lead: Little or none (about 2 days).*

**Data to collect.** Daily Ryanair flights from adsb.lol (open aircraft tracking), airport codes and locations from OurAirports data, official daily airport flights from Eurocontrol performance data, and Ryanair's monthly passenger count.

**Build steps.**
1. Read the adsb.lol licence page first; the tracker states no licence, so confirm your use is allowed before downloading.
2. Count each day's flights by Ryanair aircraft, matching airports with OurAirports data.
3. Check monthly totals against Eurocontrol performance data for its main airports.
4. Multiply flights by seats per aircraft and by load factor (the share of seats filled), about 93%.
5. Keep a running total through the month.

**First one-day test.** Count flights for October 2026 and see how near the estimate comes to the 19.4 million reported. This is a running check during the month, useful for spotting strike cancellations, not a forecast, since the company reports within three days.

**What would prove it wrong.** The estimate misses reported passengers by more than 3% in most months.

**Simple forecast to beat.** Passengers equal the same month last year.

---

## 290. Applied Digital (APLD) — data-centre hosting revenue
*Exposure: Strong. Lead: Useful (about 37 days).*

**Data to collect.** The building timeline for the Ellendale, North Dakota campus from Epoch AI data centres, where it is listed as 'CoreWeave Ellendale ND', fortnightly satellite images from Copernicus Browser, and Applied Digital's quarterly hosting revenue and base rent.

**Build steps.**
1. Download the tracker file and pull the Ellendale rows.
2. In Copernicus Browser, save one clear image of the campus every fortnight.
3. For each building, note the date its roof, cooling yard and substation each look complete.
4. Type in base rent for every quarter reported, which is under four.
5. Mark the quarter each building looks finished and see whether base rent steps up then or the quarter after.

**First one-day test.** Line up the images for the quarter ended 31 Aug 2026 with the $65.8m base rent.

**What would prove it wrong.** A building looks finished, but base rent does not step up in that quarter or the next, because a finished roof is not a powered hall.

**Simple forecast to beat.** Base rent equals last quarter's.

---

## 296. Genting Singapore (G13) — quarterly revenue
*Exposure: Strong. Lead: Short (about 10 days).*

**Data to collect.** Monthly visitor arrivals to Singapore from SingStat Table Builder, monthly passenger movements from Changi Airport traffic statistics, and Genting Singapore's quarterly revenue.

**Build steps.**
1. Export monthly visitor arrivals from SingStat Table Builder.
2. Open Changi Airport traffic statistics in a browser and copy by hand the monthly passenger movements; the site refuses automated readers.
3. Sum both by calendar quarter and compute the change on a year earlier.
4. Type in quarterly revenue from the company's business updates and compute the same change.
5. Fit revenue change on arrivals change, then add passenger movements and see if the fit improves.

**First one-day test.** For the last 12 quarters, check whether arrivals and revenue rose or fell together.

**What would prove it wrong.** Arrivals and revenue move in the same direction in fewer than 60% of quarters, which would suggest high rollers (a few very large gamblers whose luck swings the casino's takings) drown out visitor numbers.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

## 300. MMG (1208) — quarterly Las Bambas copper production
*Exposure: Strong. Lead: Short (about 14 days).*

**Data to collect.** Daily counts of news reports of road blockades and protests on the route from the Las Bambas mine to the coast from GDELT, protest events on the same route from ACLED, and MMG's quarterly copper production at Las Bambas.

**Build steps.**
1. Write a GDELT query for blockade and protest reports naming Las Bambas or towns along the road.
2. Count the days per quarter with at least one report.
3. Open an ACLED account, check that its licence covers your use, and download Peru protest events as a second count.
4. Type in quarterly production.
5. Compare production in high-blockade quarters with the rest, then fit production on blockade days.

**First one-day test.** Rank about 40 quarters by blockade days and compare average production in the top ten with the others.

**What would prove it wrong.** Production in the ten worst blockade quarters is not at least 10% below the rest.

**Simple forecast to beat.** Production equals last quarter's.

---

## 301. Maximus (MMS) — U.S. Federal Services segment revenue
*Exposure: Strong. Lead: Useful (about 20 to 30 days, unverified).*

**Data to collect.** Money committed to Maximus by civilian federal agencies each month from USAspending, and the company's quarterly U.S. Federal Services segment revenue ($731.3m in the quarter ended 30 Sep 2026).

**Build steps.**
1. Search USAspending for every recipient name Maximus uses and download the contract transactions from civilian agencies.
2. Sum the committed amounts by month, then by the company's quarters.
3. Smooth with a four-quarter moving average, because money is often committed in lumps at the start of a contract year.
4. Fit segment revenue to the smoothed series.
5. For a few recent weeks, note how long a commitment takes to appear in the database; this posting delay sets the real lead.

**First one-day test.** Plot smoothed quarterly commitments against segment revenue for 12 quarters.

**What would prove it wrong.** The smoothed series turns up or down in the same direction as revenue in fewer than 60% of quarters.

**Simple forecast to beat.** Segment revenue equals last quarter's.

---

## 302. Micron Technology (MU) — quarterly revenue
*Exposure: Strong. Lead: Useful (about 27 days).*

**Data to collect.** Memory chip spot prices (prices for immediate delivery) from DRAMeXchange, contract price notes from the TrendForce press centre, retail memory prices from PCPartPicker price trends, any memory export figures in Korea trade ministry releases, and Micron's quarterly revenue and guidance.

**Build steps.**
1. Start a log now: copy by hand the spot table from DRAMeXchange and the retail chart values from PCPartPicker price trends each week, checking the page date.
2. Read back the TrendForce press centre archive and record each quarter's stated contract price move.
3. Set Micron's fiscal quarters, ending around the end of November, February, May and August.
4. Compute the price change over each fiscal quarter.
5. Fit revenue change to price change.

**First one-day test.** Record the archive's stated price move for the last 12 quarters beside Micron's revenue change.

**What would prove it wrong.** The fit is closer than the midpoint of Micron's guidance in fewer than six quarters out of ten.

**Simple forecast to beat.** The company's own guidance.

---

## 303. Mid-America Apartment (MAA) — new-lease and blended lease rate growth
*Exposure: Strong. Lead: Short (about 13 days).*

**Data to collect.** Monthly asking rents by city from Zillow Research data, and MAA's new-lease and blended lease rate growth each quarter (blended mixes new tenants and renewals), plus its count of flats in each city.

**Build steps.**
1. Download the city-level rent file from Zillow Research data.
2. List MAA's main Sunbelt cities and the number of flats in each from its filings.
3. Compute a weighted average asking rent across those cities for each month.
4. Work out the change in that rent over each quarter, and also against a year earlier; keep whichever fits better.
5. Fit new-lease rate growth on it first, then the blended rate; renewals, about half of leases, move differently.

**First one-day test.** For the last 12 quarters, chart the weighted rent change next to new-lease rate growth.

**What would prove it wrong.** The weighted rent change has the opposite sign to new-lease rate growth in more than four of those 12 quarters.

**Simple forecast to beat.** Blended lease rate growth equals last quarter's.

---

## 304. Mission Produce (AVO) — avocado volume and price per pound
*Exposure: Strong. Lead: Little or none (about 4 days for the full quarter; first two months 5 to 9 weeks ahead).*

**Data to collect.** US monthly avocado imports from Mexico and Peru, in pounds and dollars, from USITC DataWeb or USA Trade Online and Mission's volume sold and average sales price per pound (252.7m lb at $1.58 in the quarter ended 31 Jul 2026).

**Build steps.**
1. Open a free USITC DataWeb account and download monthly imports.
2. Sum over fiscal quarters (ending January, April, July, October) and divide dollars by pounds.
3. Fit Mission's price and volume to these.
4. Refit volume after 28 May 2026, when the Calavo purchase closed.
5. Use the first two months as a running check during the quarter, not a forecast.

**First one-day test.** Plot import price per pound against Mission's sales price for 12 quarters.

**What would prove it wrong.** The two-month reading gets the direction of price change wrong in over 40% of quarters.

**Simple forecast to beat.** Volume and price equal the same quarter last year.

---

## 305. Oriental Land (4661) — half-year park attendance
*Exposure: Strong. Lead: Useful (about 29 days).*

**Data to collect.** Average ride waiting times at Tokyo Disneyland and Tokyo DisneySea for each day from Queue-Times, and Oriental Land's half-year attendance.

**Build steps.**
1. Read the Queue-Times API terms before storing any history, and credit the site.
2. Build a daily average wait for each park.
3. Average over each half year and compare with the same days a year earlier.
4. Fit the change in attendance on the change in waits over about eight half-years.
5. Keep a list of dates when the parks changed daily entry caps or paid queue-jump passes, since both change waits without changing attendance.

**First one-day test.** Compare average waits for the six months to 30 Sep 2026 with a year earlier, next to the 13.1 million reported.

**What would prove it wrong.** The wait change has the opposite sign to the attendance change in more than two of the eight half-years.

**Simple forecast to beat.** Attendance equals the same half year last year.

---

## 306. Six Flags (FUN) — quarterly attendance
*Exposure: Strong. Lead: Useful (about 39 days).*

**Data to collect.** Ride waiting times at each Six Flags park from Queue-Times, daily weather at each park from Open-Meteo, and the company's quarterly attendance.

**Build steps.**
1. Read the Queue-Times API terms before storing any history, and credit the site.
2. List the parks and collect the average wait for each operating day.
3. Mark closed-park days by hand and leave them out.
4. Pull daily rain and temperature for each park from Open-Meteo.
5. Compare each day's average wait with the same day a year earlier, then sum over the quarter.
6. Fit the attendance change on the wait change, with weather as a second input.

**First one-day test.** For one large park, compare average waits in Q3 2026 with a year earlier and set that beside the 18.2 million attendance reported.

**What would prove it wrong.** Across about 9 quarters of the merged company, the wait change and attendance change point the same way in fewer than 6.

**Simple forecast to beat.** Attendance equals the same quarter last year.

---

## 309. United Parks & Resorts (PRKS) — quarterly attendance
*Exposure: Strong. Lead: Useful (about 36 days).*

**Data to collect.** Average ride waiting times at its SeaWorld and Busch Gardens parks for each operating day from Queue-Times, Florida weather from Open-Meteo, and the company's quarterly attendance.

**Build steps.**
1. Download the daily average wait for each park from Queue-Times, with attribution.
2. Match each day to the same weekday a year earlier.
3. Average the year-on-year change in waits over the quarter.
4. Pull daily rain and storm data from Open-Meteo, which is free for non-commercial use only, and mark storm days.
5. Fit the year-on-year change in attendance to the wait change and the count of storm days.

**First one-day test.** For one park, compare Q3 2026 waits with Q3 a year earlier and see whether the direction matches the reported 6.5 million guests against the year before.

**What would prove it wrong.** The wait change gets the direction of the attendance change wrong in more than four of the roughly 12 quarters.

**Simple forecast to beat.** Attendance equals the same quarter last year.

---

## 314. Equinor (EQNR) — quarterly Norwegian production
*Exposure: Medium. Lead: Useful (about 28 days).*

**Data to collect.** Daily gas flows through the pipelines leaving Norway for Germany, Belgium, France and Britain from the ENTSOG Transparency Platform, back to 2013, gas tanker departures from the Hammerfest plant from Norwegian Coastal Administration AIS (ship position signals), and Equinor's quarterly Norwegian production, gas where given.

**Build steps.**
1. List the points where the Norwegian pipelines land in the four countries.
2. Download daily flows for those points and sum by quarter.
3. Count tanker departures by quarter, noting that the open feed may withhold some vessel types.
4. Check whether Equinor reports Norwegian gas separately each quarter.
5. Fit reported production to the flow total.

**First one-day test.** Sum pipeline flows for Q3 2026 and the seven quarters before, and compare with reported production, 1,421 thousand barrels of oil equivalent a day in Q3 2026.

**What would prove it wrong.** The fit does no better than a rule built only from maintenance schedules published in advance.

**Simple forecast to beat.** Production equals the same quarter last year.

---

## 320. Hexcel (HXL) — quarterly commercial aerospace sales
*Exposure: Medium. Lead: Short (about 13 days).*

**Data to collect.** Monthly deliveries of the A350 and A320 family from Airbus orders and deliveries, monthly 787 deliveries from Boeing orders and deliveries, and Hexcel's quarterly commercial aerospace sales.

**Build steps.**
1. Download both delivery files and keep the three aircraft families.
2. Sum deliveries by calendar quarter for each family.
3. Type in Hexcel's commercial aerospace sales for each quarter.
4. Fit sales on the three delivery counts for the same quarter.
5. Repeat with deliveries taken from two and three quarters later, because Hexcel ships its carbon fibre (the light, strong material in aircraft bodies) six months or more before the aircraft is handed over.

**First one-day test.** Chart quarterly A350 deliveries against Hexcel's sales for 12 quarters, with and without a two-quarter shift.

**What would prove it wrong.** Same-quarter deliveries explain less of the change in sales than last quarter's sales do, at every shift tried. That would mean deliveries only confirm past sales.

**Simple forecast to beat.** Sales equal last quarter's.

---

## 328. SQM (SQM) — quarterly lithium sales volume
*Exposure: Medium. Lead: Long (about 48 days, plus the year-long pond lead).*

**Data to collect.** Satellite images of the evaporation ponds (shallow pools where salty water is left to dry) at SQM's Atacama salt flat site from Copernicus Browser and USGS EarthExplorer, lithium export figures from UN Comtrade, and quarterly lithium sales volume (78.9 thousand tonnes in Q3 2026).

**Build steps.**
1. In Copernicus Browser, save one cloud-free image of the site per month, from 2015.
2. Measure the area of filled ponds in each image by colour.
3. Use USGS EarthExplorer for older, coarser images.
4. Average pond area by quarter.
5. Fit sales volume to pond area four quarters earlier, trying three to six quarters.
6. Check against UN Comtrade exports, which arrive months late.

**First one-day test.** Measure pond area by hand on one image per year for ten years and compare with yearly volume a year later.

**What would prove it wrong.** No lag between three and six quarters explains more than half the variation in volume.

**Simple forecast to beat.** Volume equals last quarter's.

---

## 329. TUI (TUI1) — quarterly customer volumes and revenue
*Exposure: Medium. Lead: Long (about 43 days).*

**Data to collect.** Daily flights by TUI's own airlines from adsb.lol, airport details from OurAirports data, daily airport flight totals from Eurocontrol performance data, search interest in 'TUI' in Germany and the UK from Google Trends, and TUI's quarterly customer volumes and revenue.

**Build steps.**
1. Read the adsb.lol licence page first; the tracker states no licence. Its depth is not stated either, so start a log now.
2. List the aircraft of TUI's airlines and the seats in each.
3. Count flights per day and multiply by seats.
4. Sum by TUI's quarters (the financial year ends 30 September).
5. Fit customer volumes on seats flown over about 16 quarters, with search interest as a second input.

**First one-day test.** Count one week of TUI flights and compare with Eurocontrol's airport totals.

**What would prove it wrong.** Seats flown are no closer than the simple forecast in most quarters, since seats are not passengers and TUI also buys seats on other airlines.

**Simple forecast to beat.** Customer volumes equal the same quarter last year.

---

## 330. Textron (TXT) — quarterly jet and turboprop deliveries
*Exposure: Medium. Lead: Useful (about 26 days).*

**Data to collect.** The full file from FAA aircraft registry download, filtered to Cessna and Beechcraft aircraft, and Textron Aviation's quarterly deliveries of jets and turboprops (propeller aircraft driven by a jet-type engine).

**Build steps.**
1. Download the register and save a dated copy. Start a log now by saving a new copy each month, because only the current register is published.
2. Keep rows where the maker is Cessna or Beechcraft and sort models into jets and turboprops.
3. Compare each copy with the previous one and count newly added aircraft with a recent build year.
4. Sum over Textron's quarters.
5. Divide by reported deliveries to get the US share and forecast with it.

**First one-day test.** In today's file, count 2026-built jets registered in the quarter ended 3 October 2026 and compare with the 51 reported.

**What would prove it wrong.** After four logged quarters, the US share of deliveries has moved by more than a fifth between quarters.

**Simple forecast to beat.** Deliveries equal the same quarter last year.

---

## 346. Volkswagen Group (VOW3) — Western Europe deliveries
*Exposure: Weak. Lead: Short (about 8 days).*

**Data to collect.** Monthly new registrations of VW, Audi, Skoda, Seat and Porsche from KBA new registrations (Germany) and RDW open data (Netherlands), the Europe-wide table from ACEA figures and the free top ten from SMMT car registrations (UK), and the group's quarterly deliveries in Western Europe.

**Build steps.**
1. Copy by hand the German brand figures each month, since the site refused an automated reader.
2. Write code to count the five brands in the Dutch data.
3. Sum both countries by quarter.
4. Divide reported Western Europe deliveries by that sum each quarter.
5. Forecast with the sum times the recent ratio.
6. Use the ACEA and UK tables only to check past quarters.

**First one-day test.** Sum Q3 2026 German registrations and compare with the 780,000 reported.

**What would prove it wrong.** The ratio moves by more than a tenth between quarters in most quarters, as dealers registering cars to themselves would cause.

**Simple forecast to beat.** Deliveries equal the same quarter last year.

---

## 353. Fortescue (FMG) — quarterly iron ore shipments
*Exposure: Strong. Lead: Short (about 8 days).*

**Data to collect.** Departures of bulk carriers (ships that carry loose cargo such as ore) from Fortescue's own berths at Port Hedland from AISStream, port totals from IMF PortWatch, and quarterly shipments (46.8 million tonnes in the September 2026 quarter).

**Build steps.**
1. Read the AISStream terms before any commercial use.
2. Start a log now of ship positions at Port Hedland; berth-level history does not exist and must be self-recorded.
3. Draw a box around each Fortescue berth, since three other miners share the port.
4. Count departing ships per quarter and multiply by each ship's size.
5. Meanwhile, fit shipments to IMF PortWatch port totals from 2019.

**First one-day test.** Plot quarterly Port Hedland totals from IMF PortWatch against Fortescue's shipments for about 30 quarters.

**What would prove it wrong.** After two logged quarters, the berth count misses reported shipments by more than 3%.

**Simple forecast to beat.** Shipments equal the same quarter last year.

---

## 361. Aena (AENA) — monthly passengers
*Exposure: Strong. Lead: Short (about 10 days).*

**Data to collect.** Daily take-offs and landings at Aena's main Spanish airports from Eurocontrol performance data, live flight counts from adsb.lol, the airport code list from OurAirports data, and Aena's monthly passengers (36.6 million across the group in October 2026).

**Build steps.**
1. Use OurAirports data to list the codes of the main Spanish airports.
2. Download daily flights by airport from Eurocontrol performance data, from 2016, and sum by month.
3. Fit monthly passengers to monthly flights, with a separate level for each calendar month.
4. For the current month, count flights from adsb.lol, since the official files arrive monthly; the tracker states no licence, so check before relying on it.
5. Scale Spain up to the group using its share, about 83%.

**First one-day test.** Plot monthly flights against Spanish passengers for 40 months.

**What would prove it wrong.** The flight-based forecast misses by more than 2% in most months, since bigger or fuller planes do not show in a flight count.

**Simple forecast to beat.** Passengers equal the same month last year.

---

## 365. Klaviyo (KVYO) — customer count
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** The number of websites carrying Klaviyo's tracking code in each monthly crawl from Common Crawl, a second count from BuiltWith, and the rounded customer count Klaviyo gives in its earnings releases.

**Build steps.**
1. Find the snippet of code a shop adds to its site to use Klaviyo.
2. Budget for paid cloud computing, then search each Common Crawl monthly crawl for that snippet and count distinct sites.
3. Take the last crawl of each quarter and compute the change from the quarter before.
4. Copy by hand BuiltWith's free count each month.
5. Type in reported customer counts and fit their change on the crawl change.

**First one-day test.** Run the search on two crawls a year apart and compare the growth with the growth in reported customers.

**What would prove it wrong.** Over about 12 quarters, the crawl's quarterly change and the reported change differ by more than half of the reported change in most quarters.

**Simple forecast to beat.** The count rises by the same number as last quarter.

---

## 367. Nvidia (NVDA) — quarterly Data Center revenue
*Exposure: Strong. Lead: Short (about 7 days).*

**Data to collect.** Monthly sales of the Taiwan-listed companies that build AI servers from Taiwan MOPS, the chip maker's figure from TSMC monthly revenue, and Nvidia's quarterly Data Center revenue.

**Build steps.**
1. List the Taiwan-listed AI server builders; the idea row does not name them.
2. Copy by hand each firm's monthly sales from Taiwan MOPS, which blocks automated readers.
3. Add TSMC's monthly figure.
4. Sum over Nvidia's fiscal quarters, which end in late January, April, July and October.
5. Fit Data Center revenue change to the combined change.
6. Rerun as each month's sales arrive by the 10th.

**First one-day test.** Sum August to October 2026 supplier sales and compare the change on the prior quarter with the change to $107.6bn.

**What would prove it wrong.** Over the roughly 14 quarters of the AI-server period, the fit beats the simple forecast in fewer than six out of ten.

**Simple forecast to beat.** Last quarter's revenue plus last quarter's increase.

---

## 370. Singapore Airlines (C6L) — monthly passengers and load factor
*Exposure: Strong. Lead: Little or none (none from the airport figure; a few days from flight counts).*

**Data to collect.** Monthly passenger movements from Changi Airport traffic statistics, a daily count of the airline's flights from adsb.lol, and the airline's monthly passengers carried and load factor (the share of seats filled).

**Build steps.**
1. Copy by hand each month's passenger movements; the airport site refuses automated readers. Note the date each figure appears.
2. Count the airline's flights per day from adsb.lol, which states no licence.
3. Divide the airline's passengers by the airport's to get its share each month.
4. Fit passengers to flights counted.
5. Use both as a running check during the month, not a forecast, since the airline publishes about as fast.

**First one-day test.** Compute the airline's share of Changi passengers for 24 months and see how steady it is.

**What would prove it wrong.** The share moves by more than a tenth of its level in most months.

**Simple forecast to beat.** Passengers equal the same month last year.

---

## 377. Deere (DE) — Production & Precision Agriculture net sales
*Exposure: Medium. Lead: Little or none (about 5 days).*

**Data to collect.** Monthly US and Canadian retail unit sales of large tractors and combines (grain-harvesting machines) from AEM market data, crop prices received by farmers from USDA NASS Quick Stats, and Deere's quarterly Production & Precision Agriculture net sales.

**Build steps.**
1. Open the AEM market data press archive and copy by hand each monthly summary; detail is for members only.
2. Sum units over Deere's fiscal quarters, which end in late January, April, July and October.
3. Compute the year-on-year change.
4. Download monthly crop prices from USDA NASS Quick Stats and average by quarter.
5. Fit the segment's sales change on the unit change and the crop price change.

**First one-day test.** Compare the unit change with the segment's sales change for eight quarters. This is a running check during the quarter, not a forecast, since Deere reports fast.

**What would prove it wrong.** Directions match in fewer than 8 of about 12 quarters.

**Simple forecast to beat.** Segment sales equal the same quarter last year.

---

## 379. GEO Group (GEO) — quarterly revenue
*Exposure: Medium. Lead: Useful (about 20 to 30 days, unverified).*

**Data to collect.** Money committed each month to GEO by the immigration enforcement agency and the US Marshals from USAspending, and GEO's quarterly revenue.

**Build steps.**
1. Search USAspending for every recipient name GEO uses and save the list.
2. Download contract transactions for those names, filtered to the two agencies, through the API.
3. Sum the committed amounts by month, keeping negative entries, then by quarter.
4. Fit quarterly revenue to the quarterly sum and to its change from the prior quarter.
5. Record how many days after each transaction it appeared, to verify the lead.

**First one-day test.** Pull the last eight quarters and compare the sums with revenue, ending with the $761.1m of Q3 2026.

**What would prove it wrong.** The committed money under GEO's name explains less than a quarter of the quarter-to-quarter movement in revenue, which would mean too many centres are contracted through a local government.

**Simple forecast to beat.** Revenue equals last quarter's.

---

## 381. J.B. Hunt (JBHT) — quarterly intermodal loads
*Exposure: Medium. Lead: Short (about 10 days).*

**Data to collect.** Weekly US rail container and trailer counts from AAR rail traffic, monthly loaded imports from Port of Los Angeles container statistics, and J.B. Hunt's quarterly intermodal loads (containers moved by rail then truck).

**Build steps.**
1. Copy the weekly container and trailer counts into a sheet.
2. Sum the weeks in each quarter and compute year-on-year change.
3. Copy monthly loaded imports and do the same.
4. Fit the company's load growth to the rail count growth, with port imports of the prior month as a second input.
5. Update weekly so the estimate is ready when the quarter closes.

**First one-day test.** Plot year-on-year growth in the national rail count against load growth for 20 quarters.

**What would prove it wrong.** The fit misses load growth by more than 3 percentage points in most quarters, which would point to its share shifting between eastern and western railways.

**Simple forecast to beat.** Load growth equals last quarter's growth (up 8% in Q3 2026).

---

## 385. Vail Resorts (MTN) — season-to-date skier visits
*Exposure: Medium. Lead: Short (4 to 11 days).*

**Data to collect.** Daily snowfall and temperature at Vail's North American resorts from Open-Meteo and Copernicus Climate Data Store, snow-cover images from NASA Worldview as a visual check, and the percent change in season-to-date skier visits from each ski season metrics release.

**Build steps.**
1. List the North American resorts with their map coordinates.
2. Pull daily snowfall and low temperature for each. Open-Meteo is for non-commercial use only; Copernicus needs a free account.
3. For each season, sum snowfall and count days below freezing from season start to the update date.
4. Compute the change against the same dates last season.
5. Type in about 20 season updates and fit the visits change on the snow change.

**First one-day test.** Do steps 3 and 4 for the period ended 4 Jan 2026 and compare with that update.

**What would prove it wrong.** The snowfall change has the same sign as the visits change in fewer than 14 of the 20 updates.

**Simple forecast to beat.** Visits are unchanged on last season.

---

## 403. 3i Group (III) — net new stores at Action
*Exposure: Strong. Lead: Little or none (about 4 days).*

**Data to collect.** The weekly count of Action stores from All The Places, which reads Action's own store finder, and the net new store figure in each of 3i's four reports a year.

**Build steps.**
1. Download the latest All The Places weekly build and extract the Action records; an Action scraper already exists in the project.
2. Count stores and save the count with its date.
3. Repeat weekly.
4. Subtract the count at the start of the year to get net new stores (openings minus closures).
5. Compare with 3i's figure on the date its report runs to.

**First one-day test.** Count stores in the latest build and the oldest you can find, and compare the change with the 286 reported by early November 2026. This is a running check between reports, not a forecast.

**What would prove it wrong.** The count differs from 3i's figure by more than 10 stores on matching dates.

**Simple forecast to beat.** About 300 new stores a year, spread evenly.

---

## 405. Formosa Petrochemical (6505) — monthly crude oil processed
*Exposure: Strong. Lead: Little or none (about 5 days).*

**Data to collect.** Hourly smokestack readings for its Mailiao complex from Taiwan stack monitoring open data, flare heat spots at the site from NASA FIRMS, and the company's monthly crude oil processed.

**Build steps.**
1. Start a log now: save the hourly stack readings daily, since only recent readings are kept.
2. Work out which stacks belong to each crude unit (the units that first split crude oil).
3. Count a unit as running in any hour its stack reads above a low threshold.
4. Turn hours into running days per unit per month.
5. Check NASA FIRMS for flare spikes when a unit goes quiet.

**First one-day test.** Save one day of readings and identify the crude-unit stacks. This is a running check during the month, not a forecast: the company's figure arrives in under a week.

**What would prove it wrong.** After six logged months, running days explain little of the monthly movement around figures like October 2026's 13.45 million barrels.

**Simple forecast to beat.** Crude processed equals last month's.

---

## 412. China Steel (2002) — monthly steel shipments
*Exposure: Strong. Lead: Short (about 10 days).*

**Data to collect.** Hourly smokestack readings for the blast furnaces (which melt ore into iron) and sinter plants (which prepare the ore) in Kaohsiung from Taiwan stack monitoring open data, heat spots from NASA FIRMS, and the parent company's monthly shipments (685,000 tonnes in October 2026).

**Build steps.**
1. Find the Kaohsiung units in Taiwan stack monitoring open data.
2. Start a log now that saves the readings every hour; the API gives recent readings only.
3. Mark each day as full-running if readings stay near their usual level.
4. Count full-running days per unit per month.
5. Check NASA FIRMS for heat spots on days marked as shutdowns.
6. After six months, fit shipments to running days.

**First one-day test.** Pull the readings available today and confirm you can tell a running unit from a stopped one.

**What would prove it wrong.** After six logged months, running days vary by less than 5% while shipments vary by more.

**Simple forecast to beat.** Shipments equal last month's.

---

## 415. Jet2 (JET2) — half-year flown passengers
*Exposure: Strong. Lead: Long (about 49 days).*

**Data to collect.** Daily Jet2 flights from adsb.lol and OpenSky Network, airport details from OurAirports data, passenger counts from UK CAA airport data as a cross-check, and Jet2's half-year flown passengers.

**Build steps.**
1. Apply for the OpenSky Network research archive, which is granted on application for non-commercial use, and read the adsb.lol licence page, since it states no licence.
2. List Jet2's aircraft and the seats in each.
3. Count flights per day and multiply by seats.
4. Sum over each half year and multiply by 90%, the assumed load factor (share of seats filled).
5. Compare with reported flown passengers for about 10 half-years.

**First one-day test.** Count one week of Jet2 flights and check it against a published timetable.

**What would prove it wrong.** The estimate misses reported passengers by more than 3% in most half-years, which is more than a one or two point move in load factor can explain.

**Simple forecast to beat.** Flown passengers equal the same half year last year.

---

## 417. Nanjing Iron & Steel (600282) — quarterly steel output
*Exposure: Strong. Lead: Useful (about 22 to 27 days).*

**Data to collect.** Hourly smokestack readings for the furnaces and sinter lines (which prepare ore for the furnace) from IPE Blue Map enterprise map, the 2015 to 2018 readings in CIED industrial emissions database, heat spots from NASA FIRMS, and quarterly steel output.

**Build steps.**
1. Confirm whether the company has one site or several; this is unverified.
2. Download the research dataset, find the company's stacks, and mark each day as running or stopped.
3. Count running days per quarter and fit output on them for about 12 quarters.
4. For current quarters, copy by hand from the viewer, one site at a time. It has no export, so ask the group before collecting at scale.
5. Use heat spots as a second check.

**First one-day test.** Find the company's stacks in the research dataset and chart one year of readings.

**What would prove it wrong.** Running days explain less than half of the variation in output in the 2015 to 2018 data.

**Simple forecast to beat.** Output equals last quarter's.

---

## 419. Tokyo Electron (8035) — quarterly net sales
*Exposure: Strong. Lead: Short (about 9 days).*

**Data to collect.** Monthly billings of Japanese-made chip equipment from SEAJ statistics, monthly exports of chip-making machines by destination from Japan trade statistics, back to 1988, and Tokyo Electron's quarterly net sales.

**Build steps.**
1. Copy by hand the monthly billings from SEAJ statistics, because the site refused an automated reader.
2. Since billings are a three-month average, take the figure for the last month of each quarter and multiply by three.
3. Download the export series and sum by quarter, keeping destinations separate.
4. Fit net sales to quarterly billings and to quarterly exports.
5. Record the day each monthly figure appears, to verify the lead.

**First one-day test.** Compare quarterly exports with net sales for the last 12 quarters.

**What would prove it wrong.** Neither series beats the simple forecast in at least six quarters out of ten.

**Simple forecast to beat.** Net sales equal last quarter's.

---

## 423. Fraport (FRA) — monthly movements and passengers at Frankfurt
*Exposure: Medium. Lead: Short (about 11 days).*

**Data to collect.** Daily take-offs and landings at Frankfurt counted from adsb.lol aircraft-tracking history, the airport's position and runways from OurAirports data, official daily flights by airport from Eurocontrol performance data, back to 2016, and Fraport's monthly aircraft movements (take-offs plus landings) and passengers.

**Build steps.**
1. Read the adsb.lol licence page before relying on it.
2. Fit Fraport's monthly movements to the Eurocontrol monthly sums to learn how the two definitions differ.
3. Take the runway positions from OurAirports data.
4. Count aircraft that start or end a track at those runways each day in adsb.lol.
5. Sum by month and apply the fitted ratio.

**First one-day test.** Sum Eurocontrol's daily flights for July 2026 and compare with the 41,286 movements reported.

**What would prove it wrong.** The tracker count differs from Eurocontrol's by more than 3% in most months.

**Simple forecast to beat.** Movements equal the same month last year.

---

## 432. Nebius Group (NBIS) — quarterly revenue
*Exposure: Weak. Lead: Long (about 43 days).*

**Data to collect.** Hourly rental prices of the main AI chips from GetDeploying cloud GPU prices and Vast.ai pricing, with changedetection.io to alert you when either page changes, and Nebius's quarterly revenue.

**Build steps.**
1. Start a log now: no history exists.
2. Point changedetection.io at both price pages.
3. Each day, record the median hourly price per chip model across providers in a private sheet; do not republish it.
4. Average by quarter and compute the change from the quarter before.
5. Each quarter, type in Nebius's revenue and set its change beside the price change.

**First one-day test.** Record today's prices from both pages and check that the two sources agree on the median for each chip to within a tenth.

**What would prove it wrong.** After four logged quarters, revenue has risen in every quarter in which rental prices fell, showing that long fixed-price contracts shield it from spot prices (the going rate for renting today).

**Simple forecast to beat.** Revenue grows at the same rate as last quarter.

---

## 435. Ubisoft (UBI) — quarterly net bookings
*Exposure: Weak. Lead: Useful (about 23 to 50 days).*

**Data to collect.** Monthly average players for Rainbow Six Siege and Ubisoft's other main games from Steam Charts, Twitch hours watched for the same games from SullyGnome, and Ubisoft's quarterly net bookings (its measure of sales in the period).

**Build steps.**
1. List the main games and copy monthly average players from Steam Charts, from 2015.
2. Copy monthly hours watched from SullyGnome.
3. Average both over Ubisoft's quarters; its financial year ends 31 March.
4. Type in net bookings per quarter and, where given, the back-catalogue part (older games still selling).
5. Fit back-catalogue bookings on the Rainbow Six Siege player count.

**First one-day test.** Chart Rainbow Six Siege players against net bookings for eight quarters and mark the quarters with a big new release.

**What would prove it wrong.** Outside release quarters, players and bookings move in the same direction in fewer than 60% of about 24 quarters.

**Simple forecast to beat.** Net bookings equal the same quarter last year.

---

## 442. J D Wetherspoon (JDW) — like-for-like sales growth
*Exposure: Strong. Lead: Little or none (about 3 days from the daily diner series).*

**Data to collect.** The daily year-on-year change in seated diners in UK cities from OpenTable State of the Industry, footfall and card spending on eating out from ONS real-time indicators (UK), weather from Open-Meteo, and Wetherspoon's like-for-like sales growth (growth in pubs open in both periods).

**Build steps.**
1. Start a log now: the diner dashboard has no download, so copy by hand the UK figures each week.
2. Download the ONS bundle spreadsheet each month.
3. Pull daily rain and temperature from Open-Meteo, which is free for non-commercial use only.
4. Average each series over Wetherspoon's trading periods.
5. Fit like-for-like growth on them over about 16 periods. Use it as a running check during the period, not a forecast.

**First one-day test.** Compare the diner series for the 14 weeks to 1 Nov 2026 with the reported +8.2%.

**What would prove it wrong.** The gap between Wetherspoon's growth and the diner series varies by more than three points between periods.

**Simple forecast to beat.** Like-for-like growth equals last period's.

---

## 447. Fanuc (6954) — quarterly orders received
*Exposure: Medium. Lead: Short (about 13 days, release day unverified).*

**Data to collect.** Japan's monthly machine tool orders from JMTBA machine tool orders, China's monthly industrial robot output from China NBS output data, and Fanuc's quarterly orders received.

**Build steps.**
1. Copy by hand the monthly order totals from JMTBA machine tool orders and note the day each was published.
2. Download monthly robot output from China NBS output data; the database is often unreachable from abroad, so save a copy whenever it loads.
3. Split China's combined January and February figure evenly between the two months.
4. Sum both series by Fanuc's quarters (the year ends 31 March).
5. Fit orders received to the two sums.

**First one-day test.** Plot quarterly machine tool orders against Fanuc's orders for 20 quarters.

**What would prove it wrong.** The two series together explain less than half the variation in Fanuc's orders.

**Simple forecast to beat.** Orders equal last quarter's.

---

## 450. Reddit (RDDT) — daily active uniques
*Exposure: Medium. Lead: Useful (about 29 days).*

**Data to collect.** The number of distinct accounts posting or commenting each day from Arctic Shift, and Reddit's quarterly daily active uniques (people who visit on an average day).

**Build steps.**
1. Keep this to private research, since Reddit's data terms restrict commercial use of its content.
2. Write code to pull each day's posts and comments from Arctic Shift and count distinct account names.
3. Average the daily count over each quarter.
4. Compute the change from the prior quarter.
5. Fit the change in reported uniques to it.

**First one-day test.** Count distinct accounts for one week in Q3 2026 and one week in the prior quarter, and compare the direction with the move to 130.3m.

**What would prove it wrong.** Over the roughly 14 quarters, the account change and the reported change differ in direction in more than four out of ten, which would mean logged-out visitors from search drive the figure.

**Simple forecast to beat.** Daily active uniques equal last quarter's.

---

## 456. BYD (1211) — monthly overseas sales
*Exposure: Weak. Lead: Little or none (about 1 day against the company's figure).*

**Data to collect.** BYD registrations from RDW open data (Netherlands), KBA new registrations (Germany) and EU-EVs, EU imports of Chinese electric cars from Eurostat Comext, monthly company figures relayed by CnEVPost, and BYD's monthly overseas sales (about 170,000 in October 2026).

**Build steps.**
1. Download BYD registrations from the Dutch and German files.
2. Copy by hand the other countries, including Norway, from EU-EVs.
3. Sum into one European monthly total.
4. Download EU imports from Eurostat Comext, which runs six weeks behind.
5. Copy overseas sales from CnEVPost and track the gap between cars shipped and cars registered.

**First one-day test.** Plot monthly European registrations against overseas sales for 12 months. The use is a running check on sales to end buyers, not a forecast.

**What would prove it wrong.** Registrations and overseas sales move in opposite directions in more than half the months, even with a lag of up to three months.

**Simple forecast to beat.** Overseas sales equal last month's.

---

## 462. Galaxy Digital (GLXY) — data-centre leasing revenue
*Exposure: Weak. Lead: Useful (about 27 days).*

**Data to collect.** The building timeline for the Helios campus in Texas from Epoch AI data centres, where it is listed as 'Coreweave Helios', satellite images from Copernicus Browser, and Galaxy's quarterly data-centre leasing revenue.

**Build steps.**
1. Download the tracker file and pull the Helios rows.
2. In Copernicus Browser, save one clear image of the campus every fortnight.
3. For each later phase, note the date its buildings and substations look complete.
4. Type in leasing revenue for every quarter since it began in 2026, which is under four. It is a small slice of a company whose results swing with crypto markets.
5. Mark the quarter each phase looks finished and see whether leasing revenue steps up then or the quarter after.

**First one-day test.** Line up the images for Q3 2026 with the $79.1m reported.

**What would prove it wrong.** A phase looks finished, but leasing revenue does not rise in that quarter or the next.

**Simple forecast to beat.** Leasing revenue equals last quarter's.

---

## 466. Sao Martinho (SMTO3) — sugarcane crushed
*Exposure: Strong. Lead: Useful (about 40 days, plus a seasonal lead).*

**Data to collect.** Greenness of the cane fields around its four mills from NASA GLAM, back to 2000, with USDA Crop Explorer as a visual check, rainfall from Open-Meteo, finer field images from NASA Harmonized Landsat Sentinel-2, and the cane crushed (milled) each quarter and each April to March season.

**Build steps.**
1. Find the four mills and draw an area around each.
2. Download the greenness series for those areas from NASA GLAM.
3. Average it over the growing months and compare with the same weeks in past years.
4. Add rainfall from Open-Meteo, which is free for non-commercial use only.
5. Fit season crush to both, leaving the finer images for later.

**First one-day test.** Chart growing-season greenness against the season crush for as many seasons as the company reports.

**What would prove it wrong.** Greenness explains less than a third of the season-to-season movement in crush.

**Simple forecast to beat.** The company's own guidance, about 22.8 million tonnes for 2026/27.

---

## 469. CapitaLand Integrated Commercial Trust (C38U) — quarterly shopper traffic change
*Exposure: Weak. Lead: Useful (about 29 days).*

**Data to collect.** Live counts of free parking spaces at the trust's Singapore malls from LTA DataMall (Singapore) and data.gov.sg, and the quarterly change in shopper traffic and tenant sales the trust reports.

**Build steps.**
1. Register for the free LTA DataMall (Singapore) key.
2. List the trust's malls and find which car parks appear in each feed.
3. Start a log now: save free spaces every few minutes, since neither feed keeps history.
4. Convert to occupancy (the share of spaces filled) and average over opening hours by day, then by quarter.
5. After a year, compare the year-on-year change in occupancy with reported traffic change.

**First one-day test.** Check how many of the trust's malls are in the feeds and log one full day.

**What would prove it wrong.** Fewer than half the malls are covered, or after a year of logging the occupancy change has the wrong sign against the reported traffic change in most quarters.

**Simple forecast to beat.** Traffic change equals last quarter's change.

---

## 482. Dino Polska (DNP) — store count and openings
*Exposure: Strong. Lead: Useful (about 37 days).*

**Data to collect.** The weekly list of Dino stores from All The Places (an open project that already collects Dino's store finder), a cross-check count from Overpass Turbo (a query tool for the open street map), and the company's store count (3,283) and quarterly openings (108 in Q3 2026).

**Build steps.**
1. Download the latest All The Places build and count the Dino rows.
2. Start a log now by saving each weekly build; how far back the archive goes is unverified.
3. Subtract the first week's count from the last week's for each quarter.
4. Run a Dino shop query in Overpass Turbo each month as a second count.
5. Treat any fall as a broken collector until several weeks agree.

**First one-day test.** Compare the latest build's count with the reported 3,283.

**What would prove it wrong.** The quarter's rise in listed stores differs from reported openings by more than 15 stores in the first two quarters logged.

**Simple forecast to beat.** Openings equal the same quarter last year.

---

## 484. Chipotle Mexican Grill (CMG) — comparable restaurant transactions
*Exposure: Strong. Lead: Useful (about 28 days).*

**Data to collect.** The live busyness bar against the usual level for that hour from Google Maps popular times at a fixed sample of about 100 restaurants, drawn from the All The Places list, with BestTime as a small cross-check, and Chipotle's quarterly comparable restaurant transactions (visits at restaurants open over a year).

**Build steps.**
1. Download the Chipotle list from All The Places and pick about 100 at random.
2. Start a log now: at the same lunch and dinner hours each week, read by hand whether each restaurant's live bar is above or below its usual level.
3. Record the share above usual each week.
4. Average over the quarter.
5. Spend the few free BestTime credits on ten restaurants.

**First one-day test.** Read 20 restaurants at one lunch hour and time how long it takes.

**What would prove it wrong.** After four logged quarters, the share above usual moves opposite to reported transactions in two or more.

**Simple forecast to beat.** Transaction growth equals last quarter's, +0.8% in Q3 2026.

---

## 486. APR Corp (278470) — quarterly overseas revenue
*Exposure: Medium. Lead: Short (about 15 days).*

**Data to collect.** South Korea's monthly export value of cosmetics to the US and Europe from Korea Customs Service trade data, the monthly headline from Korea trade ministry releases, and APR's quarterly overseas revenue.

**Build steps.**
1. Download monthly cosmetics exports by destination. The site is mostly in Korean, so use a browser translator.
2. Sum the US and Europe values by quarter.
3. Type in APR's overseas revenue for about 10 quarters.
4. Divide APR's revenue by the national export total to get its share each quarter.
5. Forecast with the national total times the share, extended along its recent trend, because APR has been growing far faster than the category.

**First one-day test.** Compute the share for every quarter available and see whether it rises smoothly.

**What would prove it wrong.** APR's share changes by more than a fifth between consecutive quarters, so the national figure cannot anchor a forecast.

**Simple forecast to beat.** Overseas revenue equals last quarter's.

---

## 489. Tesla (TSLA) — quarterly vehicle deliveries
*Exposure: Medium. Lead: Little or none (about 2 days for the full quarter; weekly running count).*

**Data to collect.** Daily Dutch registrations of Tesla models from RDW open data (Netherlands), other European countries from EU-EVs, monthly German registrations from KBA new registrations (Germany), weekly Chinese insurance registrations relayed by CnEVPost, and Tesla's quarterly deliveries (486,532 in Q3 2026).

**Build steps.**
1. Download Tesla registrations by day from RDW open data (Netherlands).
2. Copy by hand the unofficial weekly Chinese figures from CnEVPost and country totals from EU-EVs.
3. Download the monthly German file.
4. Build a running weekly total and compare with the same weeks a year earlier.
5. Fit quarterly deliveries growth to the growth in that total.

**First one-day test.** Plot the Dutch and German quarterly totals against deliveries for 20 quarters. The use is a running check during the quarter, not a forecast.

**What would prove it wrong.** The running total at week ten gets the direction of year-on-year deliveries growth wrong in more than 40% of quarters.

**Simple forecast to beat.** Deliveries equal the same quarter last year.
