## Wizz Air (WIZZ) — monthly passengers and seats
*Exposure: Strong. Lead: Little or none (about 3 days).*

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

## Lufthansa (LHA) — quarterly flights and passengers
*Exposure: Strong. Lead: Useful (about 30 days).*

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

## Flughafen Wien (FLU) — monthly passengers and movements
*Exposure: Strong. Lead: Short (about 12 to 19 days).*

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

## Athens Airport (AIA) — monthly passengers
*Exposure: Strong. Lead: Little or none (under 7 days).*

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

## JetBlue (JBLU) — quarterly unit revenue and capacity
*Exposure: Medium. Lead: Useful (about 25 days).*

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

## BMW (BMW) — quarterly battery-electric deliveries
*Exposure: Weak. Lead: Short (about 9 to 12 days).*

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

## Leapmotor (9863.HK) — European sales
*Exposure: Weak. Lead: Little or none (about 1 day).*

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

## Fastned (FAST) — quarterly energy sold and sessions
*Exposure: Medium. Lead: Short (about 15 days).*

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

## Kempower (KEMPOWR) — quarterly order intake
*Exposure: Weak. Lead: Useful (about 30 days).*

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
