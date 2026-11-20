## Chagee (CHA) — teahouse count and net openings
*Exposure: Weak. Lead: Long (about 50 days, for the small visible part only).*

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

## Mixue (2097.HK) — store count
*Exposure: Weak. Lead: Long (about 50 days, for the small visible part only).*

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

## H&M (HM B) — store count and net closures
*Exposure: Medium. Lead: Short (about 17 to 20 days).*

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

## Macy's (M) — store count and closures
*Exposure: Weak. Lead: Little or none.*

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

## Starbucks (SBUX) — North America net new stores
*Exposure: Medium. Lead: Useful (about 25 days).*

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

## Advance Auto Parts (AAP) — store count and closures
*Exposure: Weak. Lead: Short (about 19 to 20 days).*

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

## Five Below (FIVE) — net new stores
*Exposure: Strong. Lead: Useful (about 25 days).*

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

## Dutch Bros (BROS) — same-shop sales growth
*Exposure: Weak. Lead: Useful (about 30 days).*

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

## Zabka (ZAB.WA) — like-for-like sales growth
*Exposure: Weak. Lead: Short (about 20 days).*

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

## Casey's (CASY) — same-store fuel gallons and inside sales
*Exposure: Weak. Lead: Useful (about 30 days).*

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
