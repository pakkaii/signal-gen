## Port of Tauranga (POT) — half-year container volume and trade tonnes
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

## Genting Singapore (G13) — quarterly revenue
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

## Suzano (SUZB3) — quarterly pulp sales volume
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

## Hexcel (HXL) — quarterly commercial aerospace sales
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

## American Airlines (AAL) — average fuel price per gallon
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

## Compass (COMP) — quarterly total transactions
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

## Subaru (7270) — quarterly consolidated unit sales and revenue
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

## Booking Holdings (BKNG) — quarterly room nights booked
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

## Norwegian Cruise Line (NCLH) — quarterly net yield growth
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

## Cirrus Aircraft (2507) — half-year aircraft deliveries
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

## Toast (TOST) — quarterly gross payment volume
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

## Carnival Corporation (CCL) — customer deposits and booking volumes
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

## Huntington Ingalls (HII) — new contract awards in the quarter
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

## Whitehaven Coal (WHC) — quarterly managed coal sales and realised price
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

## Ubisoft (UBI) — quarterly net bookings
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

## Orsted (ORSTED) — quarterly offshore generation and wind speed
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

## Capcom (9697) — launch-quarter unit sales of a new game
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

## Kioxia Holdings (285A) — quarterly revenue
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

## Pop Mart (9992) — quarterly revenue growth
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

## Ryanair (RYA) — monthly passengers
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

## MMG (1208) — quarterly Las Bambas copper production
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

## Six Flags (FUN) — quarterly attendance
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

## Textron (TXT) — quarterly jet and turboprop deliveries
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

## Klaviyo (KVYO) — customer count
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

## Deere (DE) — Production & Precision Agriculture net sales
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

## 3i Group (III) — net new stores at Action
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

## Nebius Group (NBIS) — quarterly revenue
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

## CapitaLand Integrated Commercial Trust (C38U) — quarterly shopper traffic change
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
