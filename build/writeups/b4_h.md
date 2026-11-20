## Carnival (CCL) — capacity and incident costs
*Exposure: Weak. Lead: Useful (about 29 days).*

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

## Viking (VIK) — occupancy and revenue in low-water quarters
*Exposure: Medium. Lead: Long (about 48 days).*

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

## Neste (NESTE) — Porvoo refinery utilisation
*Exposure: Medium. Lead: Useful (about 28 days).*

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

## Orlen (PKN) — crude oil processed
*Exposure: Weak. Lead: Short (about 15 days).*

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

## HHLA (HHLA) — container throughput
*Exposure: Medium. Lead: Useful (about 35 days).*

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

## UPM-Kymmene (UPM) — pulp and paper deliveries
*Exposure: Weak. Lead: Useful (about 27 days).*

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

## Var Energi (VAR) — realised gas price
*Exposure: Medium. Lead: Short (about 12 days).*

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

## Yara (YAR) — European output cuts and gas cost
*Exposure: Weak. Lead: Useful (about 22 days).*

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

## Centrica (CNA) — Rough gas storage result
*Exposure: Weak. Lead: Useful (about 23 days).*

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

## Halliburton (HAL) — North America revenue
*Exposure: Weak. Lead: Short (about 18 days).*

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

## Liberty Energy (LBRT) — quarterly revenue
*Exposure: Medium. Lead: Short (about 19 days).*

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

## Patterson-UTI (PTEN) — average rigs operating
*Exposure: Weak. Lead: Little or none (1 to 5 days).*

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
