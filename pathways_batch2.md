# Build pathways, batch 2: autos, aviation, gaming, foot traffic and travel

These are the 14 new ideas most worth building first, chosen from the 45 added in batch 2. Each carries its two flags from `ideas.csv`:

- **Exposure** says how much of the company the signal speaks to (Strong, Medium, Weak).
- **Lead** says how far ahead of the company's own first disclosure the signal is (Long, Useful, Short, Little or none).

The yardstick is the same as in `pathways.md`: if the signal is not closer than the simple forecast in at least 60% of past periods, drop it.

---

## Galaxy Entertainment (0027.HK) — quarterly net revenue
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** Monthly Macau gross gaming revenue (casino winnings before costs) from the regulator's archive, and Galaxy's quarterly net revenue and gaming revenue since 2015.

**Build steps.**
1. Copy the monthly table from 2010 into a sheet.
2. Sum by calendar quarter.
3. Divide Galaxy's gaming revenue by the market total to get its share each quarter.
4. Forecast with the market total times the average share of the last four quarters.
5. Convert gaming revenue to net revenue with the recent ratio between them.

**First one-day test.** Compute the share series for 2023 onward and see how far it moves between quarters.

**What would prove it wrong.** Galaxy's share moves by more than a tenth of its own level in most quarters, so the market total tells you little.

**Simple forecast to beat.** Net revenue equals last quarter's.

**Reuse.** The same sheet serves Sands China (already in the list), and Wynn Macau, MGM China, SJM and Melco if you add them.

---

## 11 bit studios (11B.WA) — quarterly revenue
*Exposure: Strong. Lead: Long (51 to 57 days).*

**Data to collect.** Monthly average players on Steam for Frostpunk 2, Frostpunk, The Alters, Death Howl and Indika; discount history from IsThereAnyDeal; estimated copies sold from Gamalytic; reported quarterly revenue by title where given.

**Build steps.**
1. List every game the studio makes or publishes.
2. Copy monthly average players from Steam Charts.
3. Note each game's price and the days it was discounted in the quarter.
4. Estimate quarterly copies sold from the change in Gamalytic's running total.
5. Multiply copies by average price after discount and the shop's 30% cut.
6. Fit reported revenue to that estimate.

**First one-day test.** For Frostpunk 2 only, compare estimated revenue with the PLN 13m the company reported for the first half of 2026.

**What would prove it wrong.** The estimate is off by more than a third for the one game where the company gives a figure.

**Simple forecast to beat.** Revenue equals the average of the last four quarters.

---

## AMC Entertainment (AMC) — attendance and admissions revenue
*Exposure: Strong. Lead: Useful (about 35 days).*

**Data to collect.** Daily North American box office, UK weekend box office from the BFI spreadsheet, and AMC's US and international attendance and admissions revenue.

**Build steps.**
1. Reuse the box office sheet built for Cinemark.
2. Compute AMC's US admissions as a share of the industry total each quarter.
3. Do the same for the UK using the BFI totals and AMC's international figures.
4. Forecast with industry takings times the recent share.

**First one-day test.** Compute AMC's US share for 12 quarters next to Cinemark's.

**What would prove it wrong.** AMC's share swings more than Cinemark's and by more than a tenth of its level.

**Simple forecast to beat.** Attendance equals the same quarter last year.

---

## Airbus (AIR.PA) — commercial aircraft revenue
*Exposure: Strong. Lead: Short (about 20 days).*

**Data to collect.** Airbus's own monthly orders-and-deliveries Excel file, and quarterly commercial aircraft revenue.

**Build steps.**
1. Download the file each month and save a dated copy.
2. Count deliveries by family: A220, A320 family, A330, A350.
3. Fit quarterly revenue to those four counts to get an implied average price per family.
4. Apply the prices to the latest quarter's deliveries.

**First one-day test.** Fit 16 quarters and check the implied prices look sensible (an A350 several times an A320).

**What would prove it wrong.** The fitted model is no closer than deliveries times one average price.

**Simple forecast to beat.** Revenue equals total deliveries times last quarter's revenue per delivery.

**Reuse.** The same counts feed Hexcel (A350 and A320 deliveries) and, with Boeing's file, Boeing.

---

## Planet Fitness (PLNT) — members and same-club sales
*Exposure: Strong. Lead: Useful (about 36 days).*

**Data to collect.** Weekly Google Trends for "Planet Fitness" and "gym membership" in the US, the app's daily chart rank, and reported member counts.

**Build steps.**
1. Export both search series as one query.
2. Start a daily log of chart rank.
3. Compute year-on-year search change for each quarter, and separately for January alone.
4. Fit net member additions to the search change.

**First one-day test.** Plot first-quarter member additions against January search interest for each year since 2016.

**What would prove it wrong.** January search does not rank the years in the same order as first-quarter member additions.

**Simple forecast to beat.** Member additions equal the same quarter last year.

---

## Spotify (SPOT) — monthly active users and subscribers
*Exposure: Strong. Lead: Useful (about 22 days).*

**Data to collect.** Daily total streams of the global top 200 songs from Kworb, search interest, the app's chart rank in its ten largest countries, reported users and subscribers, and the company's own guidance for each quarter.

**Build steps.**
1. Copy daily top-200 stream totals and average them by quarter.
2. Compute quarter-on-quarter growth.
3. Fit user growth to stream growth and search growth.
4. Record how far actual users landed from guidance in each past quarter.

**First one-day test.** Plot quarterly top-200 stream growth against reported user growth for 20 quarters.

**What would prove it wrong.** The signal cannot tell quarters that beat guidance from quarters that missed it.

**Simple forecast to beat.** The company's own guidance for the quarter.

---

## CD Projekt (CDR.WA) — quarterly revenue
*Exposure: Medium. Lead: Long (55 to 64 days).*

**Data to collect.** Monthly average players for Cyberpunk 2077 and The Witcher 3, discount dates and depths, Gamalytic's copies-sold estimates, and reported revenue.

**Build steps.**
1. Copy monthly players for both games.
2. Mark each quarter's sale events and deepest discount.
3. Estimate Steam copies sold per quarter.
4. Fit revenue to Steam copies, with a flag for quarters that had an expansion or console release.

**First one-day test.** Plot Steam copies against revenue for the 12 quarters without a major release.

**What would prove it wrong.** Steam copies explain less than half the variation in those quiet quarters.

**Simple forecast to beat.** Revenue equals the same quarter last year.

---

## Pearl Abyss (263750.KQ) — revenue by game
*Exposure: Medium. Lead: Long (about 43 days).*

**Data to collect.** Monthly average players for Crimson Desert and Black Desert, Gamalytic's copies-sold estimate for Crimson Desert, and the company's revenue by game.

**Build steps.**
1. Copy monthly players for both games.
2. For Crimson Desert, estimate copies sold in the quarter and multiply by price.
3. For Black Desert, fit revenue to average players.
4. Add the two.

**First one-day test.** Check the Crimson Desert estimate against the roughly 680,000 copies reported for Q3 2026.

**What would prove it wrong.** The copies estimate misses that figure by more than a third.

**Simple forecast to beat.** Each game's revenue equals last quarter's, cut by the fall seen in the previous quarter.

---

## Samsonite (1910.HK) — quarterly net sales
*Exposure: Medium. Lead: Long (about 43 days).*

**Data to collect.** Daily US airport screenings, IATA's monthly world passenger traffic growth, and Samsonite's net sales by region.

**Build steps.**
1. Copy daily screenings and average by quarter.
2. Note IATA's traffic growth by region each month.
3. Fit North American sales growth to screenings growth, same quarter and one quarter earlier.
4. Fit other regions to IATA regional traffic.

**First one-day test.** Plot US screenings growth against North American sales growth for 16 quarters.

**What would prove it wrong.** Sales fell in quarters when travel grew more often than not, which would mean shop restocking dominates.

**Simple forecast to beat.** Sales growth equals last quarter's growth.

---

## Southwest Airlines (LUV) — unit revenue and trips flown
*Exposure: Strong. Lead: Short (about 8 days for fares; same-day for flights).*

**Data to collect.** The monthly US airline fares price index, daily airport screenings, a daily count of Southwest flights, and reported unit revenue and trips flown.

**Build steps.**
1. Download the fares index and average by quarter.
2. Fit the year-on-year change in unit revenue to the change in fares.
3. Separately, count Southwest call signs each day from flight tracking and compare with reported trips.

**First one-day test.** Plot fares growth against unit revenue growth for 20 quarters before 2026.

**What would prove it wrong.** The 2026 quarters, when Southwest added bag fees and assigned seats, sit far off the earlier line and do not return to it.

**Simple forecast to beat.** The midpoint of the company's unit revenue guidance.

---

## WH Smith (SMWH.L) — like-for-like revenue by division
*Exposure: Strong. Lead: Short (5 to 16 days).*

**Data to collect.** Daily US airport screenings, Heathrow's monthly passengers, UK airport totals, and WH Smith's like-for-like growth for the UK and North America from each trading update.

**Build steps.**
1. Average screenings over each WH Smith reporting period.
2. Do the same for Heathrow passengers.
3. Fit North American like-for-like growth to screenings growth and UK growth to Heathrow growth.

**First one-day test.** Line up the last eight trading updates against passenger growth for the same weeks.

**What would prove it wrong.** Like-for-like growth and passenger growth differ in sign in three or more of eight periods.

**Simple forecast to beat.** Like-for-like growth equals the previous update's.

---

## Take-Two Interactive (TTWO) — bookings in the Grand Theft Auto VI launch quarter
*Exposure: Strong. Lead: Useful (about 40 days). One-off: this quarter only.*

**Data to collect.** Daily Twitch hours watched, Wikipedia page views and search interest for the game from 19 November 2026; the same series for the first six weeks of Red Dead Redemption 2, Cyberpunk 2077, Elden Ring and Hogwarts Legacy; and those games' announced early sales.

**Build steps.**
1. Start logging today; the first weeks cannot be recovered later from every source.
2. Build a table of first-week and first-month attention for each comparison game.
3. Divide each game's announced early sales by its attention to get a ratio.
4. Apply the range of ratios to this launch to get a low and high unit estimate.
5. Multiply by price and add the usual bookings from other games.

**First one-day test.** Build the comparison table for the four earlier games.

**What would prove it wrong.** The ratios differ so much between earlier games that the low and high estimates are more than two times apart.

**Simple forecast to beat.** The company's own bookings guidance for the quarter.

---

## easyJet (EZJ.L) — quarterly seats flown and passengers
*Exposure: Strong. Lead: Useful (about 23 days).*

**Data to collect.** Daily easyJet flights by aircraft type from open flight tracking, seats per type, and reported seats flown, passengers and load factor.

**Build steps.**
1. Check each tracker's licence and history depth.
2. List easyJet's call-sign prefixes and aircraft registrations.
3. Count flights per day by aircraft type.
4. Multiply by seats per type and sum by quarter.
5. Apply the same-quarter load factor from last year.

**First one-day test.** Count flights for one past week by hand on the tracker's history view and scale up to compare with the quarter's reported seats.

**What would prove it wrong.** Counted seats miss reported seats by more than 3%, which is more than the schedule alone would give you.

**Simple forecast to beat.** Seats flown equal the capacity growth the company guided.

---

## Far East Hospitality Trust (Q5T.SI) — hotel revenue per available room
*Exposure: Strong. Lead: Little or none for the last month; 2 to 6 weeks for the first two.*

**Data to collect.** Singapore's monthly hotel statistics table (room revenue, occupancy, room rate), visitor arrivals, and the trust's quarterly hotel revenue per room.

**Build steps.**
1. Download the monthly hotel table from data.gov.sg.
2. Compute citywide revenue per available room by quarter.
3. Fit the trust's figure to the citywide one.
4. Each quarter, forecast from the first two months plus the same month last year for the third.

**First one-day test.** Plot citywide against the trust's revenue per room for 20 quarters.

**What would prove it wrong.** The two-month forecast is no better than using last year's figure.

**Simple forecast to beat.** Revenue per room equals the same quarter last year.

---

## What the new flags are telling you

1. **Fourteen of the 142 ideas are flagged "Little or none" on lead.** NIO, Ryanair, Subaru, Greggs and others publish their own number within days. These are useful as a running check during the period or as a way to explain a result, not as a forecast of it.
2. **Nine are flagged Weak on exposure.** Nexon, Ubisoft, BYD and Volkswagen are examples where the free data sees a small slice of the company. Treat a strong reading there as a reason to look closer, not as a forecast.
3. **Player counts work best for small, PC-only studios.** 11 bit studios and Paradox score Strong; Take-Two's blockbuster is console-only, so Steam cannot see it and attention measures have to stand in.
