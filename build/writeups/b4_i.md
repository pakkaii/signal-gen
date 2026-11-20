## Dole plc (DOLE) — Fresh Fruit revenue
*Exposure: Weak. Lead: Useful (about 39 days for the price half; none for a detection).*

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

## Deoleo (OLE) — sales and olive oil cost
*Exposure: Medium. Lead: Useful (about 25 days for the price half; none for a detection).*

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

## FMC Corporation (FMC) — crop protection revenue
*Exposure: Weak. Lead: Short (about 10 to 25 days, in name only).*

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

## UPL (UPL.NS) — crop protection revenue
*Exposure: Weak. Lead: Useful (about 28 days, in name only).*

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

## SLC Agricola (SLCE3) — crop yields
*Exposure: Strong. Lead: Short (about 14 days at best).*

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

## Adecoagro (AGRO) — sugarcane crushed
*Exposure: Medium. Lead: Useful (about 35 days).*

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

## The Andersons (ANDE) — Agribusiness results
*Exposure: Weak. Lead: Useful (about 33 days).*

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

## Bunge Global (BG) — soybeans processed
*Exposure: Weak. Lead: Short (about 17 to 19 days).*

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
