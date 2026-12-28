# Build pathways, batch 3: the re-admitted and newly named ideas

These 85 ideas were added under the rule that only ideas needing paid data, an unlisted company or something impossible with free data are rejected. Most were once rejected, so most are weak on purpose: 55 are flagged Weak on exposure and 21 have little or no lead. Read the flag line under each heading before anything else.

- The number before each heading is the idea's current rank in `ideas.csv`.
- **Exposure** is how much of the company the signal speaks to. **Lead** is how far ahead of the company's own first disclosure it runs.
- Where lead is "Little or none", the pathway is a running check or an after-the-fact explanation, not a forecast.
- Thresholds under "What would prove it wrong" are method choices, not facts.

## The seven with Strong exposure

Melco Resorts, ASML, Antofagasta, Saudi Aramco, Shake Shack, Wingstop and Vinh Son - Song Hinh Hydropower. Of these, Melco, Shake Shack, Wingstop and Vinh Son - Song Hinh also have a Useful lead; the hydropower idea needs heavy image processing and its shares are thinly traded.

---

## 62. Melco Resorts (MLCO) — Macau property revenue
*Exposure: Strong. Lead: Useful (about 34 days).*
*Sources: Macau monthly gaming statistics.*

**Data to collect.** Monthly Macau gross gaming revenue (casino winnings before costs) from the regulator's archive; Melco's quarterly operating revenue for City of Dreams, Studio City, Altira and Mocha.

**Build steps.**
1. Copy the monthly market table from 2010 into a sheet.
2. Sum by calendar quarter.
3. Add Melco's four Macau lines (about $959 million in Q3 2026) and divide by the market total.
4. Forecast with the market total times the average share of the last four quarters.
5. Track the share's trend, and lean the forecast down if it is falling.

**First one-day test.** Compute the share for 2023 onward and see how far it moves between quarters.

**What would prove it wrong.** The share moves by more than a tenth of its own level in most quarters; in Q3 2026 City of Dreams fell $106.4 million on a year earlier.

**Simple forecast to beat.** Macau revenue equals last quarter's.

---

## 68. CTS Eventim (EVD) — ticketing revenue
*Exposure: Medium. Lead: Long (about 42 days).*
*Sources: Google Trends; Tranco list.*

**Data to collect.** Weekly search interest in the Eventim name from 2004, the daily popularity rank of its ticket websites from 2018, and quarterly Ticketing segment revenue (EUR 235.4m in Q3 2026).

**Build steps.**
1. Download the search series in a single query.
2. Download the daily rank list and pull out the company's domains.
3. Average both by quarter and take the change on a year earlier.
4. Fit Ticketing revenue growth to each.
5. Repeat using the median week, to damp on-sale spikes.

**First one-day test.** Chart quarterly search against Ticketing revenue since 2018.

**What would prove it wrong.** The fit depends on two or three quarters with a big stadium tour on sale, and vanishes when those are removed.

**Simple forecast to beat.** Ticketing revenue grows at last quarter's rate (11.5%).

---

## 69. CarMax (KMX) — used unit sales and profit per car
*Exposure: Medium. Lead: Useful (about 21 days).*
*Sources: Manheim Used Vehicle Value Index; CarGurus price trends.*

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

## 76. Alphabet (GOOGL) — Google Search and other revenue
*Exposure: Weak. Lead: Useful (about 28 days).*
*Sources: StatCounter Global Stats.*

**Data to collect.** StatCounter's daily search engine share, worldwide and for the United States, on desktop and mobile, its AI chatbot referral share, and Alphabet's quarterly Search and other revenue (63,350 million dollars in July to September 2026).

**Build steps.**
1. Download the CSV files from 2015 onward.
2. Average Google's share over each quarter.
3. Compute the change in share against a year earlier.
4. Compare that change with search revenue growth in the same quarter.
5. Add the chatbot referral share as a second line.

**First one-day test.** Complete steps 1 to 4 for the worldwide series and count how often the two move the same way.

**What would prove it wrong.** Share changes stay within a fraction of a point while revenue growth swings between 12% and 19%, so share explains nothing.

**Simple forecast to beat.** Search revenue grows at last quarter's rate.

---

## 107. Saudi Aramco (2222) — crude production
*Exposure: Strong. Lead: Short (0 to 20 days).*
*Sources: JODI Oil; OPEC Monthly Oil Market Report.*

**Data to collect.** Saudi monthly crude output from the JODI database and from the secondary-source table in OPEC's monthly report, and the company's quarterly production from its interim reports.

**Build steps.**
1. Download the JODI file and keep Saudi production.
2. Copy by hand the Saudi line from each OPEC monthly report, since the site blocks automated readers.
3. Average each by quarter.
4. Note the date each month's figure appeared, to learn the true lead.
5. Compare with the company's reported quarterly figure.

**First one-day test.** For the last four quarters, check whether the OPEC table had the final month before the results date (3 Nov 2026 for Q3).

**What would prove it wrong.** The final month always arrives after the results, leaving no lead. Then the use is a running check and an after-the-fact explanation, not a forecast.

**Simple forecast to beat.** Production equals the announced OPEC quota for the quarter.

---

## 121. Crocs (CROX) — quarterly revenue
*Exposure: Medium. Lead: Useful (about 29 days).*
*Sources: TikTok Creative Center top ads; Google Trends; Pinterest Trends.*

**Data to collect.** Google Trends for Crocs and HEYDUDE as topics, worldwide and for the United States, from 2015; Pinterest Trends for the same terms; a weekly note of either brand in TikTok's top adverts; and quarterly revenue by brand (873 million and 170 million dollars in July to September 2026).

**Build steps.**
1. Download both brands in one Google Trends query so the scales match.
2. Average by quarter and compute the change against a year earlier.
3. Do the same for the United States alone.
4. Fit each brand's revenue growth to its search growth.
5. Add the Pinterest and TikTok notes as a tie-breaker.

**First one-day test.** Complete steps 1 to 4 for the Crocs brand and count same-direction quarters.

**What would prove it wrong.** Search and revenue growth point the same way in fewer than 60% of quarters.

**Simple forecast to beat.** The middle of the company's own guidance for the quarter.

---

## 181. Royal Caribbean (RCL) — customer deposits and net yield
*Exposure: Medium. Lead: Useful (about 27 days).*
*Sources: Google Trends; CruiseMapper.*

**Data to collect.** Weekly search interest in the group's cruise brands from 2004, downloaded in a single query so the values are comparable; quarter-end customer deposits, the money paid for future cruises ($6.03bn at 30 Sep 2026); and a hand-kept note of idle ships or skipped ports from the cruise tracker.

**Build steps.**
1. Download the search series for all brands together.
2. Average by quarter and take the change on a year earlier.
3. Copy deposit growth for each quarter.
4. Fit deposit growth to search growth.
5. Read the cruise tracker by hand once a month and note disruptions. Do not collect it automatically.

**First one-day test.** Chart search growth against deposit growth for the last twelve quarters.

**What would prove it wrong.** Search growth and deposit growth have no steady relation, or the search series changes shape each time it is downloaded.

**Simple forecast to beat.** Deposits grow at last quarter's rate (7.7%).

---

## 182. SoFi Technologies (SOFI) — members and products added
*Exposure: Medium. Lead: Short (about 12 days).*
*Sources: CFPB Consumer Complaint Database.*

**Data to collect.** All complaints naming SoFi in the CFPB Consumer Complaint Database, with date received and product, and SoFi's quarterly members and products added (1.2 million and 2.2 million in July to September 2026).

**Build steps.**
1. Download the complaint file and filter to SoFi's company names.
2. Count complaints by quarter received and by product.
3. Divide by members at the start of the quarter to get complaints per million members.
4. Fit members added to the complaint count, then to the count with outage weeks removed.
5. Wait about 15 days after quarter end before reading the last month.

**First one-day test.** Do steps 1 to 3 from 2021 and chart complaints beside members added.

**What would prove it wrong.** The largest jumps in complaints fall in quarters with ordinary member growth.

**Simple forecast to beat.** Members added equal last quarter's.

---

## 183. Vertu Motors (VTU) — like-for-like vehicle volumes
*Exposure: Medium. Lead: Short (about 40 days on paper, less in practice).*
*Sources: SMMT car registrations (UK); Auto Trader Retail Price Index (UK).*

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

## 189. IMAX (IMAX) — IMAX global box office
*Exposure: Weak. Lead: Useful (about 36 days).*
*Sources: The Numbers; Box Office Mojo.*

**Data to collect.** Worldwide box office by film and quarter from The Numbers and Box Office Mojo, copied by hand; the list of films released on IMAX screens; IMAX's quarterly global box office ($712 million in Q3 2026).

**Build steps.**
1. List each quarter's IMAX releases from the company's past results.
2. Copy each film's worldwide takings within the quarter.
3. Divide IMAX's reported box office by that total to get its slice each quarter.
4. Where the company names a film's IMAX takings, record the slice for that film type.
5. Forecast with the quarter's film total times the average slice.

**First one-day test.** Compute the slice for the last 12 quarters and see how widely it swings.

**What would prove it wrong.** The slice swings by more than a third between quarters, as when The Odyssey alone gave $538 million.

**Simple forecast to beat.** IMAX box office equals the same quarter a year earlier.

---

## 192. OUTFRONT Media (OUT) — transit advertising revenue
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: MTA ridership (New York).*

**Data to collect.** Daily New York subway and bus ridership from the state open-data portal from 2020, and OUTFRONT's quarterly transit segment revenue ($135.3m of $511.1m in Q3 2026).

**Build steps.**
1. Download the daily ridership file.
2. Sum by quarter and take the change on a year earlier.
3. Copy transit revenue growth for each quarter from the earnings releases.
4. Fit revenue growth to ridership growth.
5. Forecast in the first week after quarter end.

**First one-day test.** Chart the two growth series for the last twelve quarters.

**What would prove it wrong.** Quarters like Q3 2026, when transit revenue rose 20.4% on higher prices per display and World Cup adverts, are the rule. Ridership is only one driver of advertising rates, and New York is only part of the segment.

**Simple forecast to beat.** Transit revenue grows at the same rate as in the previous quarter.

---

## 217. Shake Shack (SHAK) — new Shack openings
*Exposure: Strong. Lead: Useful (30 to 36 days).*
*Sources: All The Places; NYC restaurant inspection results.*

**Data to collect.** The weekly All The Places file for Shake Shack, New York City's inspection dataset from the city open data portal, and reported openings each quarter (21 company-operated and 16 licensed in the quarter to 30 Sep 2026).

**Build steps.**
1. Download the weekly file and list every address.
2. Save a dated copy every week.
3. At quarter end, list addresses that were not there at the previous quarter end.
4. In the city file, filter to Shake Shack and note sites not yet inspected, which are about to open.
5. Compare the count of new addresses with reported openings.

**First one-day test.** Count US locations in this week's file against the company's figure of over 480.

**What would prove it wrong.** New addresses in the file miss reported openings by more than five in a quarter, or international sites turn out to be missing.

**Simple forecast to beat.** The company's own yearly opening guidance less openings so far.

New York City is about 26 sites, so the city file is only a cross-check.

---

## 223. Wingstop (WING) — net new restaurants
*Exposure: Strong. Lead: Useful (25 to 32 days).*
*Sources: All The Places; Wisconsin franchise search.*

**Data to collect.** The weekly All The Places file for Wingstop, the yearly franchise disclosure document from the Wisconsin franchise search, and Wingstop's net new restaurants each quarter (76 in the quarter to 26 Sep 2026, total 3,331).

**Build steps.**
1. Download the latest weekly file and count locations by country.
2. Save a dated copy every week from now on.
3. At each quarter end, subtract the count at the previous quarter end.
4. Check three weeks either side for a sudden drop that signals a broken scraper.
5. Once a year, compare with the openings and closures table in the franchise document.

**First one-day test.** Count US locations in this week's file and compare with the 2,787 US restaurants reported at 26 Sep 2026.

**What would prove it wrong.** The file's count differs from the reported total by more than 3%, or its quarterly change misses the reported figure by more than 15 restaurants.

**Simple forecast to beat.** The company's own guidance (440 to 450 net new units for 2026) less openings so far.

---

## 227. Avolta (AVOL) — organic growth in airport retail
*Exposure: Medium. Lead: Useful (about 28 days).*
*Sources: TSA passenger volumes; Eurocontrol performance data; IATA economics reports.*

**Data to collect.** Daily US airport screenings, copied by hand because the site refuses automated readers; daily departures at European airports; the airline body's monthly passenger report, read as a later check; and Avolta's organic growth (sales growth without currency and acquisitions) by region.

**Build steps.**
1. Sum US screenings and European departures by quarter.
2. Take each one's change on a year earlier.
3. Weight them by regional turnover (North America 26%; Europe, Middle East and Africa 56%).
4. Fit regional organic growth to traveller growth.
5. Forecast group organic growth early in the following month.

**First one-day test.** Compare US screenings growth with North American organic growth (+2.3% in Q3 2026) for eight quarters.

**What would prove it wrong.** The gap between sales growth and traveller growth changes sign from quarter to quarter. Spend per passenger matters as much as passenger numbers.

**Simple forecast to beat.** Organic growth equals last quarter's (+4.6%).

---

## 230. Dexcom (DXCM) — quarterly revenue
*Exposure: Medium. Lead: Little or none (0 days).*
*Sources: openFDA.*

**Data to collect.** Counts of device problem reports for Dexcom sensors from the openFDA device event API, by event date and by date received, and Dexcom's quarterly revenue (about USD 1.34bn in Q3 2026, USD 969.8m in the US).

**Build steps.**
1. Query the API for reports where the maker is Dexcom, by month from 2015.
2. Sum by calendar quarter.
3. Compare the yearly change in reports with the yearly change in US revenue.
4. Mark quarters with a recall or a new sensor launch.
5. Measure how long after a quarter ends its count stops growing.

**First one-day test.** Pull monthly counts for the last three years and plot them against US revenue.

**What would prove it wrong.** Reports per dollar of revenue swing by more than a quarter from one year to the next, which shows reporting practice is driving the count.

**Simple forecast to beat.** Revenue grows at last quarter's yearly rate, or the midpoint of company guidance.

Because a quarter's reports are not complete until Dexcom has reported, this is a running check, not a forecast.

---

## 238. Lyft (LYFT) — rides and active riders
*Exposure: Medium. Lead: Useful (about 35 days).*
*Sources: Google Trends; Apple RSS feed generator.*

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

## 247. Texas Instruments (TXN) — quarterly revenue
*Exposure: Medium. Lead: Little or none (the industry figure arrives 13 days after the company reports).*
*Sources: WSTS; SIA global sales report; ESIA.*

**Data to collect.** The free WSTS Historical Billings Report (monthly chip sales by region from 1986), the SIA monthly release, ESIA's European figures, and the company's quarterly revenue (6,055 million dollars in July to September 2026).

**Build steps.**
1. Download the WSTS report and sum sales by calendar quarter.
2. Add the company's quarterly revenue beside it.
3. Compute both growth rates against a year earlier.
4. Use the first two months of a quarter, known before the company reports, as a running check on its guidance.

**First one-day test.** Chart the two growth rates for 2015 onward and mark where they part.

**What would prove it wrong.** The two growth rates differ by more than ten points in most recent quarters, as in September 2026 (market up 146.8%, company up 28%).

**Simple forecast to beat.** The middle of the company's own guidance range.

Because the company reports first, this is an after-the-fact explanation of the cycle, not a forecast.

---

## 250. Alstom (ALO) — order intake
*Exposure: Weak. Lead: Short (19 to 48 days on paper).*
*Sources: TED.*

**Data to collect.** Contract award notices naming Alstom from TED since 2015, Alstom's own order press releases, and reported order intake each quarter (EUR 11.0bn in the six months to 30 Sep 2026).

**Build steps.**
1. Search award notices for Alstom and its subsidiaries through the search page or the API.
2. Record award date, buyer, country and value where given.
3. Sum by Alstom's quarters, which end in June, September, December and March.
4. Mark each award as already announced by Alstom or not.
5. Compare the totals with reported order intake.

**First one-day test.** For the six months to 30 Sep 2026, list the awards and check how many Alstom had announced the same day.

**What would prove it wrong.** Nearly every large award was already in a company press release, or more than half the notices carry no value. Both are likely.

**Simple forecast to beat.** Add up the orders Alstom announced in its own press releases during the quarter.

---

## 251. Delta Air Lines (DAL) — domestic passenger revenue
*Exposure: Weak. Lead: Short (about 8 days).*
*Sources: TSA passenger volumes; BLS data.*

**Data to collect.** Daily US airport screenings from 2019, copied by hand because the site refuses automated readers; the monthly airline fare index from the labour statistics office; and Delta's quarterly domestic passenger revenue ($10,594m in Q3 2026).

**Build steps.**
1. Copy the screening table into a sheet each week.
2. Sum by quarter and take the change on a year earlier.
3. Add the fare index change for the first two months of the quarter.
4. Fit Delta's domestic revenue growth to screenings growth plus fare growth.
5. Forecast on the first day after quarter end.

**First one-day test.** Line up eight quarters of screenings growth against Delta's domestic revenue growth and look at the gap.

**What would prove it wrong.** The gap is as large as in Q3 2026, when revenue rose about 16% on flat capacity. One national total cannot be split by airline, so a wide gap means it says little about Delta.

**Simple forecast to beat.** The growth rate Delta guided to at its previous results.

---

## 254. On Holding (ONON) — quarterly net sales
*Exposure: Weak. Lead: Long (about 41 days).*
*Sources: StockX; Google Trends.*

**Data to collect.** Weekly Google Trends for On running shoes in the US, Germany, the UK and Japan; resale and shop prices for five limited releases from StockX, read by hand; quarterly net sales and the direct share (42.2% in Q3 2026).

**Build steps.**
1. Pick search terms that exclude the ordinary word, such as the names of its best-known models.
2. Export all terms in one query so the scale is shared.
3. Compute the year-on-year search change by quarter.
4. Fit net sales growth, and direct sales growth separately, to that change.
5. Once a month, copy by hand the last sale price of the five releases.

**First one-day test.** Check whether search growth slowed in Q3 2026, when net sales grew 17.2%.

**What would prove it wrong.** Search change is no closer than the simple forecast over the roughly 20 quarters since listing.

**Simple forecast to beat.** Net sales growth equals last quarter's.

---

## 256. SD Guthrie (SDG) — palm fruit production
*Exposure: Weak. Lead: Long (over 70 days).*
*Sources: NOAA ENSO Diagnostic Discussion; Open-Meteo; World Bank Pink Sheet.*

**Data to collect.** Monthly rainfall from Open-Meteo for points on the company's estates in Malaysia, Indonesia and Papua New Guinea, the monthly NOAA El Nino discussion, palm oil prices from the World Bank Pink Sheet, and quarterly fresh fruit bunch production (4.2 million tonnes in the first half of 2026).

**Build steps.**
1. Check Open-Meteo's terms; paid use may be needed for trading.
2. Pick ten estate locations from the annual report.
3. Download monthly rainfall from 2015 and mark months well below normal.
4. Set production in each quarter against rainfall six to ten months earlier.
5. Add the El Nino state as a yes or no flag.

**First one-day test.** Check whether the 2015 to 2016 and 2023 to 2024 El Nino events were followed by lower production two to three quarters later.

**What would prove it wrong.** Production after dry spells is no lower than normal once replanting is allowed for.

**Simple forecast to beat.** Production equals the same quarter a year earlier.

---

## 257. Vistra (VST) — Texas generation and power price
*Exposure: Weak. Lead: Useful (about 35 days).*
*Sources: GridStatus; EIA open data.*

**Data to collect.** Hourly Texas grid prices, demand and output by fuel through the GridStatus open-source library or the EIA API, and the company's quarterly Texas generation by fuel (16,499 GWh gas and 7,735 GWh coal in Q3 2026).

**Build steps.**
1. Get a free EIA key and pull hourly Texas gas and coal generation.
2. Sum by quarter.
3. Divide the company's Texas gas and coal output by the grid totals to get its share.
4. Forecast generation as grid total times the average share of the last four quarters.
5. Treat the realised price separately: with about 100% of 2026 output sold ahead, start from last quarter's.

**First one-day test.** Compute the share series for the last twelve quarters and see how steady it is.

**What would prove it wrong.** The share jumps with plant outages and acquisitions more than the grid total moves.

**Simple forecast to beat.** Generation equals the same quarter a year earlier.

---

## 258. Warner Music (WMG) — recorded music streaming revenue
*Exposure: Weak. Lead: Long (about 50 days).*
*Sources: Spotify Charts; Kworb.*

**Data to collect.** Daily Spotify chart streams by song, from Spotify Charts with a free account or from Kworb's tables; the label behind each song, looked up by hand; Warner's quarterly recorded music streaming revenue ($1,056 million in the latest quarter).

**Build steps.**
1. Save the global top 200 once a week.
2. Tag each song as Warner (Atlantic, Warner Records, Elektra and others) or not.
3. Compute Warner's share of chart streams per quarter.
4. Compare the yearly change in that share with streaming revenue growth.
5. Keep a list of tagged songs so each week takes minutes.

**First one-day test.** Tag one week's top 200 from each of the last eight quarters and compare Warner's share with reported growth.

**What would prove it wrong.** Chart share falls while streaming revenue grows 13%, because price rises and older songs drive the figure.

**Simple forecast to beat.** Streaming revenue grows at last quarter's yearly rate.

---

## 261. Ferrovial (FER) — US managed-lanes traffic and tolls
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: FHWA Traffic Volume Trends.*

**Data to collect.** The monthly national estimate of miles driven in the US from 1970, and Ferrovial's quarterly transactions and revenue per transaction on each of its managed lanes (tolled express lanes beside free motorways), such as NTE, LBJ and I-66.

**Build steps.**
1. Copy the national year-on-year change in miles driven for each month.
2. Average by quarter.
3. Copy each road's change in transactions from the company's results.
4. Chart the two side by side for every road.

**First one-day test.** Do it for the first nine months of 2026, when transactions fell 2.2% on NTE and rose 7.0% on I-66.

**What would prove it wrong.** The roads move in different directions in the same quarter, as they did in 2026, so one national number cannot describe them.

**Simple forecast to beat.** Each road's transactions grow at last quarter's rate.

The traffic report runs about two months behind and the company reports at 27 days, so the use is an after-the-fact explanation, not a forecast.

---

## 262. Ford Motor (F) — quarterly warranty cost
*Exposure: Weak. Lead: Useful (about 28 days).*
*Sources: NHTSA datasets and APIs.*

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

## 263. Square Enix (9684) — HD games net sales
*Exposure: Weak. Lead: Long (about 42 days).*
*Sources: Famitsu sales (via Gematsu); Steam Charts.*

**Data to collect.** Weekly boxed-copy sales of Square Enix titles in Japan from the Famitsu posts on Gematsu; monthly average Steam players for its PC games from Steam Charts; quarterly net sales of HD games (console and PC games), which were 35.6 billion yen in the six months to 30 September 2026.

**Build steps.**
1. List Dragon Quest, Final Fantasy and other releases by quarter.
2. Sum Japanese boxed units per quarter, crediting the source.
3. Sum Steam average players per quarter.
4. Turn the half-year figures the company gives into single quarters by subtraction.
5. Compare the direction of both signals with HD games sales.

**First one-day test.** For the last eight quarters, mark each as up or down for boxed units, Steam players and HD sales, and count agreements.

**What would prove it wrong.** Agreement in fewer than six of ten quarters, which is likely when a release sells mainly as console downloads abroad.

**Simple forecast to beat.** HD games sales equal the average of the last four quarters.

---

## 318. Persimmon (PSN) — completions and average selling price
*Exposure: Medium. Lead: Little or none (0 days).*
*Sources: UK Price Paid Data; Rightmove House Price Index (UK).*

**Data to collect.** UK Price Paid Data yearly files with the new-build flag, Rightmove's monthly asking price, and Persimmon's completions and average selling price each half year (5,189 at GBP 285,752 in the six months to 30 Jun 2026).

**Build steps.**
1. Download the yearly files from 2010.
2. Keep rows flagged as new build.
3. Count sales and take the average price by half year.
4. Compare yearly changes with Persimmon's completions and average price.

**First one-day test.** Download one year and count new-build sales by month to see how thin the most recent months are.

**What would prove it wrong.** New-build counts for a half year are still under 80% complete when Persimmon reports, or the market's price change differs from Persimmon's by more than three percentage points in most periods.

**Simple forecast to beat.** Completions equal the company's own guidance; price equals the last reported figure.

New-build sales register months late and the file does not name the builder, so this is an after-the-fact explanation, not a forecast.

---

## 319. Remy Cointreau (RCO) — Cognac division sales
*Exposure: Medium. Lead: Little or none for the last month; the first two months come ahead.*
*Sources: Eurostat Comext.*

**Data to collect.** Monthly French cognac exports by destination from Eurostat Comext, value and volume, from 1988, and Remy's quarterly Cognac division sales.

**Build steps.**
1. Find the product codes for cognac in the Comext code list.
2. Download French exports to China, the US and all other countries.
3. Sum by Remy quarter (its year ends 31 March).
4. Fit Cognac division sales to export value, with separate weights for China and the US.

**First one-day test.** Check whether exports to China jumped in July and August 2026, ahead of the 16.5% rise in Cognac sales reported on 28 October 2026.

**What would prove it wrong.** Two months of exports are no closer than the simple forecast, because larger rivals dominate the total.

**Simple forecast to beat.** Cognac sales growth equals last quarter's.

Use it as a running check: the full quarter's data arrives after the company's release.

---

## 325. Apple (AAPL) — quarterly iPhone revenue
*Exposure: Weak. Lead: Useful (about 23 days).*
*Sources: Taiwan MOPS; IDC smartphone market share; Counterpoint Research.*

**Data to collect.** Monthly sales of Taiwan-listed iPhone assemblers and parts makers from Taiwan MOPS (Hon Hai, Pegatron and Largan are the usual picks), quarterly phone shipments from IDC's free page, Counterpoint's free posts, and Apple's iPhone revenue (57.58 billion dollars in the quarter ended 26 Sep 2026).

**Build steps.**
1. Copy by hand each supplier's monthly sales for five years; the site blocks automated readers.
2. Sum the months that fall in each Apple quarter.
3. Compute growth against a year earlier for each supplier.
4. Fit iPhone revenue growth to supplier growth, and test whether a pure parts maker tracks better than the assemblers.
5. Check the fit with IDC's shipment estimate once it appears.

**First one-day test.** Do steps 1 to 3 for one parts maker and eight quarters.

**What would prove it wrong.** The fit breaks from 2024 onward, when supplier sales began to mix iPhones with AI servers.

**Simple forecast to beat.** iPhone revenue grows at the same rate as the same quarter last year.

---

## 326. Auto Trader Group (AUTO) — half-year revenue and revenue per retailer
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: Auto Trader Retail Price Index (UK); SMMT car registrations (UK).*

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

## 328. ChargePoint (CHPT) — ports under management
*Exposure: Weak. Lead: Useful (about 33 days).*
*Sources: Alternative Fueling Station Locator.*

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

## 329. Cognizant (CTSH) — revenue and headcount
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: US foreign labor disclosure data.*

**Data to collect.** The quarterly US foreign labor disclosure files for skilled-worker visa applications, filtered to Cognizant, and Cognizant's quarterly revenue and headcount (USD 5.664bn and 359,900 staff at 30 Sep 2026).

**Build steps.**
1. Download the disclosure files from 2015.
2. Keep rows where the employer name contains Cognizant.
3. Count certified applications and workers requested by quarter, split into new jobs and renewals.
4. Take the middle offered wage by quarter.
5. Compare yearly changes with North America revenue and with headcount.

**First one-day test.** Open the latest file and count Cognizant's applications against the same quarter a year earlier.

**What would prove it wrong.** Application counts and North America revenue growth move in opposite directions in more than a third of quarters, or changes in visa rules explain most of the swings.

**Simple forecast to beat.** The midpoint of the company's own quarterly revenue guidance.

Applications are not hires and the files arrive around or after the earnings release, so this is a running check on hiring intent and pay, not a forecast.

---

## 330. Douglas (DOU) — store sales and like-for-like
*Exposure: Weak. Lead: Long (about 43 days).*
*Sources: hystreet.*

**Data to collect.** Hourly passer-by counts from hystreet for German shopping streets with a Douglas shop, from 2018, and Douglas's quarterly store sales, like-for-like store sales and sales of the five-country segment that holds Germany.

**Build steps.**
1. Register for a free account and check the terms for commercial use.
2. List ten to twenty German streets that have a Douglas shop and a counter.
3. Download the counts by hand and sum them by Douglas quarter (the year ends 30 September).
4. Compute the year-on-year change per street, then take the middle value.
5. Fit like-for-like store sales to that change.

**First one-day test.** For the quarter to June 2026, see whether footfall fell on most streets, as like-for-like store sales fell 6.5%.

**What would prove it wrong.** Footfall and like-for-like store sales move in opposite directions in more than a third of the roughly 10 listed quarters.

**Simple forecast to beat.** Like-for-like change equals last quarter's.

---

## 332. Melia Hotels (MEL) — RevPAR in Spain
*Exposure: Weak. Lead: Short (up to about 30 days, from search only).*
*Sources: Eurocontrol performance data; Google Trends.*

**Data to collect.** Daily arrivals at Palma, Malaga, Tenerife and other Spanish holiday airports from 2016, search interest in the hotel brand, and Melia's quarterly revenue per available room (RevPAR).

**Build steps.**
1. Check the reuse notice, then download the monthly airport files.
2. Sum arrivals at the holiday airports by quarter.
3. Take the change on a year earlier.
4. Copy RevPAR growth from the company's own results, since press reports of it conflict.
5. Fit RevPAR growth to arrivals growth and search growth.

**First one-day test.** Compare summer arrivals growth at Palma with reported third-quarter growth for five years.

**What would prove it wrong.** RevPAR growth is several times arrivals growth in most years. Flights are not hotel guests, and room rates do most of the work.

**Simple forecast to beat.** RevPAR growth equals the previous quarter's.

---

## 333. Netflix (NFLX) — quarterly revenue
*Exposure: Weak. Lead: Short (about 14 days).*
*Sources: Netflix Top 10; Nielsen The Gauge.*

**Data to collect.** The weekly top ten lists with hours viewed, downloaded from Netflix; Netflix's monthly share of US television viewing from Nielsen's Gauge, read from the charts; quarterly revenue and the company's own forecast for it.

**Build steps.**
1. Download the full weekly lists since June 2021.
2. Sum hours viewed across all lists by quarter.
3. Copy the monthly US viewing share by hand, with attribution.
4. Compare the yearly change in each with revenue growth and with the gap between revenue and the company's forecast.

**First one-day test.** For about 21 quarters, check whether quarters with stronger top ten hours had revenue above the company's own forecast.

**What would prove it wrong.** No link between hours and the forecast gap, which is the likely result: revenue is monthly fees, and the Q3 2026 letter gives no member count or total hours to test against.

**Simple forecast to beat.** The company's own forecast ($13.4 billion for Q4 2026).

---

## 334. Novo Nordisk (NVO) — US obesity and diabetes sales
*Exposure: Weak. Lead: Little or none for the last month; the first two months come ahead.*
*Sources: Eurostat Comext.*

**Data to collect.** Monthly Danish exports of hormone-based medicines and insulin to the US from Eurostat Comext, value and weight, and Novo's quarterly US Operations sales.

**Build steps.**
1. Find the product codes for insulin and other hormone medicines in the Comext code list.
2. Download Danish exports to the US by month.
3. Sum by quarter, value and weight separately.
4. Compare with US Operations sales in the same quarter and one quarter later.

**First one-day test.** Chart 12 quarters of export value against US sales growth and look for any shared turning points.

**What would prove it wrong.** Exports swing by more than a quarter between quarters while US sales barely move (up 1% in Q3 2026), showing stock building and transfer pricing swamp demand.

**Simple forecast to beat.** US sales growth equals last quarter's.

Use it as a running check, not a forecast: September data arrives after the report of 4 November 2026.

---

## 335. Renault Group (RNO) — quarterly sales volumes
*Exposure: Weak. Lead: Short (about 25 days for two countries, about 5 for Europe).*
*Sources: ACEA figures; KBA new registrations (Germany); RDW open data (Netherlands).*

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

## 336. Safran (SAF) — LEAP engine deliveries
*Exposure: Weak. Lead: Little or none.*
*Sources: Airbus orders and deliveries; Boeing orders and deliveries.*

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

## 337. Southern Copper (SCCO) — smelted and refined copper
*Exposure: Weak. Lead: Short (15 to 20 days).*
*Sources: Sentinel-5P pollution maps; NASA FIRMS.*

**Data to collect.** Sulphur dioxide maps from Sentinel-5P over each smelter, hot spot detections from NASA FIRMS at the same points, and quarterly smelted and refined copper from the earnings releases (152,628 and 209,446 tonnes in Q3 2026).

**Build steps.**
1. Find the smelter locations in the annual report, since the quarterly release does not name them.
2. Note the monthly sulphur dioxide average over each site from 2018.
3. Compare each quarter only with the same quarter a year earlier.
4. Download hot spots near each site with a free key and count nights detected.
5. Flag quarters where both fall sharply.

**First one-day test.** Pick one known maintenance shutdown from past releases and see whether the gas and the hot spots both dropped.

**What would prove it wrong.** A known shutdown leaves no visible mark, or wind and season swamp the change.

**Simple forecast to beat.** Smelted copper equals last quarter's.

---

## 340. NetEase (NTES) — quarterly games revenue
*Exposure: Weak. Lead: Long (about 50 days).*
*Sources: Steam Charts; SullyGnome.*

**Data to collect.** Monthly average players from Steam Charts and monthly Twitch hours watched from SullyGnome for Marvel Rivals, Where Winds Meet, Naraka: Bladepoint and Once Human; NetEase's quarterly net revenue from games and related value-added services.

**Build steps.**
1. Copy each game's monthly player table by hand into a sheet.
2. Add the Twitch hours for the same months.
3. Sum both by calendar quarter.
4. Line up the yearly change in players with the yearly change in games revenue.
5. Keep the signal only as a nudge up or down on the simple forecast.

**First one-day test.** For the eight quarters since Marvel Rivals launched in December 2024, check whether Steam players and games revenue moved in the same direction.

**What would prove it wrong.** Direction matches in half the quarters or fewer, as in Q3 2026 when revenue fell 1.7% to RMB 22.9 billion on Chinese titles Steam cannot see.

**Simple forecast to beat.** Games revenue equals the same quarter a year earlier.

---

## 341. Sega Sammy (6460) — full-game unit sales
*Exposure: Weak. Lead: Useful (about 37 days).*
*Sources: Steam Charts; Famitsu sales (via Gematsu).*

**Data to collect.** Monthly average Steam players for Sega and Atlus games (Sonic, Like a Dragon, Persona, Total War, Football Manager); weekly boxed-copy sales in Japan from the Famitsu posts on Gematsu; Sega Sammy's quarterly full-game units and sales.

**Build steps.**
1. List the titles released in the last three years.
2. Copy monthly Steam players for each from Steam Charts.
3. Add up the weekly Japanese boxed sales of Sega titles for each quarter, crediting the source.
4. Compare the quarter's totals with reported new-title and back-catalogue units.
5. Flag quarters with a big release, where the signal should work best.

**First one-day test.** Check the six months to 30 September 2026, when new titles sold only 80,000 units: did Steam and the Japanese table also show almost nothing new?

**What would prove it wrong.** Steam players rise in quarters where reported units fall, because console downloads moved the other way.

**Simple forecast to beat.** Units equal the same quarter a year earlier, adjusted for the announced release list.

---

## 355. Antofagasta (ANTO) — realised copper price
*Exposure: Strong. Lead: Short (13 to 15 days).*
*Sources: LME warehouse stock reports; Trading Economics commodities; World Bank Pink Sheet.*

**Data to collect.** Monthly average copper prices from the World Bank Pink Sheet, the quarter-end price read by hand from Trading Economics, the direction of warehouse stocks read by hand from the LME page, and the realised price from the company's reports (USD 6.19 a pound in the first half of 2026).

**Build steps.**
1. Copy monthly copper prices from 2015 and average by half year and quarter.
2. Record the price on the last day of each period.
3. Take the realised price from each half-year and full-year report.
4. Fit realised price to the period average plus a share of the gap between the period-end price and the average.
5. Check whether the quarterly production report also states it.

**First one-day test.** Compare the period average with the realised price for the last ten half years.

**What would prove it wrong.** The gap between realised and average price is not explained by the period-end price.

**Simple forecast to beat.** Realised price equals the period's average market price.

---

## 364. Vinh Son - Song Hinh (VSH) — electricity output
*Exposure: Strong. Lead: Useful (about 25 days).*
*Sources: Copernicus Data Space APIs; Open-Meteo.*

**Data to collect.** Sentinel-1 radar and Sentinel-2 images of the three reservoirs through the Copernicus Data Space APIs, daily rainfall over their river basins from Open-Meteo, and quarterly electricity output and revenue from the financial statements (output fell nearly 44% in Q3 2026).

**Build steps.**
1. Draw a box round each reservoir.
2. For each pass, count water pixels to get surface area; radar works through cloud.
3. Average area by month and sum basin rainfall by month.
4. Fit quarterly output to area at the start of the quarter plus rainfall during it.
5. Keep within the free account's processing quota, and check Open-Meteo's terms.

**First one-day test.** Measure one reservoir by hand in the Copernicus Browser at the start of Q3 2025 and Q3 2026 and see whether the drop matches the fall in output.

**What would prove it wrong.** Output follows the grid operator's orders more than the water available.

**Simple forecast to beat.** Output equals the same quarter a year earlier.

---

## 369. Compagnie des Alpes (CDA) — leisure parks sales and skier-days
*Exposure: Medium. Lead: Useful (about 27 days).*
*Sources: Queue-Times; Open-Meteo.*

**Data to collect.** Ride waits from Queue-Times for Parc Asterix, the Walibi parks, Bellewaerde, Futuroscope and Familypark; daily snowfall and temperature from Open-Meteo at the main resorts (Val d'Isere, Tignes, Les Arcs, La Plagne); quarterly sales by division and skier-days.

**Build steps.**
1. Check the wait-time API terms and credit the site.
2. Average waits per park per quarter, same rides both years.
3. Pull winter snowfall and days above freezing for each resort; note the weather data is free for non-commercial use only.
4. Compare yearly change in waits with leisure parks sales.
5. Compare snow days with skier-days (14.2 million in the latest year).

**First one-day test.** Compare summer 2026 waits at Parc Asterix with the 3% fall in attendance the company reported.

**What would prove it wrong.** Waits rose while attendance fell, or skier-days ignore snowfall because passes are sold ahead.

**Simple forecast to beat.** Each division's sales equal the same quarter a year earlier plus 2%.

---

## 371. DraftKings (DKNG) — monthly unique payers and revenue
*Exposure: Medium. Lead: Useful (about 36 days).*
*Sources: Apple RSS feed generator; Google Trends.*

**Data to collect.** Daily US App Store rank of the DraftKings Sportsbook and Casino apps from Apple's feed, which keeps no history; US search interest in the brand from Google Trends; quarterly monthly unique payers (customers who paid in a month, 4.1 million in Q3 2026) and revenue.

**Build steps.**
1. Start a daily log of the app ranks today, within Apple's feed terms.
2. Download weekly search interest and save the file.
3. Average both by quarter.
4. Compare each quarter only with the same quarter a year earlier.
5. Fit the yearly change in payers to the yearly change in search.

**First one-day test.** Using search alone, test whether yearly change in interest matched the direction of payer growth over the last 12 quarters.

**What would prove it wrong.** Search growth and payer growth disagree in direction in more than four of 12 quarters.

**Simple forecast to beat.** Payers equal the same quarter a year earlier plus the latest yearly growth rate (about 13%).

---

## 376. Kuehne+Nagel (KNIN) — air tonnes and sea containers
*Exposure: Medium. Lead: Short (about 15 days).*
*Sources: WorldACD trends; IATA economics reports; Drewry World Container Index.*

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

## 381. Becle (CUERVO) — US and Canada net sales and volume
*Exposure: Weak. Lead: Little or none for the last month; the first two months come ahead.*
*Sources: USITC DataWeb; USA Trade Online.*

**Data to collect.** Monthly US imports of tequila from Mexico, volume and value, from USITC DataWeb or USA Trade Online, and Becle's quarterly US and Canada net sales and volume change.

**Build steps.**
1. Open a free account on either tool.
2. Find the tariff lines for tequila and download monthly imports from 2017.
3. Sum by quarter and compute the year-on-year change in volume and in value per litre.
4. Fit Becle's US and Canada volume change to the import volume change.

**First one-day test.** Compare the import volume change for Q3 2026 with Becle's reported 3.0% fall.

**What would prove it wrong.** Imports and Becle's volumes move in opposite directions in a third of the roughly 38 quarters, showing other brands and stock swings dominate.

**Simple forecast to beat.** Volume change equals last quarter's.

Use it as a running check: the last month's data arrives after the release, which came on 28 October 2026.

---

## 382. Dixon Technologies (DIXON) — mobile segment revenue
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: Tradestat India.*

**Data to collect.** India's monthly exports of mobile phones and imports of phone parts by commodity code from Tradestat India, and Dixon's quarterly Mobile and Other EMS revenue (Rs 20,093 crore in the quarter to 30 Sep 2026, 92% of revenue).

**Build steps.**
1. Find the commodity codes for finished phones and for phone parts.
2. Query each month by hand from 2021 and paste into a sheet.
3. Sum by Dixon's quarters, which end in June, September, December and March.
4. Compare yearly growth in the trade totals with yearly growth in the segment.

**First one-day test.** Line up the last eight quarters of phone exports against segment revenue and see if they rise and fall together.

**What would prove it wrong.** Segment growth and trade growth move in opposite directions in more than a third of quarters.

**Simple forecast to beat.** Segment revenue grows at last quarter's yearly rate.

The data is about two months behind and Dixon reports about 30 days after quarter end, so this is an after-the-fact explanation, not a forecast.

---

## 385. Mowi (MOWI) — harvest volumes and price
*Exposure: Weak. Lead: Little or none (the trading update comes first).*
*Sources: Eurostat Comext.*

**Data to collect.** Monthly EU imports of fresh salmon from Norway, Scotland and Chile from Eurostat Comext, weight and value, and Mowi's quarterly harvest by country.

**Build steps.**
1. Find the product code for fresh Atlantic salmon in the Comext code list.
2. Download EU imports by origin and month.
3. Sum weight by quarter; divide value by weight for a price per kilo.
4. Compute Mowi's Norwegian harvest as a share of import weight each quarter.
5. Check how steady that share is.

**First one-day test.** Compute the share for 12 quarters, ending with the 134,000 tonnes Norway harvested in Q3 2026.

**What would prove it wrong.** The share moves by more than a tenth of its level in most quarters.

**Simple forecast to beat.** Harvest equals the same quarter last year.

This is an after-the-fact explanation, not a forecast: the trading update is out about 19 days after quarter end, weeks before the data.

---

## 387. Disney (DIS) — domestic parks revenue and guests
*Exposure: Weak. Lead: Long (about 45 days).*
*Sources: Queue-Times.*

**Data to collect.** Ride waiting times from Queue-Times for Magic Kingdom, Epcot, Hollywood Studios, Animal Kingdom, Disneyland and California Adventure, with attribution; Disney's quarterly domestic parks and experiences revenue ($6.97 billion in the latest quarter) and its comments on guest growth.

**Build steps.**
1. Check the API terms, then pull the daily average wait per park.
2. Keep only rides open in both years.
3. Average by Disney's fiscal quarter, which ends near the start of October, January, April and July.
4. Compute the yearly change in average wait.
5. Compare it with reported yearly change in guests and revenue.

**First one-day test.** For one park, compare the yearly change in average wait for the last eight quarters with Disney's stated attendance change.

**What would prove it wrong.** Waits and attendance move in opposite directions in three or more of eight quarters.

**Simple forecast to beat.** Domestic revenue grows at the same yearly rate as last quarter.

---

## 392. HYBE (352820) — recorded music and concert revenue
*Exposure: Weak. Lead: Useful (about 34 days).*
*Sources: YouTube Charts; Kworb; Spotify Charts.*

**Data to collect.** Daily Spotify streams and YouTube views by artist from Kworb; weekly views from YouTube Charts; Spotify Charts with a free account; HYBE's quarterly recorded music revenue (KRW 282.8 billion in Q3 2026, about 30% streaming) and concert revenue.

**Build steps.**
1. List HYBE's artists across its labels.
2. Paste each artist's daily totals from Kworb into a sheet at each quarter end.
3. Subtract to get streams and views within the quarter.
4. Compare quarterly plays with recorded music revenue.
5. Note album releases and tour dates beside each quarter.

**First one-day test.** Compare the change in BTS and Seventeen plays with recorded music revenue over the last eight quarters.

**What would prove it wrong.** Recorded music revenue follows album release dates and ignores plays, since streaming is only about 5.5% of total revenue.

**Simple forecast to beat.** Recorded music revenue equals the average of the last four quarters; concert revenue from the announced tour schedule.

---

## 394. Vicinity Centres (VCX) — quarterly retail sales growth
*Exposure: Weak. Lead: Useful (about 28 days).*
*Sources: Melbourne Pedestrian Counting System.*

**Data to collect.** Hourly counts from the City of Melbourne sensors nearest Emporium Melbourne, from 2009, and Vicinity's quarterly retail sales growth, for the whole portfolio and for its city centres where given.

**Build steps.**
1. Download the hourly counts from the city's open data site, with attribution.
2. Keep the sensors on the blocks around Emporium Melbourne.
3. Sum by calendar quarter and compute the year-on-year change.
4. Fit the company's city-centre sales growth to that change, then test it against total portfolio growth.

**First one-day test.** Compare the footfall change for the September 2026 quarter with the 3.0% portfolio sales growth reported on 28 October 2026.

**What would prove it wrong.** Footfall explains none of the quarter-to-quarter movement in portfolio sales growth, which is likely given that central Melbourne is under 10% of the company and Chadstone is not covered.

**Simple forecast to beat.** Sales growth equals last quarter's.

---

## 402. ASML (ASML) — net system sales by region
*Exposure: Strong. Lead: Little or none (ASML reports first).*
*Sources: Eurostat Comext.*

**Data to collect.** Monthly Dutch exports of chip-making machines to China, Taiwan, South Korea and the US from Eurostat Comext, and ASML's quarterly net system sales with the regional split.

**Build steps.**
1. Find the product codes for chip-making machines in the Comext code list.
2. Download Dutch exports by destination and month.
3. Sum by quarter and compute each destination's share.
4. Set the shares beside ASML's reported split, with and without a one-quarter delay.

**First one-day test.** Compare export shares for Q3 2026 with the reported Taiwan 32%, South Korea 31%, China 23% and US 13%.

**What would prove it wrong.** Shares differ from the reported split by more than ten points in most quarters, because sales are booked on customer acceptance, not on shipping.

**Simple forecast to beat.** Each region's share equals last quarter's.

This is an after-the-fact explanation, not a forecast: the release comes about 14 days after quarter end and the trade data takes six weeks.

---

## 421. CPKC (CP) — carloads and revenue ton miles
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: BTS border crossing data; AAR rail traffic.*

**Data to collect.** Monthly counts of trains and rail containers entering the US at the border points the railway uses, downloaded by hand because the site refused an automated reader; the industry's weekly carload report; and the company's own weekly revenue ton miles (tons carried times miles hauled) from its investor page.

**Build steps.**
1. List the railway's border points with Canada and Mexico.
2. Download monthly train and container counts for those points since April 2023, when the merged railway began.
3. Sum by quarter.
4. Compare with quarterly carloads (1,191 thousand in Q3 2026).

**First one-day test.** Chart border trains against reported carloads for the quarters since the merger.

**What would prove it wrong.** Border counts and carloads move apart in most quarters.

**Simple forecast to beat.** The sum of the company's own weekly figures.

The company's weekly numbers come first, so the use is an after-the-fact explanation of where a change came from, not a forecast.

---

## 422. GoPro (GPRO) — camera units and revenue
*Exposure: Weak. Lead: Short (10 to 20 days).*
*Sources: ImportYeti; FCC ID search; USPTO trademark search.*

**Data to collect.** GoPro's monthly sea shipment count from ImportYeti, new approvals under GoPro's name in the FCC ID search, new GoPro filings in the USPTO trademark search, and reported revenue and camera units (revenue USD 96.2m in Q3 2026; 197,000 cameras in Q2 2026).

**Build steps.**
1. Copy by hand the monthly shipment counts from 2015; do not automate, since the site refuses automated readers.
2. Sum by calendar quarter.
3. Compare with camera units shipped in the same and the following quarter.
4. Each month, check by hand for new radio approvals and trademark filings and note the dates.

**First one-day test.** Copy the last eight quarters of shipment counts and compare with reported camera units.

**What would prove it wrong.** Shipment counts and camera units move in opposite directions in more than a third of quarters, or most shipments turn out to be accessories.

**Simple forecast to beat.** Units equal the same quarter last year times the latest yearly rate of change.

Note the pending merger with Starman Optical: the shares may stop trading.

---

## 424. Nexity (NXI) — homes reserved
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: DVF property sales (France).*

**Data to collect.** The DVF property sales files for the last five years, filtered to off-plan sales of new flats, and Nexity's reservations in France each quarter (5,394 in the first nine months of 2026, down 17%).

**Build steps.**
1. Download the yearly files.
2. Keep sales marked as off-plan, meaning sold before the building is finished.
3. Count them by half year, nationally and for the largest cities.
4. Shift the counts back by the usual gap between reservation and recorded sale.
5. Compare with Nexity's reservations.

**First one-day test.** Download one year for one department and count off-plan sales by month.

**What would prove it wrong.** Shifted market counts and Nexity's reservations move in opposite directions in more than a third of half years.

**Simple forecast to beat.** Reservations change at the same yearly rate as in the last release.

The record is published twice a year and about six months behind, while Nexity reports 22 days after quarter end. The use is an after-the-fact explanation of whether Nexity gained or lost ground against the market, not a forecast.

---

## 426. Watches of Switzerland (WOSG) — revenue
*Exposure: Weak. Lead: Short (about 9 days).*
*Sources: WatchCharts; Google Trends.*

**Data to collect.** Second-hand price levels for the main brands it sells from the free WatchCharts brand pages, Google Trends for those brands in the UK and US, and the company's revenue from each trading update.

**Build steps.**
1. Copy by hand the monthly price level for each brand; the deeper index is paid.
2. Export search interest for the same brands in one query.
3. Compute the year-on-year change for each reporting period.
4. Compare with revenue growth, UK and US separately where given.

**First one-day test.** See whether second-hand prices rose in the 26 weeks to 1 November 2026, when revenue grew 15% to GBP 974m.

**What would prove it wrong.** Revenue growth shows no link to price changes across about 12 periods, which is likely because the brands ration supply and new shops drive US growth.

**Simple forecast to beat.** Revenue growth equals the last period's.

---

## 427. Darden Restaurants (DRI) — fine dining same-restaurant sales
*Exposure: Weak. Lead: Useful (about 25 days).*
*Sources: OpenTable State of the Industry.*

**Data to collect.** The year-on-year change in seated diners from OpenTable's dashboard for the US and its largest cities, and Darden's Fine Dining same-restaurant sales each quarter.

**Build steps.**
1. Start a log now: copy the dashboard figures by hand once a week, since there is no download.
2. Copy whatever back history the dashboard still shows.
3. Average the daily changes over Darden's fiscal quarter, which ends in late February, May, August and November.
4. Compare with Fine Dining same-restaurant sales.

**First one-day test.** Average the dashboard's US change for the quarter to 30 August 2026 and set it beside the 1.6% the company reported on 24 September 2026.

**What would prove it wrong.** The reservation change and the segment figure differ in sign in half the quarters you can check.

**Simple forecast to beat.** Same-restaurant sales change equals last quarter's.

Fine Dining is about 9.5% of total sales, so this says little about the whole company.

---

## 428. Hermes (RMS) — leather goods and saddlery sales
*Exposure: Weak. Lead: Little or none (data is one to two years late).*
*Sources: CITES Trade Database.*

**Data to collect.** Yearly counts of crocodile and alligator skins imported into France and Italy from the CITES Trade Database, from 1975, and yearly Leather Goods and Saddlery sales.

**Build steps.**
1. Download the full trade file and cite it.
2. Keep skins of crocodile and alligator species imported into France and Italy.
3. Sum by year, using importer reports and exporter reports separately, since they often disagree.
4. Set the yearly change beside the change in leather goods sales.

**First one-day test.** Chart 15 years of skin imports against leather goods sales and see if they rise together at all.

**What would prove it wrong.** The two series show no shared direction, or the importer and exporter counts differ by more than a quarter.

**Simple forecast to beat.** Sales growth equals last year's.

This is an after-the-fact explanation, not a forecast: the quarterly figure (about EUR 1,912m in Q3 2026) is out 22 days after quarter end.

---

## 429. Microsoft (MSFT) — Azure revenue growth
*Exposure: Weak. Lead: Useful (about 28 days).*
*Sources: OpenRouter rankings; Ramp AI Index.*

**Data to collect.** OpenRouter's weekly ranking of AI models by work processed, the Ramp AI Index share of US businesses paying each AI vendor (from 2023), and Microsoft's quarterly Azure growth (48% in July to September 2026).

**Build steps.**
1. Each week, note by hand the share of routed work going to OpenAI models, which largely run on Azure.
2. Copy the monthly Ramp shares for OpenAI and Microsoft into a sheet.
3. Average both over each quarter.
4. Compare the quarterly change in each with the change in Azure's growth rate.

**First one-day test.** Line up the Ramp series since 2023 against Azure's reported growth and see whether turns coincide.

**What would prove it wrong.** Azure growth speeds up, as it did from 42% to 48%, while both shares fall.

**Simple forecast to beat.** Azure grows at last quarter's rate.

---

## 435. Corsair Gaming (CRSR) — segment revenue
*Exposure: Medium. Lead: Useful (about 36 days).*
*Sources: Steam official charts; Steam Hardware Survey; PCPartPicker price trends.*

**Data to collect.** US retail memory price trends from PCPartPicker, read by hand because the site forbids scraping; Steam users online and weekly top sellers; the monthly Steam Hardware Survey; Corsair's revenue for Gaming Components and Systems, memory within it, and Gamer and Creator Peripherals.

**Build steps.**
1. Start a log now: once a week, note the memory price index, Steam users online and the top new releases.
2. Once a month, save the hardware survey page.
3. Average each series by quarter.
4. Compare the yearly change in memory prices with Corsair's memory sales ($167.3 million in Q3 2026).
5. Compare Steam activity with peripherals revenue.

**First one-day test.** Read the 18 months of memory price charts and compare six quarters of price change with reported memory revenue growth.

**What would prove it wrong.** Memory revenue moves opposite to retail prices in two or more of the six quarters.

**Simple forecast to beat.** The midpoint of the company's own revenue guidance.

---

## 441. Tesco (TSCO) — UK like-for-like sales
*Exposure: Medium. Lead: Short (5 to 40 days).*
*Sources: Trolley; ONS real-time indicators (UK).*

**Data to collect.** Weekly prices of a fixed basket of about 50 everyday items at Tesco and two rivals from Trolley, the monthly official card spending and footfall series, and Tesco's UK like-for-like growth each period (+1.5% in the 26 weeks to 29 Aug 2026).

**Build steps.**
1. Choose the basket and write the items down.
2. Start a log now: copy the prices by hand each week, since no price history is promised.
3. Work out Tesco's yearly basket price change and its gap to rivals.
4. Add the official card spending change as a rough guide to volume.
5. Compare with reported like-for-like growth.

**First one-day test.** Check whether Trolley's per-product charts go back a year; if so, rebuild last year's basket for ten items.

**What would prove it wrong.** The basket price change misses reported growth by more than a percentage point in most periods, because shelf prices say nothing about volumes or loyalty-card deals.

**Simple forecast to beat.** UK like-for-like growth equals the previous period's.

---

## 442. Vylor (VYLR) — seed net sales, Americas
*Exposure: Medium. Lead: Useful (about 35 days, June quarter only).*
*Sources: USDA NASS Quick Stats; USDA CropScape; AAFC Annual Crop Inventory (Canada).*

**Data to collect.** US corn and soybean planted acres from the March and June surveys in USDA NASS Quick Stats, crop acreage from USDA CropScape and the AAFC Annual Crop Inventory as an after-season check, and seed net sales as reported by Corteva since 2019 and by Vylor from Q3 2026 (USD 613m in the Americas).

**Build steps.**
1. Pull planted acres by crop and year through the API.
2. Collect first-half seed sales for each year since 2019.
3. Fit sales to corn acres and soybean acres, with corn weighted more heavily.
4. Each June, forecast the first half from the new acreage figure.

**First one-day test.** Compare the yearly change in corn acres with the yearly change in first-half seed sales for 2020 to 2026.

**What would prove it wrong.** Acres explain less than half of the yearly change in sales.

**Simple forecast to beat.** The company's full-year guidance less sales so far.

Corteva spun the seed business out as Vylor on 1 Oct 2026; Corteva no longer reports seed.

---

## 443. Wheels Up (UP) — quarterly live flight legs
*Exposure: Medium. Lead: Useful (about 35 days).*
*Sources: adsb.lol; FAA aircraft registry download.*

**Data to collect.** The nightly US aircraft register, filtered to aircraft registered to Wheels Up; the daily flight history of each of those tail numbers from adsb.lol; and the company's reported live flight legs (flights with a paying customer on board), 7,774 in Q3 2026.

**Build steps.**
1. Download the register today and save a dated copy every month, because it shows the current fleet only.
2. List the tail numbers registered to the company.
3. Check the tracker's licence page, then count flights per tail number per day and sum by quarter.
4. Divide reported legs by counted flights to get a ratio.

**First one-day test.** Count October 2026 flights for twenty tail numbers by hand and see whether the tracker shows them at all.

**What would prove it wrong.** The ratio of reported legs to counted flights moves by more than a fifth between quarters, which would mean partner-operated flights and fleet changes swamp the count.

**Simple forecast to beat.** Legs equal last quarter's, adjusted by the latest year-on-year change (down 33%).

---

## 444. Adani Green (ADANIGREEN) — operational capacity added
*Exposure: Weak. Lead: Short (7 to 10 days).*
*Sources: Copernicus Browser; Global Energy Monitor.*

**Data to collect.** Sentinel-2 images of the company's building sites in the Copernicus Browser, the site list from Global Energy Monitor, and operational capacity from each provisional update (20,763 MW at 30 Sep 2026, with 621 MW added in the quarter).

**Build steps.**
1. Download the solar and wind trackers and keep the company's sites under construction.
2. Open Khavda in the browser and save one clear image per month.
3. Outline the panelled area in the first and last image of each quarter.
4. Convert added area to megawatts using a past quarter where the addition is known.
5. Compare with the reported addition.

**First one-day test.** Do steps 2 to 4 for Khavda for the quarter to 30 Sep 2026 and compare with 621 MW.

**What would prove it wrong.** Panels appear a quarter or more before the capacity is declared operational, with no steady gap.

**Simple forecast to beat.** Capacity added equals the average of the last four quarters.

---

## 445. Austevoll Seafood (AUSS) — fish landed in Peru and Chile
*Exposure: Weak. Lead: Useful (about 38 days).*
*Sources: Global Fishing Watch.*

**Data to collect.** Apparent fishing hours from Global Fishing Watch for the boats of the Peruvian and Chilean subsidiaries, and the raw material intake (fish landed at the plants) from each quarterly report, such as 30,000 tonnes in Peru and 21,000 in Chile in Q3 2025.

**Build steps.**
1. Read the terms first: much of the data is for non-commercial use only.
2. List the subsidiaries' vessels from their websites and find each on the map.
3. With a free account, download fishing hours per vessel per day.
4. Sum by quarter and by country.
5. Fit reported intake to fishing hours, quarter by quarter.

**First one-day test.** For Peru alone, compare fishing hours in the last eight quarters with reported intake.

**What would prove it wrong.** Hours and tonnes move in different directions in a third of quarters, or season openings and closures explain everything.

**Simple forecast to beat.** Intake equals the same quarter a year earlier.

---

## 449. Regeneron (REGN) — US Eylea net product sales
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: CMS spending by drug.*

**Data to collect.** The yearly CMS spending by drug file for Eylea and Eylea HD (total spending, doses and average cost per dose), and Regeneron's US net product sales for both (USD 1.10bn combined in Q3 2026).

**Build steps.**
1. Download the file by hand, since the page is an app.
2. Pull the rows for Eylea and Eylea HD.
3. Work out the yearly change in doses and in cost per dose.
4. Compare with the yearly change in Regeneron's reported US sales.

**First one-day test.** Divide government spending on Eylea by Regeneron's US Eylea sales for the latest year in the file, to see what share the programme pays for.

**What would prove it wrong.** That share swings by more than ten percentage points between years.

**Simple forecast to beat.** US sales equal last quarter's, adjusted for the recent trend from Eylea to Eylea HD.

The data arrives more than a year late, so the use is an after-the-fact explanation of price and volume, not a forecast.

---

## 450. SSP Group (SSPG) — UK and Ireland like-for-like sales
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: Heathrow traffic statistics; UK CAA airport data; TfL open data (London).*

**Data to collect.** Heathrow's monthly passenger file, the UK CAA monthly airport tables, station entry and exit counts from TfL open data, and SSP's UK and Ireland like-for-like growth each quarter (+9% in the quarter to 30 Sep 2026).

**Build steps.**
1. Download Heathrow's monthly passengers and the CAA tables from 2015.
2. Sum passengers by SSP's quarters, which end in December, March, June and September.
3. Find the TfL station count for the main London rail terminals.
4. Compare yearly passenger growth with reported like-for-like growth.

**First one-day test.** Compare Heathrow's yearly passenger growth with SSP's UK and Ireland figure for the last eight quarters.

**What would prove it wrong.** The gap between passenger growth and like-for-like growth changes by more than three percentage points from quarter to quarter.

**Simple forecast to beat.** Like-for-like growth equals last quarter's.

SSP reports 9 days after quarter end, before most passenger data is out, and the UK and Ireland are about 26% of revenue. This is an after-the-fact explanation, not a forecast.

---

## 457. MIXI (2121) — Digital Entertainment segment sales
*Exposure: Medium. Lead: Useful (about 30 days).*
*Sources: AppMagic top charts; Apple RSS feed generator.*

**Data to collect.** The daily rank of Monster Strike among the top-earning games in Japan on AppMagic's free chart, plus Apple's official chart feed for Japan, and MIXI's quarterly Digital Entertainment net sales (19,532 million yen in April to June 2026).

**Build steps.**
1. Start a log now: each day note the game's rank on the free AppMagic chart by hand.
2. Check whether Apple's feed offers a top-earning chart; if it lists only free and paid apps, keep it as a download check.
3. Average the rank over each quarter and count days in the top three.
4. After four quarters, plot segment sales against days in the top three.

**First one-day test.** Record today's ranks and confirm the two sources agree on where the game stands.

**What would prove it wrong.** Two quarters where the game ranked higher yet segment sales fell.

**Simple forecast to beat.** Segment sales equal the same quarter a year earlier.

---

## 462. Ferrari (RACE) — quarterly shipments by region
*Exposure: Weak. Lead: Little or none.*
*Sources: Eurostat Comext.*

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

## 464. SpaceX (SPCX) — Starlink revenue and subscribers
*Exposure: Weak. Lead: Short (about 20 days).*
*Sources: CelesTrak.*

**Data to collect.** The satellite catalogue from CelesTrak, filtered to Starlink, and the company's quarterly Connectivity revenue and consumer subscribers (USD 5.248bn and 13.6 million for Q3 2026).

**Build steps.**
1. Download the catalogue and keep Starlink satellites still in orbit.
2. Count those in orbit at each quarter end from 2019.
3. Take subscriber counts from the two quarterly releases and the listing document.
4. Work out subscribers per satellite and how it has moved.
5. Forecast subscribers from the latest count times the recent ratio.

**First one-day test.** Build the quarter-end satellite count and set it beside the subscriber figures you can find.

**What would prove it wrong.** Subscribers per satellite swings widely, so the count adds nothing to a straight line through past subscriber numbers.

**Simple forecast to beat.** Subscribers grow by the same number as last quarter.

---

## 465. Traton (8TRA) — truck orders and unit sales
*Exposure: Weak. Lead: Short (about 19 days for orders).*
*Sources: German truck toll mileage index; VDMA.*

**Data to collect.** The daily German truck toll mileage index from 2008 (use the seasonally adjusted series), monthly German machinery orders from the association's press releases, and Traton's quarterly incoming orders and unit sales (78,900 units in Q3 2026).

**Build steps.**
1. Download the toll index spreadsheet.
2. Average by quarter and take the change on a year earlier.
3. Copy Traton's order growth each quarter from its statements.
4. Test order growth against mileage growth in the same quarter and one and two quarters earlier.
5. Keep the lag that fits best, if any does.

**First one-day test.** Chart mileage growth against order growth for the last twelve quarters.

**What would prove it wrong.** No lag gives a clear link. Orders rose 25% in the first nine months of 2026, driven by the US, which German motorway mileage cannot see.

**Simple forecast to beat.** Orders equal the average of the last four quarters.

---

## 466. Universal Insurance (UVE) — claims after a Florida storm
*Exposure: Weak. Lead: Short (0 to 20 days).*
*Sources: NOAA Emergency Response Imagery; Maxar Open Data Program; NOAA GOES Image Viewer.*

**Data to collect.** Storm tracks from the NOAA GOES viewer, aerial photos from NOAA Emergency Response Imagery, before and after views from Maxar where a set is released, and quarterly net losses and loss adjustment expenses (USD 260.5m in Q3 2026).

**Build steps.**
1. List Florida hurricanes since 2016 and the quarter each fell in.
2. For each, note the counties under the track and the stretch of coast flown.
3. Grade damage by eye in the photos: light, moderate or severe.
4. Set the grade against the rise in net losses that quarter.
5. Check the Maxar licence before using its images.

**First one-day test.** Do steps 1 to 4 for the three largest storms only.

**What would prove it wrong.** Severe damage in the photos goes with no rise in net losses, because reinsurance caps what the insurer pays.

**Simple forecast to beat.** Net losses equal last quarter's, plus the company's own first comment on the storm.

---

## 467. Alibaba (BABA) — cloud revenue, now AI Cloud and Compute Services
*Exposure: Weak. Lead: Long (about 50 days).*
*Sources: Hugging Face models; Ollama library.*

**Data to collect.** Monthly download counts for Alibaba's Qwen models on Hugging Face, total pulls of Qwen models in the Ollama library, and the quarterly revenue of the renamed cloud segment (48,437 million yuan in April to June 2026).

**Build steps.**
1. Start a log now: neither site keeps history.
2. Each week, record the 30-day downloads of the ten most used Qwen models through the model hub's API.
3. Record Ollama's running totals and take the weekly change.
4. Compute Qwen's share of downloads among the top open models.
5. After four quarters, compare with cloud revenue growth.

**First one-day test.** Record today's counts and check how much of the total comes from one or two models.

**What would prove it wrong.** Qwen's download share falls for two quarters while cloud growth stays near 45%.

**Simple forecast to beat.** Cloud revenue grows at last quarter's rate.

---

## 469. Uniper (UN0) — gas storage and gas earnings
*Exposure: Weak. Lead: Useful (about 40 days).*
*Sources: AGSI gas storage.*

**Data to collect.** Daily fill level, injections and withdrawals for Uniper's storage sites from AGSI, and adjusted earnings of the gas business from each quarterly statement.

**Build steps.**
1. Get a free API key and download the daily series by operator from 2016.
2. Sum net injections and withdrawals by quarter.
3. Note the fill level at each quarter end against the German average.
4. Set both against the gas business's quarterly earnings.
5. Check whether heavy withdrawal quarters go with higher earnings.

**First one-day test.** Plot quarterly withdrawals against gas earnings for 2023 onward.

**What would prove it wrong.** No pattern, because storage earns fees booked in advance and filling follows legal targets.

**Simple forecast to beat.** Gas earnings equal the same quarter a year earlier.

**Note.** The German state owns 99.12%, so only about 0.88% of shares trade; check the outcome of the sale begun in May 2026.

---

## 476. Portillo's (PTLO) — same-restaurant sales and transactions
*Exposure: Medium. Lead: Useful (about 39 days).*
*Sources: BestTime; Google Maps popular times.*

**Data to collect.** Hourly busyness for a fixed sample of restaurants from BestTime's free trial, the live bar on Google Maps read by hand, and the company's quarterly same-restaurant sales and transactions.

**Build steps.**
1. Choose 15 to 20 of the 109 restaurants, all open more than a year.
2. Use the free credits to pull each one's weekly busyness pattern once a month.
3. Once a week, at a set hour, note by hand the live bar against the usual level on Google Maps.
4. Start a log now; there is no back history.
5. After four quarters, fit transactions to the average change in your log.

**First one-day test.** Pull the pattern for five restaurants and check that the two sources agree on the busiest hour.

**What would prove it wrong.** Two pulls a month apart return identical patterns, which would show the values are a fixed model, not fresh measurement.

**Simple forecast to beat.** Transactions change equals last quarter's (down 0.7%).

---

## 483. PDD Holdings (PDD) — total and transaction services revenue
*Exposure: Weak. Lead: Long (about 50 days).*
*Sources: Meta Ad Library; Google Ads Transparency Center.*

**Data to collect.** A weekly hand count of Temu's live adverts in the Meta Ad Library and the Google Ads Transparency Center for five main countries, EU reach figures where shown, and PDD's quarterly revenue (108,276.5 million yuan in July to September 2025).

**Build steps.**
1. Pick the countries and fix the search terms.
2. Each week, copy by hand the number of live adverts per country; automated collection breaks the terms.
3. For EU countries, also note the reach shown.
4. Average over the quarter and compare with a year earlier once the log is long enough.
5. Compare with transaction services revenue growth.

**First one-day test.** Do one full count and time it; if it takes over an hour, cut the country list.

**What would prove it wrong.** Advert counts double or halve with no visible change in revenue growth two quarters running.

**Simple forecast to beat.** Revenue grows at last quarter's rate.

---

## 484. BASF (BAS) — sales volumes in low-water quarters
*Exposure: Weak. Lead: Useful (about 28 days).*
*Sources: PEGELONLINE river levels.*

**Data to collect.** The Rhine level at the Kaub gauge from PEGELONLINE, and the volume change in each quarterly statement (about plus 2% in Q3 2026).

**Build steps.**
1. Start a daily log of the Kaub level now, since only about a month is kept online.
2. Ask the waterways agency for the history back to 2018.
3. Count days per quarter below 1 metre and below 30 cm.
4. Set those counts against the group's volume change and any low-water comment in the statement.
5. Use it only as a warning flag when the count is high.

**First one-day test.** Read the statements for the second half of 2018, Q3 2022 and Q3 2026 and note what the company said about the river.

**What would prove it wrong.** The 2022 and 2026 low-water quarters show no volume effect, meaning the company's workarounds have removed the link.

**Simple forecast to beat.** Volume change equals last quarter's.

---

## 488. DFDS (DFDS) — monthly ferry freight and passengers
*Exposure: Weak. Lead: Short (about 10 days).*
*Sources: Danish Maritime Authority AIS archive.*

**Data to collect.** Daily ship-position files for Danish waters; a list of DFDS ferries with the deck length of each in lane metres (the length of deck that trucks and trailers can fill); and the company's monthly volumes, 3,691 thousand lane metres and 330 thousand passengers in October 2026.

**Build steps.**
1. Check the reuse terms, then download one month of files and filter to DFDS ships by their identity numbers.
2. Count port-to-port sailings per ship.
3. Multiply sailings by deck length to get capacity sailed.
4. Compare monthly capacity with reported lane metres.

**First one-day test.** Process a single day's file and check that the sailings found match the published timetable.

**What would prove it wrong.** Capacity sailed barely changes from month to month while reported volumes do. Ship movements do not show how full the ferries were, and the Channel, Mediterranean and Strait of Gibraltar routes are outside the data.

**Simple forecast to beat.** The same month a year earlier, moved by the latest year-on-year change.

---

## 489. Diamondback Energy (FANG) — quarterly oil production
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: VIIRS Nightfire (EOG); Baker Hughes rig count.*

**Data to collect.** Nightly flare detections over the Permian Basin from VIIRS Nightfire, the weekly Baker Hughes rig count for the basin, and the company's quarterly oil production and guidance (525,000 barrels a day in Q3 2026; 518,000 to 528,000 guided for Q4).

**Build steps.**
1. Apply for the flare data licence and read its terms on commercial use.
2. Sum flare detections inside the basin by quarter.
3. Copy the weekly rig count and average it by quarter.
4. Fit the company's output to flares in the same quarter and rigs two quarters earlier.
5. Compare each forecast with the middle of the company's guidance.

**First one-day test.** Using the rig count alone, check whether rigs two quarters back say anything about output changes since 2021.

**What would prove it wrong.** The middle of guidance is closer than the model in most quarters.

**Simple forecast to beat.** Output equals the middle of the company's own guidance.

---

## 490. SBS Transit (S61) — rail average daily ridership
*Exposure: Weak. Lead: Little or none (0 days).*
*Sources: LTA DataMall (Singapore).*

**Data to collect.** Monthly passenger counts by station from the transport authority's data service, which needs a free registered key, and the company's own monthly ridership table from January 2015 (1,262,555 a day in October 2026).

**Build steps.**
1. Register for a key.
2. List the stations on the North East Line, Downtown Line and Sengkang-Punggol light rail.
3. Download the monthly station file and save it, since only recent months are kept.
4. Sum entries at those stations and divide by days in the month.
5. Compare with the company's figure.

**First one-day test.** Rebuild one recent month and see how close it lands.

**What would prove it wrong.** The rebuilt number differs from the company's by more than a few percent, for example because interchange stations are shared with other operators.

**Simple forecast to beat.** Last month's ridership.

The company posts the same figure itself, so the use is a running check or a station-level explanation, not a forecast.

---

## 492. AO World (AO.) — half-year revenue
*Exposure: Medium. Lead: Little or none (the company guides before the period ends).*
*Sources: Trustpilot.*

**Data to collect.** AO's review count and score on Trustpilot, noted weekly, the number of one-star reviews in the latest hundred, and reported revenue (1,266.6 million pounds in the year to 31 Mar 2026).

**Build steps.**
1. Start a log now: only the current score and count are shown.
2. Each week, write down the total count by hand; automated collection needs permission.
3. Take the weekly change as new reviews.
4. Read the latest hundred reviews and count one-star ones about delivery or refunds.
5. After two half-years, compare new reviews with revenue.

**First one-day test.** Count dated reviews for the last four weeks by hand to see the normal weekly rate.

**What would prove it wrong.** New reviews fall in a half year in which revenue rises, as it did by 5.5% to 30 Sep 2026.

**Simple forecast to beat.** The growth rate in the company's own trading statement.

This is a running check on service quality, not a forecast.

---

## 493. Tallink Grupp (TAL1T) — monthly passengers and cargo units
*Exposure: Medium. Lead: Little or none (about 2 days).*
*Sources: Digitraffic Marine (Finland).*

**Data to collect.** Calls by Tallink ships at Finnish ports from Finland's open port-call feed, and the company's monthly statistics (476,580 passengers and 23,089 cargo units, meaning trucks and trailers, in October 2026).

**Build steps.**
1. Read the feed's terms of service for the attribution rule.
2. Start a log now, saving the port-call feed every day, because the history is limited.
3. Count calls per ship per month.
4. After three months, divide reported passengers by calls to get passengers per sailing.
5. During each month, multiply calls so far by that figure.

**First one-day test.** Pull the current week's calls and check them against the timetable.

**What would prove it wrong.** Calls follow the timetable exactly, so they add nothing that was not known in advance.

**Simple forecast to beat.** The same month a year earlier, moved by the latest year-on-year change.

Tallink reports 3 days after month end, so the use is a running check during the month or an after-the-fact explanation, not a forecast.

---

## 497. Nvidia (NVDA) — Edge Computing revenue, which now holds gaming
*Exposure: Weak. Lead: Short (about 15 days).*
*Sources: Steam Hardware Survey; Geizhals; PCPartPicker price trends.*

**Data to collect.** Monthly Steam Hardware Survey shares for GeForce RTX 50 cards, shop prices for the same cards on Geizhals and PCPartPicker, and Nvidia's quarterly Edge Computing revenue (8.2 billion dollars in the quarter ended 25 Oct 2026). Gaming is no longer reported separately.

**Build steps.**
1. Copy each month's survey share for the newest card family into a sheet; start now, since only recent months are shown.
2. Read by hand the lowest shop price for four reference cards each week; both price sites block automated readers.
3. Compute the quarterly gain in share and the average price against list price.
4. Compare with the change in Edge Computing revenue.

**First one-day test.** Line up the three reported Edge Computing quarters against the survey months still on the page.

**What would prove it wrong.** Share gains and price premiums rise while Edge Computing revenue falls, or the reverse, in two quarters.

**Simple forecast to beat.** Edge Computing revenue equals last quarter's.

---

## 500. Permian Resources (PR) — oil and gas production
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: Carbon Mapper; Baker Hughes rig count.*

**Data to collect.** Methane plume detections from Carbon Mapper over the company's part of the Delaware Basin, the weekly Baker Hughes rig count, and quarterly oil and total production (208,000 barrels a day and 457,500 barrels of oil equivalent a day in Q3 2026).

**Build steps.**
1. Write to Carbon Mapper for permission, since its data is for non-commercial use.
2. Mark the counties where the company operates from its investor slides.
3. Count plumes in those counties per quarter, and note how many passes were flown.
4. Divide plumes by passes to allow for uneven coverage.
5. Compare with production changes and with the rig count two quarters earlier.

**First one-day test.** Plot plumes per pass against total production for the quarters since 2023.

**What would prove it wrong.** Plume counts follow the flight schedule and not output, which is the likely result.

**Simple forecast to beat.** Production equals the middle of the company's guidance.
