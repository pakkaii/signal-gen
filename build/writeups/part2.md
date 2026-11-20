## Vale (VALE3) — quarterly iron ore sales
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

## Suburban Propane (SPH) — retail propane gallons sold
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

## Maximus (MMS) — U.S. Federal Services segment revenue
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

## Cal-Maine Foods (CALM) — selling price per dozen and net sales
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

## Recruit Holdings (6098) — HR Technology segment revenue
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

## Samyang Foods (003230) — quarterly overseas sales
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

## PACCAR (PCAR) — quarterly truck deliveries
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

## e.l.f. Beauty (ELF) — quarterly net sales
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

## J.B. Hunt (JBHT) — quarterly intermodal loads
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

## Cheniere Energy (LNG) — LNG cargoes exported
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

## GrainCorp (GNC) — grain received for the season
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

## Airbnb (ABNB) — quarterly nights and seats booked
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

## CoreWeave (CRWV) — active power and revenue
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

## SK hynix (000660) — quarterly revenue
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

## Nexon (3659) — revenue from Western PC and console games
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

## Venture Global (VG) — LNG cargoes exported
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

## Sonos (SONO) — quarterly revenue and gross margin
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

## Fanuc (6954) — quarterly orders received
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

## MongoDB (MDB) — Atlas revenue growth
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

## Dino Polska (DNP) — store count and openings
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

## Aena (AENA) — monthly passengers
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

## Mission Produce (AVO) — avocado volume and price per pound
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

## SQM (SQM) — quarterly lithium sales volume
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

## Fortescue (FMG) — quarterly iron ore shipments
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

## Singapore Airlines (C6L) — monthly passengers and load factor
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

## Tesla (TSLA) — quarterly vehicle deliveries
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

---

## China Steel (2002) — monthly steel shipments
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

## BYD (1211) — monthly overseas sales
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
