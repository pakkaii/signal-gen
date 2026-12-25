# Build pathways, batch 4: your own ideas, by theme

These 72 ideas come from the notes you sent on 20 November 2026. They are grouped by the idea each one came from, not by rank, so you can read a whole theme at once. The number before each company heading is its current rank in `ideas.csv`.

- **Exposure** is how much of the company the signal speaks to. **Lead** is how far ahead of the company's own first disclosure it runs.
- Where lead is "Little or none", the pathway is a running check or an after-the-fact explanation, not a forecast.
- Each pathway states where the data cannot deliver what you had in mind.
- Six of your ideas are market questions first. Those are in `market_studies.md`; run the matching study before building the company ideas in that theme.

---

# Cruise tracking

## 192. Viking (VIK) — occupancy and revenue in low-water quarters
*Exposure: Medium. Lead: Long (about 48 days).*
*Sources: CruiseMapper; PEGELONLINE river levels.*

**Data to collect.** Rhine and Danube gauge readings from PEGELONLINE through its open interface, saved daily because only about a month stays online. A hand-kept note from CruiseMapper of where Viking's river ships sat on low-water days. Viking's quarterly occupancy, capacity passenger cruise days and revenue since its May 2024 listing.

**Build steps.**
1. Start a script that stores the key gauges every day.
2. Choose a threshold per gauge below which cruise ships cannot pass.
3. Count days below threshold in each quarter.
4. By hand, note ships stopped or swapped on those days.
5. Compare low-water days with the fall in occupancy and revenue.

**First one-day test.** Count low-water days in Q3 2026 and set them beside the reported occupancy of 91.3% against 96.0% and the roughly $100 million hit.

**What would prove it wrong.** A second low-water quarter shows no drop in occupancy, or a drop arrives with normal water.

**Simple forecast to beat.** Occupancy equals the same quarter a year earlier.

Ocean ships, about half the company, are not covered.

---

## 392. Carnival (CCL) — capacity and incident costs
*Exposure: Weak. Lead: Useful (about 29 days).*
*Sources: CruiseMapper; Google Trends.*

**Data to collect.** A weekly hand-kept log from CruiseMapper of each Carnival-group ship: sailing, idle or in repair, plus every entry in its incident log (outbreaks, breakdowns, skipped ports). Google Trends interest in the ship names involved. Carnival's quarterly available lower berth days (beds on sale times days sailed) and cruise costs per berth day.

**Build steps.**
1. List the fleet with each ship's bed count, copied by hand.
2. Once a week, note each ship's status by hand; do not script it.
3. Sum beds times sailing days per fiscal quarter.
4. Count days lost to incidents and compare with the published schedule.
5. Set lost days beside the change in cost per berth day.

**First one-day test.** Rebuild the quarter to 31 Aug 2026 from the fleet list and schedule and compare with the reported 24.9 million.

**What would prove it wrong.** The schedule alone reproduces capacity within 1%, and lost days never explain a cost move.

**Simple forecast to beat.** The company's own capacity guidance, given a quarter ahead.

The tracker cannot see occupancy or prices, so it cannot estimate revenue.

---

# Baltic and North Sea shipping

## 178. HHLA (HHLA) — container throughput
*Exposure: Medium. Lead: Useful (about 35 days).*
*Sources: IMF PortWatch; Danish Maritime Authority AIS archive; Kiel Trade Indicator.*

**Data to collect.** Daily container-ship calls and estimated volumes at the port of Hamburg from IMF PortWatch since 2019. The Kiel Institute's download for north-west European ports as a cross-check. HHLA's quarterly throughput in TEU (standard 20-foot boxes). The Danish archive is optional, for Baltic feeder ships.

**Build steps.**
1. Confirm first that the share still trades: the squeeze-out at 21.16 euros was approved on 11 Jun 2026.
2. Download the Hamburg series and sum by quarter.
3. Divide HHLA's throughput by the port figure to get its share each quarter.
4. Forecast with the port figure times the average share of the last four quarters.

**First one-day test.** Check whether the port series fell in line with the 7.3% drop in the first nine months of 2026.

**What would prove it wrong.** HHLA's share of the port figure swings by more than a tenth between quarters, as strikes and automation work suggest it did in Q3 2026.

**Simple forecast to beat.** Throughput equals the same quarter last year.

With the price pinned by the buyout, the forecast has little trading use.

---

## 356. Neste (NESTE) — Porvoo refinery utilisation
*Exposure: Medium. Lead: Useful (about 28 days).*
*Sources: Digitraffic Marine (Finland); IMF PortWatch.*

**Data to collect.** Tanker port calls at the Porvoo refinery harbour from Digitraffic's Finnish port-call feed, saved from now on because history is limited. The IMF PortWatch daily series for the same harbour, if it is listed. Neste's quarterly Porvoo utilisation (share of capacity used) and Oil Products sales volume.

**Build steps.**
1. Write a script that stores each day's port calls for the harbour.
2. Split calls into crude tankers arriving and product tankers leaving.
3. Sum by quarter.
4. Check whether PortWatch carries the harbour and, if so, download it from 2019.
5. Fit utilisation to crude tanker calls, lagged by a few weeks.

**First one-day test.** Look for the eight-week shutdown behind the 51% utilisation in the Q3 2026 report in the PortWatch series.

**What would prove it wrong.** Tanker calls barely moved during a shutdown the company announced in advance.

**Simple forecast to beat.** Utilisation equals last quarter's, adjusted for any shutdown Neste has announced.

Ship calls show deliveries, not processing, and the renewable plants are separate.

---

## 364. Orlen (PKN) — crude oil processed
*Exposure: Weak. Lead: Short (about 15 days).*
*Sources: Danish Maritime Authority AIS archive; IMF PortWatch.*

**Data to collect.** Daily tanker calls and estimated import volumes at Gdansk from IMF PortWatch since 2019. For detail, the Danish ship-tracking archive, filtered to crude tankers heading into the Baltic for Gdansk and the Lithuanian terminal. Orlen's quarterly crude throughput from its estimated operating data.

**Build steps.**
1. Download the PortWatch series for Gdansk and sum tanker volume by quarter.
2. Compare with throughput for the 14 or so quarters since seaborne crude took over.
3. Only if that shows a link, write code to cut the very large Danish files down to tankers by destination.
4. Count cargoes per quarter and repeat the comparison.

**First one-day test.** Plot quarterly Gdansk tanker volume against throughput, ending with the 10,083 thousand tonnes of Q3 2026.

**What would prove it wrong.** The two series move in the same direction in fewer than six quarters in ten.

**Simple forecast to beat.** Throughput equals the same quarter last year.

The Czech refineries are fed by pipeline, and storage tanks hide late cargoes, so this is mainly a watch for a rare supply shock.

---

## 382. UPM-Kymmene (UPM) — pulp and paper deliveries
*Exposure: Weak. Lead: Useful (about 27 days).*
*Sources: Digitraffic Marine (Finland).*

**Data to collect.** Cargo-ship port calls at Kotka and Hamina, Rauma and Pietarsaari from Digitraffic's Finnish port-call feed, logged from now on because history is limited. UPM's quarterly pulp and paper deliveries in tonnes from each interim report.

**Build steps.**
1. Start a script that saves daily port calls for the three ports.
2. Keep general cargo and roll-on ships; drop tankers and passenger ferries.
3. Sum calls by quarter.
4. After four quarters, compare the change in calls with the change in deliveries.

**First one-day test.** Pull the last few weeks of calls at Pietarsaari and see whether you can tell forest-product ships from the rest by ship type.

**What would prove it wrong.** Calls stayed level through the eight weeks in 2026 when the Kaukas pulp mill was shut.

**Simple forecast to beat.** Deliveries equal last quarter's.

The ports are shared with other forest companies, a call carries no tonnage, and much of UPM's pulp comes from Uruguay. Treat this as a check for a visible shipping stoppage, such as a port strike, not as a delivery forecast.

---

# European gas storage

## 307. Var Energi (VAR) — realised gas price
*Exposure: Medium. Lead: Short (about 12 days).*
*Sources: AGSI gas storage; Trading Economics commodities; ENTSOG Transparency Platform.*

**Data to collect.** The European spot gas price, copied by hand each day or week from the Trading Economics table because downloads are paid. Storage fill by day from AGSI with a free key. Norwegian pipeline flows from ENTSOG. Var Energi's realised gas price, the spot reference it quotes, and the fixed-price share from each trading update.

**Build steps.**
1. Keep a sheet of the spot price and average it by quarter.
2. Record each quarter's fixed-price share and price (29% at USD 87 in Q3 2026).
3. Forecast realised price as the spot average times the floating share plus the fixed part.
4. Flag days when price jumped while storage and flows were normal, and check whether they distort the average.

**First one-day test.** Rebuild Q3 2026 and see how close the blend comes to USD 108.

**What would prove it wrong.** The blend misses by more than the USD 18 gap to spot that the company itself reported.

**Simple forecast to beat.** Realised price equals the quarter's spot average.

Storage explains price moves; it does not replace the price.

---

## 317. Yara (YAR) — European output cuts and gas cost
*Exposure: Weak. Lead: Useful (about 22 days).*
*Sources: AGSI gas storage; Trading Economics commodities; World Bank Pink Sheet.*

**Data to collect.** Daily European storage fill from AGSI with a free key. The European gas price, copied by hand from Trading Economics. Monthly urea and European gas prices from the World Bank Pink Sheet. Yara's stated cutbacks and energy cost each quarter since 2021.

**Build steps.**
1. Compute storage fill against its five-year average for each day.
2. Average the gas price by quarter.
3. Build a monthly ratio of fertiliser price to gas price from the Pink Sheet.
4. Mark quarters when Yara reported cutting European output.
5. Find the ratio below which cutbacks appear.

**First one-day test.** Check whether the ratio was at its lows in the quarters with cutbacks, including the 270 thousand tonnes of ammonia a quarter reported in October 2026.

**What would prove it wrong.** Cutbacks happen at ratios no different from normal quarters.

**Simple forecast to beat.** Cutbacks equal last quarter's stated level.

Storage is two steps from Yara's output, and plant breakdowns are invisible to it.

---

## 408. Centrica (CNA) — Rough gas storage result
*Exposure: Weak. Lead: Useful (about 23 days).*
*Sources: AGSI gas storage; Trading Economics commodities.*

**Data to collect.** UK storage stock from AGSI, if the database still carries a UK row that includes Rough; check this by hand first. Summer and winter gas prices, copied by hand from Trading Economics. The storage unit's operating result from each half-year report since Rough reopened in late 2022.

**Build steps.**
1. Open the AGSI UK page and confirm whether Rough is listed.
2. Each month, note the gap between the coming winter price and the summer price.
3. Record gas put into store over each summer.
4. Compare the gap times the gas stored with the unit's half-year result.

**First one-day test.** Line up the eight half-year results with the summer-to-winter gap in each year.

**What would prove it wrong.** The result does not follow the gap, or the site stays empty.

**Simple forecast to beat.** The company's own guidance of roughly break-even for 2026.

Rough was reported empty in 2026 and may close without government support, so this is close to a dead idea; the trading arm cannot be read from storage data.

---

# Rig count

## 181. Liberty Energy (LBRT) — quarterly revenue
*Exposure: Medium. Lead: Short (about 19 days).*
*Sources: Baker Hughes rig count; EIA open data.*

**Data to collect.** The weekly Baker Hughes US rig count. Monthly US oil and gas production from the EIA's open data with a free key, plus any well-completion series it still publishes. Liberty's quarterly revenue since its January 2018 listing.

**Build steps.**
1. Average the rig count by quarter.
2. Shift it forward by one quarter, since wells are fractured a few months after drilling.
3. Fit the change in Liberty's revenue to the change in the shifted count.
4. Try shifts of zero and two quarters and keep the best.
5. Add the EIA series only if it improves the fit.

**First one-day test.** See whether the shifted count points the right way in at least 20 of the 35 quarters.

**What would prove it wrong.** No shift beats a coin toss, or price moves swamp activity as they did in Q3 2026.

**Simple forecast to beat.** Revenue equals last quarter's ($1,196 million in Q3 2026).

The count is drilling rigs, not fracturing crews, so it is a rough guide at best.

---

## 198. Patterson-UTI (PTEN) — average rigs operating
*Exposure: Weak. Lead: Little or none (1 to 5 days).*
*Sources: Baker Hughes rig count.*

**Data to collect.** The weekly Baker Hughes US rig count and Patterson-UTI's own monthly drilling activity releases, which state its average rigs operating.

**Build steps.**
1. Average the weekly national count by month.
2. Divide the company's monthly figure by it to get its share.
3. Each Friday, multiply the month-to-date national average by the latest share.
4. Compare with the company's number when it arrives.

**First one-day test.** Compute the share for every month of 2026 and see how much it moved as the company went from 92 rigs in Q2 to 101 in Q3.

**What would prove it wrong.** The share moves by more than two or three rigs' worth from month to month, which is as large as the changes you are trying to catch.

**Simple forecast to beat.** This month's rigs equal last month's (104 in October 2026).

The company reports its own exact count within nine days of month end, so this is a running check during the month, not a forecast. Drilling is about a third of revenue.

---

## 311. Halliburton (HAL) — North America revenue
*Exposure: Weak. Lead: Short (about 18 days).*
*Sources: Baker Hughes rig count.*

**Data to collect.** The weekly Baker Hughes count of active US and Canadian drilling rigs, from its free spreadsheet. Halliburton's quarterly North America revenue from each earnings release.

**Build steps.**
1. Download the weekly history and average it by calendar quarter.
2. Compute the change in the average from the prior quarter.
3. Fit the change in North America revenue to the change in the count over the last 40 quarters.
4. Repeat on the last 12 quarters only, to see whether the link has faded.

**First one-day test.** Compare the direction of the two series quarter by quarter, ending with the 5% fall to $2.2 billion in Q3 2026.

**What would prove it wrong.** Over the last 12 quarters the fit is no better than chance, which would confirm that faster rigs and pricing have broken the link.

**Simple forecast to beat.** North America revenue equals last quarter's.

The count covers the whole market and drilling only; the Q3 2026 fall came from pressure pumping, which it does not measure.

---

# Pests and diseases

## 336. Deoleo (OLE) — sales and olive oil cost
*Exposure: Medium. Lead: Useful (about 25 days for the price half; none for a detection).*
*Sources: EPPO Global Database; EU Agri-food Data Portal; Copernicus Drought Observatories.*

**Data to collect.** Xylella findings (a bacterium that kills olive trees) by region and date from the EPPO reporting service, read by hand; the combined drought indicator for southern Spain from Copernicus; weekly olive oil prices from the EU Agri-food Data Portal; Deoleo's reported sales.

**Build steps.**
1. List Xylella first findings: Puglia 2013, Balearics 2016, Alicante 2017.
2. Record the olive oil price change over the 6 and 12 months after each.
3. Do the same after each summer of severe drought in Andalusia.
4. Keep whichever of the two came before price rises.
5. Fit Deoleo's sales to the period's average price.

**First one-day test.** Steps 1 to 3.

**What would prove it wrong.** Prices did not rise after Xylella findings, the likely outcome since drought has moved prices far more.

**Simple forecast to beat.** Sales equal the same period last year (393 million euros in the first half of 2026). The business is being sold, so the listing may not last.

---

## 374. Dole plc (DOLE) — Fresh Fruit revenue
*Exposure: Weak. Lead: Useful (about 39 days for the price half; none for a detection).*
*Sources: EPPO Global Database; World Bank Pink Sheet.*

**Data to collect.** First detections of banana diseases by country and date from the EPPO reporting service, read by hand; monthly prices from the World Bank Pink Sheet Excel file; Dole's quarterly Fresh Fruit revenue since its July 2021 listing.

**Build steps.**
1. List every first detection of Fusarium wilt TR4 (a soil fungus that kills banana plants) in an exporting country, starting with Colombia 2019 and Peru 2021.
2. For each date, record the banana price change over the next 3, 6 and 12 months.
3. Compare those changes with the changes after randomly chosen months.
4. Only if detections stand out, fit Fresh Fruit revenue to the quarterly average price.

**First one-day test.** Do steps 1 to 3 for the two events above.

**What would prove it wrong.** Price moves after detections look no different from moves after random months. Expect this result.

**Simple forecast to beat.** Fresh Fruit revenue equals the same quarter last year ($818.7m in Q3 2026).

---

## 404. UPL (UPL.NS) — crop protection revenue
*Exposure: Weak. Lead: Useful (about 28 days, in name only).*
*Sources: FAO Locust Watch; EPPO Global Database.*

**Data to collect.** FAO Locust Watch monthly bulletins and briefs, new pest findings for India and Africa from the EPPO reporting service read by hand, and UPL's quarterly revenue (Rs 11,860 crore in the quarter to September 2026).

**Build steps.**
1. From each monthly bulletin, record the threat level for India, Pakistan, East Africa and Arabia.
2. Mark quarters where swarms reached farmland in a country where UPL sells.
3. Compare UPL's revenue growth in marked quarters with unmarked ones.
4. Start a log of new bulletins now, so the next upsurge can be followed live.

**First one-day test.** Mark the 2019 to 2021 upsurge quarters and look at UPL's India and Africa revenue comments in those results.

**What would prove it wrong.** Revenue in marked quarters is no different, or the company never mentions locusts. One upsurge is too few to settle it, so treat any result as an anecdote.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

## 409. FMC Corporation (FMC) — crop protection revenue
*Exposure: Weak. Lead: Short (about 10 to 25 days, in name only).*
*Sources: CIMMYT RustTracker; EPPO Global Database; FAO Locust Watch.*

**Data to collect.** Dated wheat rust reports copied by hand from the CIMMYT RustTracker, new pest findings from the EPPO reporting service, monthly desert locust bulletins from FAO, and FMC's quarterly revenue by region since 2019.

**Build steps.**
1. Start a log now: one row per new outbreak report with date, pest, crop and country.
2. Back-fill the log from the archives, discarding undated rust items.
3. Count reports per quarter in countries where FMC sells.
4. Compare the count with regional revenue one and two quarters later.

**First one-day test.** Count locust bulletins at threat level and EPPO first findings per quarter for 2019 to 2026 and plot against FMC revenue.

**What would prove it wrong.** No visible link, which is the expected result: Q3 2026 revenue fell to $106m because of distributor stocks and a $639m commercial reset, not pests. The tracked pests strike where FMC sells little.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

# Crop conditions

## 123. Adecoagro (AGRO) — sugarcane crushed
*Exposure: Medium. Lead: Useful (about 35 days).*
*Sources: USDA Crop Explorer; NASA GLAM; NOAA ENSO Diagnostic Discussion.*

**Data to collect.** Ten-day rainfall charts for Mato Grosso do Sul from USDA Crop Explorer, copied by hand; greenness for the same area from NASA GLAM; the monthly NOAA El Nino outlook; Adecoagro's quarterly tons crushed since 2011.

**Build steps.**
1. Record rainfall for each quarter against normal.
2. Fit the year-on-year change in tons crushed to that rainfall gap, harvest quarters only.
3. Add greenness earlier in the year as a second input for sugar content per hectare.
4. Note the El Nino state each season and check whether wet quarters cluster in those years.
5. Adjust for new mills such as Caarapo.

**First one-day test.** Check September 2026: the company said above-average rain cut Q3 crushing by 5.1%. See whether the map shows it, then check five earlier wet quarters.

**What would prove it wrong.** Wet quarters on the map do not match falls in crushing in most past cases.

**Simple forecast to beat.** Tons crushed equal the same quarter last year.

---

## 257. Bunge Global (BG) — soybeans processed
*Exposure: Weak. Lead: Short (about 17 to 19 days).*
*Sources: USDA Crop Explorer; USDA WASDE; USDA Export Sales.*

**Data to collect.** The monthly WASDE Excel file for soybean production and crush in the US, Brazil and Argentina; crop condition charts from USDA Crop Explorer; weekly US export sales if the page proves live; Bunge's quarterly volume table (11,745 thousand tons processed in Q3 2026).

**Build steps.**
1. Record each month's crush forecast for the three countries and its change from the month before.
2. Sum the changes over each quarter.
3. Fit the year-on-year change in Bunge's processed tons to that sum.
4. Add a flag for drought years in Argentina or Brazil from the condition charts.
5. Keep periods before and after the 2025 Viterra merger separate.

**First one-day test.** Compare Bunge's processed volume with the Argentine crush forecast through the 2023 drought.

**What would prove it wrong.** Processed volume barely moves in drought years because Bunge shifts crushing to other regions.

**Simple forecast to beat.** Tons processed equal the same quarter last year.

---

## 268. The Andersons (ANDE) — Agribusiness results
*Exposure: Weak. Lead: Useful (about 33 days).*
*Sources: USDA Crop Explorer; USDA NASS Quick Stats; US Drought Monitor.*

**Data to collect.** Weekly corn and soybean condition ratings and harvest progress for the states around its grain elevators, from the NASS Quick Stats API; weekly drought grades by state from the US Drought Monitor; the company's quarterly Agribusiness revenue and adjusted profit.

**Build steps.**
1. Pull end-of-September ratings and harvest progress for each state since 2010.
2. Pull the share of each state in drought for the same weeks.
3. Build two numbers per year: crop size against trend and harvest lateness.
4. Fit third and fourth quarter Agribusiness profit to both.

**First one-day test.** Check 2026: the company cited a late eastern harvest and western drought for Q3 (adjusted profit $40.4m). See whether both show in the data, then check two earlier drought years.

**What would prove it wrong.** Profit rises in poor-crop years as often as it falls, because the company earns on price gaps as well as volume.

**Simple forecast to beat.** Segment profit equals the same quarter last year.

---

## 292. SLC Agricola (SLCE3) — crop yields
*Exposure: Strong. Lead: Short (about 14 days at best).*
*Sources: USDA Crop Explorer; NASA GLAM; Open-Meteo.*

**Data to collect.** Crop greenness by district from NASA GLAM for the areas where the company farms; rainfall and soil moisture charts from USDA Crop Explorer; daily rain from Open-Meteo if its non-commercial terms allow; the company's reported soybean, cotton and corn yields for about 18 harvests.

**Build steps.**
1. List the farms and their districts with planted area per crop.
2. For each district and year, take greenness during soybean pod fill (January and February) against the 2000-onward average.
3. Weight districts by planted area.
4. Fit reported soybean yield to the weighted figure.
5. Repeat for cotton using April and May.

**First one-day test.** For Mato Grosso alone, compare February greenness with reported soybean yield for ten years.

**What would prove it wrong.** Dry or wet years on the maps do not line up with low reported yields, or the company's own quarterly estimate is always closer.

**Simple forecast to beat.** Yield equals the company's initial budget (the 2025/26 record of 4,125 kg per hectare beat budget by 2.2%).

---

# Store openings and closures

## 340. Starbucks (SBUX) — North America net new stores
*Exposure: Medium. Lead: Useful (about 25 days).*
*Sources: All The Places; Overpass Turbo.*

**Data to collect.** The weekly US and Canada files from All The Places (starbucks_us.py and starbucks_ca.py), an OpenStreetMap count from Overpass Turbo as a cross-check, and reported North America store counts (18,176 at 27 Sep 2026, a net fall of 135 in the quarter).

**Build steps.**
1. Download both files each week and keep every copy.
2. Key each store by its store number.
3. List openings and closures between weeks, confirmed over three weeks.
4. Split company-run from licensed stores if the file carries that field.
5. Sum the net change over the fiscal quarter.

**First one-day test.** Count stores in the latest two files and compare with 18,176.

**What would prove it wrong.** The file's net change misses the reported figure by more than 50 stores in two quarters running.

**Simple forecast to beat.** Net new stores equal a quarter of the company's yearly guidance, adjusted for any closure round it has announced.

---

## 351. Five Below (FIVE) — net new stores
*Exposure: Strong. Lead: Useful (about 25 days).*
*Sources: All The Places; Foursquare Open Source Places.*

**Data to collect.** The weekly file from All The Places (the scraper is five_below_us.py), each Foursquare Open Source Places release as a slower second count, and reported stores (2,022 at 1 Aug 2026, 52 net new in the quarter).

**Build steps.**
1. Download the weekly file and keep every copy.
2. Key each store by store number.
3. List openings and closures between weeks, confirmed over three weeks, and drop any store marked as coming soon.
4. Sum the net change over the fiscal quarter.
5. Multiply net new stores by typical first-year sales per store to get the added sales.

**First one-day test.** Count stores in the latest file and compare with 2,022 plus the guided 40 for Q3.

**What would prove it wrong.** The count is no closer to the reported figure than the company's own guidance was.

**Simple forecast to beat.** Net new stores equal the company's guidance for the quarter (about 40 for Q3).

---

## 355. H&M (HM B) — store count and net closures
*Exposure: Medium. Lead: Short (about 17 to 20 days).*
*Sources: All The Places; Overpass Turbo.*

**Data to collect.** The weekly H&M file from All The Places (scraper hm.py), an OpenStreetMap count from Overpass Turbo as a cross-check, and the reported store count each quarter (4,023 at 31 Aug 2026).

**Build steps.**
1. Download the H&M file each week and keep every copy.
2. Give each store a key from its address or store number.
3. List stores that appear or vanish between weeks, and accept a change only after it holds for three weeks.
4. Count stores by country on the last day of each quarter.
5. Compare with the reported total, allowing for the group's other chains that the file leaves out.

**First one-day test.** Count stores in the latest file and compare with 4,023.

**What would prove it wrong.** The gap between the file and the reported count changes from quarter to quarter by more than the 95 stores closed in a year.

**Simple forecast to beat.** The store count falls by the same number as in the same quarter last year.

---

## 394. Macy's (M) — store count and closures
*Exposure: Weak. Lead: Little or none.*
*Sources: All The Places; Overpass Turbo.*

**Data to collect.** The weekly Macy's file from All The Places (scraper macys.py, plus the Backstage and Bloomingdale's files), the company's January closure lists, and the yearly store count (665 in the latest annual report).

**Build steps.**
1. Download the files each week and keep every copy.
2. Mark each store on the company's closure list.
3. Record the week each listed store leaves the file.
4. Flag any store that vanishes without being on a list.

**First one-day test.** Check whether the 14 stores named in January 2026 are still in the latest file.

**What would prove it wrong.** Stores stay in the file for months after they shut, so the dates are useless.

**Simple forecast to beat.** Closures happen as the company announced them.

This is a running check, not a forecast: Macy's names stores before they close and states the sales effect itself (about $145m a year). The only new information is a closure outside the plan.

---

## 398. Chagee (CHA) — teahouse count and net openings
*Exposure: Weak. Lead: Long (about 50 days, for the small visible part only).*
*Sources: All The Places; OpenStreetMap; Wayback Machine.*

**Data to collect.** There is no Chagee scraper in All The Places, so collect what exists: OpenStreetMap points tagged with the brand, and the company's overseas store-finder pages as saved by the Wayback Machine. Also the reported teahouse counts (7,639 at 30 June 2026; 7,240 in Greater China, 399 overseas).

**Build steps.**
1. Each week, count Chagee points in OpenStreetMap by country and write the number in a log.
2. Copy by hand the overseas store lists from the company's store finder, and note past versions in the Wayback Machine.
3. Compare the logged overseas count with the reported 399.
4. Track the weekly change overseas only.

**First one-day test.** Count the mapped points per country today and divide by the reported totals.

**What would prove it wrong.** The maps hold under a tenth of the Greater China teahouses, which is the likely result; then closures in China cannot be seen.

**Simple forecast to beat.** Next quarter's net openings equal last quarter's 108.

---

## 399. Mixue (2097.HK) — store count
*Exposure: Weak. Lead: Long (about 50 days, for the small visible part only).*
*Sources: All The Places; OpenStreetMap; Wayback Machine.*

**Data to collect.** There is no Mixue scraper in All The Places. Collect OpenStreetMap points tagged with the brand, mainly in Indonesia and Vietnam, and the half-year store counts (63,987 at 30 June 2026; 59,609 in mainland China, 4,378 overseas).

**Build steps.**
1. Each week, count Mixue points in OpenStreetMap by country and log the number.
2. Note by hand any country store lists the company publishes, and look for older versions in the Wayback Machine.
3. Compare the mapped overseas count with the reported 4,378.
4. Follow the direction of the overseas count from one half year to the next.

**First one-day test.** Count mapped points in Indonesia today and compare with any published figure for that country.

**What would prove it wrong.** The mapped count rises while the reported overseas count falls, showing volunteers are still drawing old shops, not recording new ones.

**Simple forecast to beat.** Net additions in the half equal those of the previous half (4,164).

---

## 411. Advance Auto Parts (AAP) — store count and closures
*Exposure: Weak. Lead: Short (about 19 to 20 days).*
*Sources: All The Places.*

**Data to collect.** The weekly file from All The Places (advance_auto_parts_us.py) and the store table in each earnings release (4,325 stores at 10 Oct 2026; 17 opened, 3 closed in the quarter).

**Build steps.**
1. Download the file each week and keep every copy.
2. Key each store by store number or address.
3. List openings and closures between weeks, confirmed over three weeks.
4. Sum them over the company's fiscal quarter, which is twelve or sixteen weeks.
5. Compare with the release table.

**First one-day test.** Count stores in the latest file against 4,325 and see whether Carquest stores are included.

**What would prove it wrong.** The file's opening count is off by more than five in a quarter when only 17 opened.

**Simple forecast to beat.** Openings run at an even pace toward the guided 30 to 35 for the year, and closures are near zero.

The closure programme has ended, so expect this to confirm guidance, not to change a revenue view.

---

# Store spacing and cannibalisation

## 373. Casey's (CASY) — same-store fuel gallons and inside sales
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: Overpass Turbo; All The Places; EIA open data.*

**Data to collect.** Weekly store positions from All The Places (caseys_general_store_us.py), rival petrol stations from OpenStreetMap through Overpass Turbo, weekly Midwest petrol demand from the energy agency, and reported same-store figures (gallons down 0.3%, inside sales up 3.2% in the quarter to 31 July 2026).

**Build steps.**
1. Keep each weekly file and date every store by the first week it appears.
2. For each older store, find the nearest Casey's added in the past year and the distance to it.
3. Compute the share of older stores with a new Casey's within five miles.
4. Sum Midwest petrol demand over the fiscal quarter against a year earlier.
5. Fit same-store gallons to petrol demand, then see if the overlap share explains what is left.

**First one-day test.** Compare eight quarters of same-store gallons with Midwest petrol demand.

**What would prove it wrong.** Fewer than one store in twenty has a new neighbour, so overlap cannot move the figure.

**Simple forecast to beat.** Same-store gallons change by the midpoint of company guidance.

---

## 375. Dutch Bros (BROS) — same-shop sales growth
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: All The Places; Overpass Turbo; QGIS.*

**Data to collect.** Weekly shop positions from All The Places (dutch_bros.py), drive-through rivals from OpenStreetMap through Overpass Turbo, and reported same-shop sales growth (4.4% systemwide in Q3 2026).

**Build steps.**
1. Keep each weekly file and date every shop by the first week it appears.
2. Load the positions into QGIS.
3. For each shop older than 15 months, find the distance to the nearest shop opened in the past year.
4. Compute the share of older shops with a new neighbour within three miles.
5. Chart that share beside same-shop sales growth each quarter.

**First one-day test.** From the latest file alone, map the distance from each shop to its nearest neighbour and see how many sit within three miles.

**What would prove it wrong.** The share with a new neighbour rises while same-shop growth also rises in most quarters.

**Simple forecast to beat.** Same-shop growth equals last quarter's.

The company clusters shops on purpose and gives no figure for the drag, so read this as a direction, not a number.

---

## 412. Zabka (ZAB.WA) — like-for-like sales growth
*Exposure: Weak. Lead: Short (about 20 days).*
*Sources: All The Places; Overpass Turbo; QGIS.*

**Data to collect.** Weekly shop positions from All The Places (zabka_pl.py), an OpenStreetMap cross-check through Overpass Turbo, and reported like-for-like growth (3.5% in Q3 2026) and store count (13,405).

**Build steps.**
1. Keep each weekly file and date every shop by the first week it appears.
2. Load the positions into QGIS.
3. For each shop older than a year, count Zabka shops opened in the past year within 300 metres.
4. Compute the share of older shops with at least one new neighbour.
5. Chart that share beside like-for-like growth each quarter.

**First one-day test.** From the latest file, measure the distance from each shop to its nearest neighbour in one city, such as Warsaw.

**What would prove it wrong.** The share barely moves between quarters because the network is already dense, so it cannot explain a fall from 4.5% to 3.5%.

**Simple forecast to beat.** Like-for-like growth equals the average of the last four quarters.

---

# Flight data

## 131. JetBlue (JBLU) — quarterly unit revenue and capacity
*Exposure: Medium. Lead: Useful (about 25 days).*
*Sources: TSA passenger volumes; BLS data; adsb.lol.*

**Data to collect.** TSA daily screening counts from 2019, copied by hand; the BLS airline fares index; a count of JetBlue flights from adsb.lol; JetBlue's quarterly capacity and unit revenue (revenue per seat flown one mile), plus its guidance ranges.

**Build steps.**
1. Copy the screening table into a sheet and take seven-day averages against a year earlier.
2. Average by quarter and add the year-on-year change in the fares index.
3. Fit JetBlue's reported unit revenue change against that sum.
4. Count JetBlue flights for a capacity check against guidance.
5. Compare the fitted value with the middle of the company's guidance range.

**First one-day test.** Line up quarterly screening growth plus fares growth against JetBlue's unit revenue change since 2022.

**What would prove it wrong.** The middle of guidance beats the fitted value in most quarters. In Q3 2026 unit revenue rose 18.4% on capacity up 2.3%, mostly fares following fuel.

**Simple forecast to beat.** The middle of the company's latest guidance range.

One national total cannot show JetBlue's own routes, so treat this as a market check.

---

## 153. Athens Airport (AIA) — monthly passengers
*Exposure: Strong. Lead: Little or none (under 7 days).*
*Sources: Eurocontrol performance data; adsb.lol; Google Trends.*

**Data to collect.** Eurocontrol daily flights at Athens from 2016; a daily count from adsb.lol; Google Trends interest in flights to Athens; the airport's monthly passengers (about 3.2 million in October 2026).

**Build steps.**
1. Sum Eurocontrol flights by month and divide reported passengers by them.
2. Fit that coefficient separately for each calendar month.
3. Keep a daily flight count for the current month from the tracker.
4. Download search interest in one query covering several years and test whether it leads passengers by one to three months.

**First one-day test.** Chart monthly flights against passengers for 2023 to 2025.

**What would prove it wrong.** Search interest adds nothing once last year's month is known, and the flight count misses by more than the simple forecast.

**Simple forecast to beat.** Last year's month times the year-to-date growth rate (about 4.1%).

The airport reports about 6 days after month end, so the flight count is a running check, not a forecast. Only the untested search signal could give real lead.

---

## 222. Lufthansa (LHA) — quarterly flights and passengers
*Exposure: Strong. Lead: Useful (about 30 days).*
*Sources: adsb.lol; Eurocontrol performance data; OpenSky Network.*

**Data to collect.** A daily count of flights by each group airline from adsb.lol; Eurocontrol daily departures at Frankfurt, Munich, Zurich and Vienna from 2016; the group's quarterly flights, passengers and load factor (285,783 flights, 41.05 million passengers and 86.4% in Q3 2026).

**Build steps.**
1. List the call-sign prefixes of every group airline.
2. Start a daily recorder now; OpenSky history needs a research application and is for the backtest only.
3. Sum flights by quarter and fit the coefficient against reported flights.
4. Turn flights into passengers with last year's passengers per flight for that quarter.
5. Meanwhile, backtest with hub-airport departures.

**First one-day test.** Compare quarterly Eurocontrol departures at the four hubs with reported group flights since 2016.

**What would prove it wrong.** Hub departures and reported flights move in opposite directions in more than a third of quarters.

**Simple forecast to beat.** Flights and passengers equal the same quarter last year times the latest quarter's growth rate.

The count reads volume only: flights fell 3% in Q3 2026 while revenue rose 9%.

---

## 225. Flughafen Wien (FLU) — monthly passengers and movements
*Exposure: Strong. Lead: Short (about 12 to 19 days).*
*Sources: Eurocontrol performance data; adsb.lol.*

**Data to collect.** Eurocontrol daily arrivals and departures at Vienna from 2016; a live daily count from adsb.lol; the airport's monthly passengers and movements (2,910,597 passengers in September 2026).

**Build steps.**
1. Download the Eurocontrol airport files and sum Vienna flights by month.
2. Divide reported passengers by flights to get passengers per flight for each past month.
3. Start a daily recorder of Vienna arrivals and departures, since the official files arrive after the airport's own release.
4. Forecast passengers as recorded flights times last year's passengers per flight for that month.
5. Adjust when a low-cost airline adds or removes a base.

**First one-day test.** Compare monthly Eurocontrol flights with reported movements for 2023 to 2025.

**What would prove it wrong.** Passengers per flight shifts by more than 5% year on year in most months, as it may have in 2026 when low-cost airlines left.

**Simple forecast to beat.** Last year's month times the latest month's year-on-year change (down 7.5% in September 2026).

The release date for 2026 months is unverified, so log it each month.

---

## 296. Wizz Air (WIZZ) — monthly passengers and seats
*Exposure: Strong. Lead: Little or none (about 3 days).*
*Sources: adsb.lol; Eurocontrol performance data; OurAirports data.*

**Data to collect.** A daily log of flights under Wizz Air call signs from adsb.lol, with aircraft type; Eurocontrol daily flights at Wizz's main bases for cross-checks; the airport table from OurAirports; Wizz's monthly passengers, seats and load factor (share of seats filled).

**Build steps.**
1. Start a daily recorder of Wizz flights now; the tracker does not state its history depth.
2. Give each aircraft type its seat count and sum flights times seats per month.
3. Fit the coefficient between your seat total and the reported seats (about 8.36 million in October 2026).
4. Multiply by last year's load factor for that month to get passengers.

**First one-day test.** Count one week of Wizz flights from the tracker's history view and scale it to reported monthly seats.

**What would prove it wrong.** The coefficient drifts by more than 3% between months, which means coverage gaps.

**Simple forecast to beat.** Last year's month times the latest year-on-year growth rate (19.8% in October 2026).

Wizz reports about 3 days after month end, so this is a running check, not a forecast.

---

# Electric-vehicle registrations

## 242. Fastned (FAST) — quarterly energy sold and sessions
*Exposure: Medium. Lead: Short (about 15 days).*
*Sources: RDW open data (Netherlands); EU-EVs.*

**Data to collect.** The count of battery-electric cars registered in the Netherlands from the RDW API; registrations in Fastned's other countries from EU-EVs, read by hand; Fastned's quarterly energy sold, sessions and station count (67 GWh, 2.3 million and 451 in Q3 2026).

**Build steps.**
1. Build the Dutch electric fleet by quarter end from RDW.
2. Add new registrations in the other countries to approximate fleet growth there.
3. Compute energy per station per quarter from Fastned's updates.
4. Forecast energy as last year's energy per station times fleet growth, times the current station count.
5. Add half a quarter of sales for stations opened in the quarter.

**First one-day test.** Compare year-on-year Dutch fleet growth with growth in Fastned's energy per station since 2021.

**What would prove it wrong.** Energy per station grows much slower than the fleet for several quarters, as home charging or rivals take the gain. In Q3 2026 it held: 27% against 29%.

**Simple forecast to beat.** Same quarter last year times the latest quarter's growth (43%).

---

## 312. Kempower (KEMPOWR) — quarterly order intake
*Exposure: Weak. Lead: Useful (about 30 days).*
*Sources: EU-EVs; Alternative Fueling Station Locator.*

**Data to collect.** Battery-electric registrations by country from EU-EVs, read by hand; fast-charging ports by opening date from the Alternative Fueling Station Locator; Kempower's quarterly order intake since its December 2021 listing (EUR 60.8 million in Q3 2026).

**Build steps.**
1. Download the US and Canada station file and count fast-charging ports opened per quarter.
2. Copy European registrations per quarter.
3. Compute year-on-year changes for both.
4. Fit order intake growth against both, with lags of zero to two quarters.
5. Keep whichever lag works and drop a signal that adds nothing.

**First one-day test.** Chart quarterly new fast-charging ports in North America against Kempower's order intake.

**What would prove it wrong.** Registrations rise while orders fall, as in 2026 in Europe, in more than half of quarters.

**Simple forecast to beat.** Order intake equals the average of the last four quarters.

Orders follow operators' spending plans, so registrations are background, not a direct driver. The US database does not name the charger maker.

---

## 393. Leapmotor (9863.HK) — European sales
*Exposure: Weak. Lead: Little or none (about 1 day).*
*Sources: EU-EVs; RDW open data (Netherlands); CnEVPost.*

**Data to collect.** Leapmotor registrations by model from EU-EVs, read by hand; Dutch registrations from the RDW API; monthly deliveries and any export figure from CnEVPost (106,127 deliveries in October 2026; exports above 27,000 in September 2026).

**Build steps.**
1. Pull Dutch Leapmotor registrations by day since late 2024.
2. Copy the tracker's country totals monthly and check the Dutch line against RDW.
3. Log each export figure the company gives.
4. Fit the ratio of registrations to exports, lagged by one to three months.

**First one-day test.** Chart monthly Dutch registrations against the company's export figures for 2026.

**What would prove it wrong.** The ratio swings by more than half between months, meaning stock at ports hides the link.

**Simple forecast to beat.** This month's exports equal last month's.

The company reports total deliveries the next morning, so this is an after-the-fact read on how many exported cars reach drivers, not a forecast. Cars built in Spain from October 2026 will not show as exports.

---

## 407. BMW (BMW) — quarterly battery-electric deliveries
*Exposure: Weak. Lead: Short (about 9 to 12 days).*
*Sources: EU-EVs; KBA new registrations (Germany); RDW open data (Netherlands).*

**Data to collect.** Battery-electric BMW and MINI registrations from EU-EVs, read by hand; German monthly tables from KBA, downloaded by hand; Dutch registrations from the RDW API; BMW's quarterly electric deliveries, global and Europe (110,257 and 81,941 in Q3 2026).

**Build steps.**
1. List BMW's and MINI's electric models.
2. Pull Dutch registrations by model and day through the API.
3. Copy German and tracker figures each month and note where they disagree.
4. Sum by quarter and fit the coefficient against reported European electric deliveries.
5. Scale to global with Europe's recent share (74% in Q3 2026).

**First one-day test.** Compare Dutch plus German electric BMW registrations with reported European electric deliveries for the last eight quarters.

**What would prove it wrong.** The fitted share of Europe covered by the tracked countries moves by more than a tenth between quarters.

**Simple forecast to beat.** Last quarter's European electric deliveries times last year's seasonal change.

The tracker names no sources, and electric cars are only 20% of BMW's deliveries, so this reads adoption more than revenue.

---

# Shipment records

## 160. Lovesac (LOVE) — quarterly net sales
*Exposure: Strong. Lead: Short (roughly 10 to 25 days, unverified).*
*Sources: ImportYeti.*

**Data to collect.** Monthly US sea shipment counts under Lovesac's name from ImportYeti, copied by hand from 2018, and quarterly net sales ($161.2m in the quarter ended 2 Aug 2026).

**Build steps.**
1. Copy the monthly counts into a sheet.
2. Because there are few shipments a month, use a rolling six-month sum, not single months.
3. Line the sums up with fiscal quarters, which end around the start of February, May, August and November.
4. Compare the year-on-year change with net sales growth one and two quarters later.

**First one-day test.** Count the shipments in a typical month. If it is under ten, the series is too thin to use quarterly and should be read as a yearly trend only.

**What would prove it wrong.** The six-month sum moves by a third between periods while sales barely change, showing the count reflects vessel timing and stock decisions, not demand.

**Simple forecast to beat.** The midpoint of management's own quarterly sales guidance.

---

## 169. YETI (YETI) — quarterly net sales
*Exposure: Strong. Lead: Short (roughly 10 to 25 days, unverified).*
*Sources: ImportYeti.*

**Data to collect.** The monthly count of US sea shipments shown for YETI's importing names on ImportYeti, from 2018, and quarterly net sales with the US part ($390.3m of $509.4m in the quarter ended 3 Oct 2026).

**Build steps.**
1. Search the site by hand for every YETI importing name and note which carry the shipments.
2. Copy the monthly counts into a sheet. The site refuses automated readers.
3. Sum by fiscal quarter and take the change on a year earlier.
4. Compare that change with US net sales growth in the same quarter and in the next one.
5. Keep whichever timing fits better.

**First one-day test.** Copy counts for 2023 to 2026 and see whether shipment growth and US sales growth move the same way in at least eight of twelve quarters.

**What would prove it wrong.** The counts stop or thin out (the name has been hidden at customs), or direction matches no better than a coin toss.

**Simple forecast to beat.** US net sales grow at last quarter's year-on-year rate.

---

## 248. Mattel (MAT) — quarterly net sales
*Exposure: Medium. Lead: Short (roughly 5 to 20 days, unverified).*
*Sources: ImportYeti; Google Trends.*

**Data to collect.** Monthly US sea shipment counts under Mattel's importing names from ImportYeti, copied by hand; weekly US Google Trends for Barbie and Hot Wheels in one query; quarterly North America net sales ($1,014.0m of $1,806.7m in Q3 2026).

**Build steps.**
1. List Mattel's importing names and copy monthly counts from 2015.
2. Compare each month only with the same month a year earlier, because shipments peak before Christmas.
3. Sum June to September as the holiday build.
4. Average search interest by quarter, year on year.
5. Fit North America sales growth for the third and fourth quarters to both.

**First one-day test.** For the last ten years, check whether the June to September count predicted the direction of second-half North America sales.

**What would prove it wrong.** The count misses direction in half the years, which would suggest retailers importing toys under their own names carry too much of the volume.

**Simple forecast to beat.** Net sales grow at the midpoint of company guidance (1 to 4% for 2026).

---

## 295. Vita Coco (COCO) — net sales and coconut water volume
*Exposure: Strong. Lead: Little or none (the company reports at 22 days).*
*Sources: ImportYeti; USITC DataWeb.*

**Data to collect.** Monthly US sea shipment counts under the company's importing names from ImportYeti, including its former legal name All Market Inc, copied by hand; monthly US imports of coconut water by country from USITC DataWeb; quarterly Americas net sales ($198.6m of $243.8m in Q3 2026).

**Build steps.**
1. Search by hand for every name the company imports under.
2. Copy monthly counts and sum by quarter.
3. Find the coconut water tariff line in DataWeb and download monthly quantity.
4. Work out the company's rough share of national imports.
5. Compare both series with Americas volume growth.

**First one-day test.** Check that the names found account for a plausible number of containers for a company this size. If not, the importer is hidden or filed elsewhere.

**What would prove it wrong.** Shipment growth and reported volume growth differ in direction in a third of quarters.

**Simple forecast to beat.** Americas net sales grow at last quarter's rate. This is a running check on the first two months and an after-the-fact explanation, not a forecast.

---

## 339. SharkNinja (SN) — quarterly net sales
*Exposure: Medium. Lead: Short (roughly 5 to 20 days, unverified).*
*Sources: ImportYeti.*

**Data to collect.** Monthly US sea shipment counts for SharkNinja's importing names on ImportYeti, the supplier country of each, and quarterly net sales for the US and Canada ($1,313.7m of $1,976.4m in Q3 2026).

**Build steps.**
1. Find every importing name by hand and list them.
2. Copy monthly counts by supplier country into a sheet.
3. Sum by calendar quarter. Watch the split between China and other countries.
4. Compare year-on-year change in the total with domestic net sales growth, same quarter and one quarter later.

**First one-day test.** Copy the last eight quarters and check whether the total count rose in the quarters when domestic sales grew fastest.

**What would prove it wrong.** The total falls while sales grow 20%, which would mean the move out of China has changed the names or routes on the records and the count no longer follows the business.

**Simple forecast to beat.** Net sales grow at the midpoint of management's full-year guidance (18 to 19%).

---

## 388. Floor & Decor (FND) — net sales and comparable store sales
*Exposure: Medium. Lead: Short (roughly 5 to 20 days, unverified).*
*Sources: ImportYeti; All The Places.*

**Data to collect.** Monthly US sea shipment counts under Floor & Decor's name from ImportYeti, copied by hand; the weekly store list from All The Places (the floor_and_decor_us scraper exists); quarterly net sales and comparable store sales ($1,214.6m and down 1.4% in the quarter ended 24 Sep 2026).

**Build steps.**
1. Copy monthly shipment counts from 2017 and sum by fiscal quarter.
2. Save the weekly store file and count stores; check it against the company's 282 warehouse stores.
3. Forecast net sales as last year's sales per store times the average store count.
4. Test whether shipment growth adds anything to that forecast.
5. Treat shipments as a read on buying, not on shoppers.

**First one-day test.** Compare year-on-year shipment growth with comparable store sales over the last twelve quarters.

**What would prove it wrong.** Shipments keep rising through quarters of falling comparable sales, which shows they follow store openings and stock building only.

**Simple forecast to beat.** Comparable store sales equal the quarter-to-date figure management gave in its last release (about minus 3.8%).

---

# Distributor chip stock

## 391. Avnet (AVT) — quarterly sales and inventory
*Exposure: Weak. Lead: Useful (about 32 days).*
*Sources: Octopart; Wayback Machine.*

**Data to collect.** Units in stock at Avnet, Farnell and Newark for a fixed basket of common chips on Octopart, with the listed price; archived copies of the same pages; quarterly sales and inventory ($10.7bn and about $8.2bn for the 14-week quarter ended 3 Oct 2026).

**Build steps.**
1. Pick about thirty widely stocked parts across several chip makers.
2. Start a weekly hand log of Avnet-group units and price for each.
3. Read archive captures by hand for whatever past dates exist.
4. Build a stock index and a price index.
5. Compare the stock index with the change in reported inventory, and stock falling with prices rising against sales growth.

**First one-day test.** See whether Avnet-group stock is shown separately on the part pages and how many archive captures show it.

**What would prove it wrong.** The stock index falls in a quarter when reported inventory jumps, as it did by $2.1bn last quarter on memory chip prices.

**Simple forecast to beat.** The midpoint of management's sales guidance ($11.1bn to $11.4bn next quarter).

---

## 395. Microchip Technology (MCHP) — quarterly net sales
*Exposure: Weak. Lead: Useful (about 36 days).*
*Sources: Octopart; Wayback Machine.*

**Data to collect.** Distributor stock, in units, for a fixed basket of about thirty high-volume Microchip parts on Octopart; any archived copies of those part pages on the Wayback Machine; quarterly net sales ($1,621.5m in the quarter ended 30 Sep 2026).

**Build steps.**
1. Choose the basket and write down each page address.
2. Start a log now: note total stock per part by hand each week.
3. Look up each page in the archive by hand and record stock on every capture date found.
4. Turn each part into an index against its own average and take the median.
5. Compare the quarter-end index with net sales growth one and two quarters later.

**First one-day test.** Check five part pages in the archive. If fewer than one capture a quarter shows a stock figure, there is no usable history and only the forward log remains.

**What would prove it wrong.** The index shows no turn around the known 2023 to 2024 glut.

**Simple forecast to beat.** The midpoint of management's sales guidance.

---

# Rail traffic

## 173. CSX (CSX) — quarterly volume and intermodal
*Exposure: Medium. Lead: Little or none (the company posts its own weekly carloads).*
*Sources: AAR rail traffic; Port of Los Angeles container statistics.*

**Data to collect.** Weekly AAR carloads and intermodal units; CSX's own weekly reports from its investor file site; monthly loaded import containers at the Port of Los Angeles from 1995.

**Build steps.**
1. Copy the weekly industry and company series by commodity.
2. Compute CSX's share of national intermodal and of each commodity group.
3. Add the port's monthly loaded imports and test whether they lead CSX intermodal by one or two months.
4. Compare intermodal growth with carload growth as a rough sign of loads moving from trucks.

**First one-day test.** Check that weekly reports sum to the reported quarter (1.69 million units, 820,000 intermodal, in Q3 2026), then correlate port imports with CSX intermodal one month later.

**What would prove it wrong.** Port imports show no link to CSX intermodal at any delay, which is likely because CSX runs in the east and management said international volume was flat while domestic grew.

**Simple forecast to beat.** The sum of the company's own weekly reports. This is a running check and an after-the-fact explanation, not a forecast.

---

## 191. Union Pacific (UNP) — quarterly carloads by commodity
*Exposure: Medium. Lead: Little or none (the company posts its own weekly carloads).*
*Sources: AAR rail traffic.*

**Data to collect.** Weekly US carloads by commodity group and intermodal units from the AAR releases, and Union Pacific's own weekly carload reports from its investor site, both from 2015.

**Build steps.**
1. Copy both weekly series into a sheet by commodity group.
2. Divide the company's count by the national count to get its share of each commodity.
3. Chart the share over time to see where it is winning or losing against other railroads.
4. Compare intermodal growth with total carload growth as a rough sign of freight moving from road to rail.

**First one-day test.** Build the share table for 2026 and check that the weekly sum matches the reported quarter (about 2.29 million revenue carloads, 956,000 intermodal units in Q3 2026).

**What would prove it wrong.** Shares are flat within a point for years, so the industry report adds nothing to the company's own.

**Simple forecast to beat.** The sum of the company's own weekly reports. The use here is a running check and an explanation of share shifts, not a forecast.

---

## 195. Greenbrier (GBX) — railcar orders and deliveries
*Exposure: Weak. Lead: Short (10 to 20 days when orders are announced early; about 50 before results).*
*Sources: AAR rail traffic.*

**Data to collect.** Weekly North American carloads by commodity group from the AAR releases for twenty years; Greenbrier's quarterly orders, deliveries and backlog (3,400, 3,600 and 14,000 railcars for the quarter ended 31 Aug 2026).

**Build steps.**
1. Sum carloads by Greenbrier's fiscal quarters, which end in November, February, May and August.
2. Take year-on-year change and average it over two, three and four quarters.
3. Compare each average with orders in the following one to four quarters.
4. Repeat for chemicals and petroleum against tank car comments, and grain against hopper comments, where the company gives them.

**First one-day test.** Plot four-quarter traffic growth against orders since 2010 and look for any visible link.

**What would prove it wrong.** No delay gives a fit better than chance. That is a likely outcome: management tied the latest order pickup to tariffs, not traffic.

**Simple forecast to beat.** Orders equal the average of the last four quarters; deliveries equal management's guidance.

---

## 239. Core Natural Resources (CNR) — quarterly coal sales tons
*Exposure: Medium. Lead: Useful (about 30 days).*
*Sources: AAR rail traffic; EIA open data.*

**Data to collect.** Weekly US coal carloads from the AAR releases; weekly coal production by region from EIA open data; Core's quarterly tons by segment (8.2m high-heat thermal, 2.5m steelmaking, 13.5m Powder River Basin in Q3 2026).

**Build steps.**
1. Copy weekly coal carloads and sum by quarter.
2. Download regional production with a free key and sum Wyoming and northern Appalachia separately.
3. Divide Core's Powder River Basin tons by Wyoming production to get its share, and likewise in the east.
4. Forecast each segment as regional production times the recent share.
5. Add predecessor figures from CONSOL and Arch to lengthen the test.

**First one-day test.** Compute the Powder River Basin share for the seven quarters since the merger and see how steady it is.

**What would prove it wrong.** The share moves by more than a tenth of its level in most quarters, or eastern tons swing with vessel timing as in Q3 2026.

**Simple forecast to beat.** A quarter of the midpoint of full-year guidance (88.0m to 91.5m tons).

---

## 247. Knight-Swift (KNX) — truckload revenue per mile and volumes
*Exposure: Medium. Lead: Short (about 14 to 20 days).*
*Sources: AAR rail traffic; DAT Trendlines; Cass Freight Index.*

**Data to collect.** Weekly AAR intermodal units; the weekly national van spot rate and load-to-truck ratio from DAT Trendlines, noted by hand; monthly Cass shipments and truckload price indexes; Knight-Swift's quarterly truckload revenue per loaded mile and loaded miles (up 9.7% and down 3% in Q3 2026).

**Build steps.**
1. Copy the Cass indexes from 1990 and the AAR intermodal series.
2. Start a weekly log of DAT figures now, since only a chart is free.
3. Average each by quarter and take year-on-year change.
4. Fit revenue per loaded mile growth to the truckload price index and to spot rates one and two quarters earlier.
5. Test whether intermodal growth minus Cass shipment growth explains loaded miles.

**First one-day test.** Fit revenue per mile to the Cass truckload price index for 2018 to 2026.

**What would prove it wrong.** Adding rail intermodal improves the loaded-miles fit by nothing, showing road-to-rail shifts are too small to see.

**Simple forecast to beat.** Management's guidance for truckload revenue growth.

---

# German truck mileage

## 203. DHL Group (DHL) — German parcel and freight volumes
*Exposure: Weak. Lead: Useful (about 27 days).*
*Sources: German truck toll mileage index; Dashboard Deutschland.*

**Data to collect.** The daily truck toll mileage spreadsheet from the statistics office (2008 onward, seasonally adjusted series); Germany's monthly industrial production index, read by hand from Dashboard Deutschland; DHL's quarterly Parcel Germany volumes and European road freight revenue since 2015.

**Build steps.**
1. Average the daily index by month and by calendar quarter.
2. Test the owner's question first: compare the monthly change in mileage with the change in industrial production.
3. If that holds, compare the quarterly change in mileage with the change in Parcel Germany volumes, then with road freight revenue.
4. Keep only the DHL series that moves with mileage.

**First one-day test.** Chart year-on-year mileage against industrial production for 2015 to 2026 and count the months where they move the same way.

**What would prove it wrong.** Mileage tracks industrial production but not parcel volumes. This is likely: parcels follow online shopping and ride in vans that pay no truck toll.

**Simple forecast to beat.** Parcel volume growth equals last quarter's growth.

---

## 363. KION Group (KGX) — quarterly order intake
*Exposure: Weak. Lead: Short (about 20 days).*
*Sources: German truck toll mileage index; VDMA; ifo Business Climate Index.*

**Data to collect.** The daily truck toll mileage spreadsheet; the monthly ifo business climate figure for manufacturing and trade; monthly German machinery order changes copied by hand from VDMA press releases; KION's quarterly order intake by segment since 2013.

**Build steps.**
1. Average mileage by quarter and take the change on a year earlier.
2. Test whether mileage and the survey move ahead of machinery orders, the nearest measure of German industrial companies' demand.
3. Compare each with order intake at the forklift segment only (1,915m of 2,651m euros in Q3 2026).
4. Try the signal one and two quarters early, since firms order equipment after activity picks up.

**First one-day test.** Put eight years of quarterly mileage change next to forklift segment orders and count the quarters with the same direction.

**What would prove it wrong.** Direction matches in fewer than six quarters in ten. Q3 2026 is a warning: KION said its trucks missed strong market growth in Europe.

**Simple forecast to beat.** Order intake equals the average of the last four quarters.

---

## 367. thyssenkrupp (TKA) — steel and materials shipments
*Exposure: Weak. Lead: Useful (about 35 days).*
*Sources: German truck toll mileage index; worldsteel data; NASA FIRMS.*

**Data to collect.** The daily truck toll mileage spreadsheet; Germany's monthly crude steel output, copied by hand from the worldsteel press release; a monthly count of NASA FIRMS heat detections over the Duisburg steelworks; quarterly shipments in tonnes at Steel Europe and Materials Services, now named tk accelis.

**Build steps.**
1. Average mileage by the company's quarters (its year ends 30 September).
2. Test mileage against German crude steel output, as a check that it tracks heavy industry.
3. Compare the yearly change in mileage with the change in each segment's shipments.
4. Add steel output as a second input for Steel Europe only.
5. Use the heat count only to flag furnace stoppages.

**First one-day test.** Compare eight years of quarterly mileage change with Materials Services shipments.

**What would prove it wrong.** Shipments move with steel prices and stock cycles and not with mileage. Check that segment figures survive the tk accelis listing of 28 October 2026.

**Simple forecast to beat.** Shipments equal the same quarter a year earlier.

---

# European plant emissions

## 245. Heidelberg Materials (HEI) — European cement volumes
*Exposure: Medium. Lead: Little or none.*
*Sources: European Industrial Emissions Portal; Climate TRACE.*

**Data to collect.** Yearly carbon dioxide for each of the company's European cement works from the European Industrial Emissions Portal, 2007 onward; Climate TRACE cement plant estimates; the company's yearly and quarterly statements on European cement and clinker volumes.

**Build steps.**
1. List the company's European cement plants from the portal's operator field and its website.
2. Sum their emissions by year.
3. Compare the yearly change in that sum with the yearly change the company reported for Europe.
4. Split by country to see where plants ran harder.
5. Repeat with the modelled estimates for the most recent year the portal lacks.

**First one-day test.** Do steps 1 to 3 for Germany only.

**What would prove it wrong.** The yearly changes disagree in direction in more than a third of years, for example because clinker was stockpiled or blended down (clinker was 68.4% of cement in 2025).

**Simple forecast to beat.** Volumes change by the same percentage as last year.

This is an after-the-fact explanation of which plants ran harder, not a forecast.

---

## 305. Salzgitter (SZG) — crude steel production
*Exposure: Medium. Lead: Short (heat check only; emissions data gives none).*
*Sources: European Industrial Emissions Portal; Climate TRACE; NASA FIRMS.*

**Data to collect.** Yearly carbon dioxide per site from the European Industrial Emissions Portal for the Salzgitter works and the HKM works in Duisburg, 2007 onward; Climate TRACE plant estimates from 2015; NASA FIRMS heat detections over each site; the company's yearly and quarterly crude steel tonnes.

**Build steps.**
1. Download the portal file and keep the Salzgitter-linked sites.
2. Divide each year's emissions by reported tonnes.
3. Check that ratio is steady; if so, emissions measure utilisation.
4. Compare the modelled estimates with the portal for the same years.
5. Start a monthly log of heat detections per site now.

**First one-day test.** Chart yearly emissions against yearly crude steel.

**What would prove it wrong.** The ratio drifts by more than a tenth between years, or the heat count shows no drop in a known furnace outage.

**Simple forecast to beat.** Production equals the same period a year earlier, adjusted for HKM (consolidated from July 2026).

This explains past years and gives a running on or off check, not a forecast.

---

## 308. voestalpine (VOE) — crude steel production
*Exposure: Medium. Lead: Short (heat check only; emissions data gives none).*
*Sources: European Industrial Emissions Portal; Climate TRACE; NASA FIRMS.*

**Data to collect.** Yearly carbon dioxide for the Linz and Donawitz works from the European Industrial Emissions Portal, 2007 onward; Climate TRACE estimates for both; NASA FIRMS heat detections over each site; the crude steel production spreadsheet the company posts with every quarterly report.

**Build steps.**
1. Add the company's quarterly tonnes into calendar years, because the portal reports calendar years and the company's year ends in March.
2. Divide emissions by tonnes for each site and year.
3. Check the ratio is steady.
4. Compare with the modelled estimates.
5. Log monthly heat detections per site from now on.

**First one-day test.** Chart calendar-year emissions against calendar-year crude steel for Linz.

**What would prove it wrong.** The ratio moves more than a tenth between years. It will certainly break when the electric furnaces start in the first half of 2027.

**Simple forecast to beat.** Production equals the same quarter a year earlier.

This explains the past and gives a running on or off check, not a forecast.

---

# Machine working hours

## 177. Epiroc (EPI A) — orders received
*Exposure: Medium. Lead: Short (about 8 to 18 days).*
*Sources: Komatsu demand, orders and KOMTRAX.*

**Data to collect.** Komatsu's monthly book-to-bill ratio for mining equipment (orders divided by sales over six months), copied from its investor page; Epiroc's quarterly orders received, organic growth and large orders.

**Build steps.**
1. Copy the ratio history and save a dated copy each month.
2. Take the ratio at each quarter end and its change over three months.
3. Subtract large orders from Epiroc's total (SEK 790m of SEK 17,467m in Q3 2026).
4. Compare the ratio's level and change with Epiroc's organic order growth.
5. Try the ratio one quarter early.

**First one-day test.** Mark the quarters where the ratio was above 1 and see whether Epiroc's orders grew in them.

**What would prove it wrong.** Epiroc's orders grow just as often when the ratio is below 1.

**Simple forecast to beat.** Orders equal last quarter's, adjusted by the usual seasonal step.

---

## 196. Kubota (6326) — North American machinery revenue
*Exposure: Weak. Lead: Useful (about 20 to 30 days).*
*Sources: Komatsu demand, orders and KOMTRAX; AEM market data.*

**Data to collect.** Komatsu's monthly KOMTRAX hours for North America; the equipment makers' association's monthly summary of US and Canadian tractor sales, copied by hand, using the small tractor classes; Kubota's quarterly North American revenue for farm and construction machinery.

**Build steps.**
1. Copy the hours and the tractor unit counts each month and start a log now, since older summaries are hard to find.
2. Sum tractor units by quarter; average hours by quarter.
3. Take changes on a year earlier.
4. Compare tractor units with farm revenue and hours with construction revenue.
5. Convert Kubota's yen figures to dollars at the quarter's average rate.

**First one-day test.** Compare the last eight quarters of small tractor sales with Kubota's North American farm revenue change.

**What would prove it wrong.** Shipments to dealers and retail sales move apart for several quarters, or large-machine hours show no link to compact machine revenue.

**Simple forecast to beat.** North American revenue equals the same quarter a year earlier.

---

## 261. Hitachi Construction Machinery (6305) — revenue by region
*Exposure: Weak. Lead: Short (about 9 to 19 days).*
*Sources: Komatsu demand, orders and KOMTRAX.*

**Data to collect.** Komatsu's monthly KOMTRAX working hours by region and its regional demand figures, copied from its investor page; Hitachi's quarterly revenue by region from its results presentations.

**Build steps.**
1. Copy the full hours history into a sheet and save a dated copy each month, since the page can change without notice.
2. Average hours by quarter and take the change on a year earlier, region by region.
3. Match each Komatsu region to the nearest Hitachi region.
4. Compare changes, with hours in the same quarter and one quarter earlier.
5. Convert Hitachi revenue to local currency where the company gives the rate.

**First one-day test.** North America and Europe only: quarterly hours change against Hitachi's regional revenue change.

**What would prove it wrong.** Same direction in fewer than six quarters in ten, which would say a rival's fleet does not speak for Hitachi.

**Simple forecast to beat.** Regional revenue equals the same quarter a year earlier.

---

## 314. Sany Heavy Industry (600031) — China revenue
*Exposure: Weak. Lead: Short (about 10 to 20 days).*
*Sources: Komatsu demand, orders and KOMTRAX; China NBS output data.*

**Data to collect.** Komatsu's monthly KOMTRAX hours for China; monthly excavator output from the statistics bureau's release; Sany's quarterly revenue and its half-yearly home and overseas split (61.33% overseas in the first half of 2026).

**Build steps.**
1. Copy China hours and take each month against the same month a year earlier.
2. Add January and February together before comparing, to remove the Chinese New Year shift.
3. Do the same with excavator output.
4. Estimate Sany's China revenue from the half-yearly split.
5. Compare half-year changes in hours and output with the change in China revenue.

**First one-day test.** Chart the yearly change in China hours against national excavator output.

**What would prove it wrong.** Hours and output disagree with each other, or neither matches Sany's home revenue.

**Simple forecast to beat.** China revenue grows at the same rate as the last half year.

---

## 316. United Rentals (URI) — rental revenue and fleet productivity
*Exposure: Weak. Lead: Little or none (about 1 to 11 days).*
*Sources: Komatsu demand, orders and KOMTRAX; Census economic indicators.*

**Data to collect.** Komatsu's monthly KOMTRAX hours for North America; monthly US construction spending from the Census Bureau; United Rentals' quarterly rental revenue and fleet productivity change.

**Build steps.**
1. Average hours by quarter and take the change on a year earlier.
2. Do the same for construction spending.
3. Compare both with the fleet productivity change (up 6.5% in Q3 2026).
4. Compare with general rentals revenue only, leaving out specialty.

**First one-day test.** Line up three years of quarterly hours change with fleet productivity.

**What would prove it wrong.** Fleet productivity follows rental rates and mix, not hours.

**Simple forecast to beat.** Fleet productivity change equals last quarter's.

The company reports 21 days after quarter end, about when the last month's hours appear. Use this as a running check during the quarter, from the first two months, or to explain a result afterwards. It is not a forecast.

---

# Office attendance

## 189. SL Green (SLG) — Manhattan occupancy and leasing
*Exposure: Medium. Lead: Short (about 14 days).*
*Sources: Kastle Back to Work Barometer; MTA ridership (New York).*

**Data to collect.** Kastle's weekly New York attendance, daily subway entries at Midtown stations, and SL Green's quarter-end Manhattan same-store occupancy, leases signed and square feet since 2020.

**Build steps.**
1. Download daily station entries from the state open-data portal and sum the Midtown stations by quarter.
2. Copy Kastle's New York figure by hand each week.
3. Enter occupancy and leasing volume from each earnings release.
4. Test attendance against leasing in the same quarter and one to four quarters later.
5. Keep only a lag that holds in both halves of the history.

**First one-day test.** Plot quarterly Midtown entries against square feet leased (591,108 in Q3 2026) and look for any shared turning point.

**What would prove it wrong.** Leasing volume swings with a handful of large deals and shows no relation to attendance at any lag.

**Simple forecast to beat.** Occupancy equals last quarter's (95.0%); leasing equals the four-quarter average.

---

## 202. Aramark (ARMK) — US business dining growth
*Exposure: Weak. Lead: Useful (about 38 days).*
*Sources: Kastle Back to Work Barometer.*

**Data to collect.** Kastle's weekly office attendance for ten US cities, Aramark's quarterly organic growth for US food and support services, and Business & Industry revenue from the notes to the filed accounts where given.

**Build steps.**
1. Copy the weekly Kastle figures by hand and keep a log from now on.
2. Average them over each Aramark fiscal quarter (the latest ended 2 October 2026).
3. Take the change on the same quarter a year earlier.
4. Build the Business & Industry growth series from the filings, adjusting for the extra week in fiscal 2025.
5. Compare the two series quarter by quarter from 2022.

**First one-day test.** Find Business & Industry revenue in the last eight quarterly filings and see whether its growth ever slowed when attendance did.

**What would prove it wrong.** Sector growth tracks contract wins named on earnings calls and shows no link to attendance.

**Simple forecast to beat.** US organic growth equals the average of the last four quarters (12% in the latest).

---

## 318. Compass Group (CPG) — Business & Industry organic growth
*Exposure: Weak. Lead: Useful (about 14 to 48 days).*
*Sources: Kastle Back to Work Barometer; MTA ridership (New York); TfL open data (London).*

**Data to collect.** Kastle's weekly office attendance for ten US cities, daily New York subway entries, London Underground station entries, and every sentence Compass has published about Business & Industry growth since 2020, with group organic growth beside it.

**Build steps.**
1. Copy Kastle's weekly city figures by hand into a sheet and start a weekly log now.
2. Download subway and Underground entries for business-district stations.
3. Average each series over Compass quarters (year ends 30 September) and take the change on a year earlier.
4. Code each company comment as faster, same or slower than the period before.
5. Check whether attendance growth moved the same way.

**First one-day test.** Line up the twelve or so half-year comments against the change in Kastle's national average.

**What would prove it wrong.** The sector stays at double-digit growth, as in the Q3 2026 update, while attendance is flat, which would show new contracts and prices drive it.

**Simple forecast to beat.** The company's wording is the same as last period.

---

## 320. Sodexo (SW) — Business & Administrations organic growth
*Exposure: Weak. Lead: Useful (about 25 to 45 days).*
*Sources: Kastle Back to Work Barometer; TfL open data (London).*

**Data to collect.** Kastle's weekly attendance for ten US cities, London Underground entries at business-district stations, and Sodexo's quarterly Business & Administrations revenue and organic growth for North America and Europe.

**Build steps.**
1. Copy Kastle's figures by hand; register for a free London transport data account and find the station entry file.
2. Average both over Sodexo's fiscal quarters (year ends 31 August).
3. Take year-on-year changes.
4. Set the US series against North America growth and the London series against Europe growth.
5. Note every quarter where the company blames contract losses.

**First one-day test.** Compare the last eight quarters of North America growth with Kastle's change; the fiscal 2026 fall of 9.7% is the hard case.

**What would prove it wrong.** Attendance rose while the segment fell, as in fiscal 2026, in most quarters tested.

**Simple forecast to beat.** Each region's organic growth equals last quarter's.

---

# Job postings

## 122. AMN Healthcare (AMN) — nurse and allied staffing revenue
*Exposure: Medium. Lead: Useful (about 29 days).*
*Sources: Indeed Hiring Lab data; BLS data.*

**Data to collect.** Indeed's daily US Nursing sector index; monthly hospital employment and health care job openings from the labour statistics office; AMN's quarterly Nurse and Allied Solutions revenue, with strike-cover revenue taken out.

**Build steps.**
1. Download the US sector file and keep the Nursing rows.
2. Pull the two official monthly series.
3. Subtract strike-cover revenue from segment revenue each quarter ($59m of $460m in Q3 2026).
4. Fit the remainder to nursing postings, testing lags of zero to two quarters.
5. Fit on 2023 onward only, then check whether adding earlier years helps.

**First one-day test.** Plot quarterly nursing postings against segment revenue without strike cover from 2023.

**What would prove it wrong.** Postings and revenue move in opposite directions for a year or more, showing travel-nurse demand runs on its own cycle.

**Simple forecast to beat.** The company's guidance, or last quarter's revenue without strike cover.

---

## 141. ZipRecruiter (ZIP) — revenue and paid employers
*Exposure: Medium. Lead: Useful (about 33 days).*
*Sources: Indeed Hiring Lab data; Revelio Labs public labor statistics.*

**Data to collect.** Indeed's daily US job postings index, in total and by sector, from its GitHub folder; Revelio's monthly US openings and hiring; ZipRecruiter's quarterly revenue, paid employers and its own revenue guidance.

**Build steps.**
1. Download the US total and sector files.
2. Average the index by calendar quarter and take the year-on-year change.
3. Fit paid employers and revenue per paid employer to that change separately.
4. Multiply the two fitted values for a revenue forecast.
5. Compare the error with the midpoint of the company's guidance.
6. Check whether any sector mix improves the fit.

**First one-day test.** Plot year-on-year postings against year-on-year revenue for every quarter since 2021.

**What would prove it wrong.** The forecast misses by more than the guidance midpoint does, as Q3 2026 hints: revenue rose 8% in a flat market.

**Simple forecast to beat.** The midpoint of the company's guidance ($118m to $122m for Q4 2026).

---

## 187. Randstad (RAND) — revenue growth by country
*Exposure: Medium. Lead: Short (about 14 days).*
*Sources: Indeed Hiring Lab data; Cedefop Skills-OVATE.*

**Data to collect.** Indeed's daily postings index for the US, Netherlands, Germany, France, Italy and Spain, with the factory, warehouse and driving sectors; the EU agency's quarterly occupation mix by country; Randstad's quarterly organic growth by country.

**Build steps.**
1. Download the six country files and their sector files.
2. Build a blue-collar index per country from the three sectors, checking the mix against the EU tool.
3. Average by quarter and take year-on-year changes.
4. Fit each country's organic growth to its index.
5. Weight the country forecasts by revenue for a group figure.

**First one-day test.** Compare French and US index changes with reported growth (France down 3%, North America up 9% in Q3 2026) over eight quarters.

**What would prove it wrong.** Country growth follows factory output surveys closely and the postings index adds nothing once those are included.

**Simple forecast to beat.** Each country's growth equals last quarter's.

---

## 188. SEEK (SEK) — Australian job ad volumes and revenue
*Exposure: Medium. Lead: Short (about 13 days).*
*Sources: Indeed Hiring Lab data.*

**Data to collect.** Indeed's daily Australian postings index, in total and by sector; the monthly change in job ads from SEEK's own Employment Report; half-yearly revenue, volume and price per ad for Australia and New Zealand.

**Build steps.**
1. Download the Australian files from the GitHub folder.
2. Average by month and take month-on-month and year-on-year changes.
3. Enter SEEK's reported monthly changes by hand for the same months.
4. Measure how often the two agree on direction.
5. Sum to half years and compare with reported volumes.

**First one-day test.** Line up the last 24 months of both series; SEEK's September 2026 figure was up 0.6% on the month and down 3.5% on the year.

**What would prove it wrong.** Indeed gets the direction of SEEK's monthly change right no more often than a coin toss, or volumes keep failing to explain revenue, as in fiscal 2026 (volumes down 1%, revenue up 12%).

**Simple forecast to beat.** This month's change equals last month's.

---

## 244. Hays (HAS) — net fees by region
*Exposure: Medium. Lead: Little or none (about 5 days).*
*Sources: Indeed Hiring Lab data.*

**Data to collect.** Indeed's daily postings index for Germany, the UK and Australia, in total and for technology, engineering, accounting and construction; Hays's quarterly like-for-like net fee growth by region since 2020.

**Build steps.**
1. Download the three country files and their sector files.
2. Average by Hays quarter and take year-on-year changes.
3. Weight sectors toward each region's specialisms.
4. Fit regional fee growth to the postings change, trying a one-quarter lag.
5. Update weekly so a read exists before the quarter ends.

**First one-day test.** Plot German postings growth against German net fee growth (down 6% in the quarter to 30 September 2026) for all quarters.

**What would prove it wrong.** The fit is no better than assuming last quarter's growth, or it works for permanent placements only.

**Simple forecast to beat.** Each region's growth equals last quarter's.

Hays reports 12 days after quarter end, so use this as a running check during the quarter and to explain a result afterwards, not as a forecast.
