## Wheels Up (UP) — quarterly live flight legs
*Exposure: Medium. Lead: Useful (about 35 days).*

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

## Delta Air Lines (DAL) — domestic passenger revenue
*Exposure: Weak. Lead: Short (about 8 days).*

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

## DFDS (DFDS) — monthly ferry freight and passengers
*Exposure: Weak. Lead: Short (about 10 days).*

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

## Tallink Grupp (TAL1T) — monthly passengers and cargo units
*Exposure: Medium. Lead: Little or none (about 2 days).*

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

## Ferrovial (FER) — US managed-lanes traffic and tolls
*Exposure: Weak. Lead: Little or none (0 days).*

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

## CPKC (CP) — carloads and revenue ton miles
*Exposure: Weak. Lead: Little or none (0 days).*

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

## SBS Transit (S61) — rail average daily ridership
*Exposure: Weak. Lead: Little or none (0 days).*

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

## OUTFRONT Media (OUT) — transit advertising revenue
*Exposure: Weak. Lead: Useful (about 30 days).*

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

## Traton (8TRA) — truck orders and unit sales
*Exposure: Weak. Lead: Short (about 19 days for orders).*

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

## Royal Caribbean (RCL) — customer deposits and net yield
*Exposure: Medium. Lead: Useful (about 27 days).*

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

## Melia Hotels (MEL) — RevPAR in Spain
*Exposure: Weak. Lead: Short (up to about 30 days, from search only).*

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

## Avolta (AVOL) — organic growth in airport retail
*Exposure: Medium. Lead: Useful (about 28 days).*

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

## CTS Eventim (EVD) — ticketing revenue
*Exposure: Medium. Lead: Long (about 42 days).*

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
