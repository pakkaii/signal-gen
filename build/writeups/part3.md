## ADP (ADP) — US pays per control growth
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

## Carvana (CVNA) — retail units sold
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

## Mid-America Apartment (MAA) — new-lease and blended lease rate growth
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

## Helmerich & Payne (HP) — average active rigs, North America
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

## Wyndham Hotels (WH) — US RevPAR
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

## ZIM (ZIM) — average freight rate per TEU and revenue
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

## Rio Tinto (RIO) — Pilbara iron ore shipments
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

## Boeing (BA) — Commercial Airplanes revenue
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

## Krafton (259960) — PC platform revenue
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

## Roblox (RBLX) — daily active users, hours and bookings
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

## Greggs (GRG) — like-for-like sales growth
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

## Block (XYZ) — Square gross payment volume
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

## Daimler Truck (DTG) — Trucks North America unit sales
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

## Whitbread (WTB) — Premier Inn UK sales and RevPAR growth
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

## Nintendo (7974) — Switch 2 console unit sales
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

## J D Wetherspoon (JDW) — like-for-like sales growth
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

## AutoZone (AZO) — domestic same-store sales growth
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

## Hyundai Motor (005380) — monthly global vehicle sales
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

## Nike (NKE) — Nike Brand footwear revenue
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

## Dutch Bros (BROS) — new shop openings and total shops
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

## Applied Digital (APLD) — data-centre hosting revenue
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

## Oriental Land (4661) — half-year park attendance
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

## TUI (TUI1) — quarterly customer volumes and revenue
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

## Jet2 (JET2) — half-year flown passengers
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

## APR Corp (278470) — quarterly overseas revenue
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

## Vail Resorts (MTN) — season-to-date skier visits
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

## Nanjing Iron & Steel (600282) — quarterly steel output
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

## Galaxy Digital (GLXY) — data-centre leasing revenue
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
