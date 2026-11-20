# Market-level studies

Six of your ideas are first a question about a market or an economy, and only second about one company. They do not fit a row in `ideas.csv`, because there is no single reported figure to forecast. Each is written here as a study to run once. If the study finds a real link, the company ideas listed under it become worth building; if it does not, you can skip them.

All sources are named exactly as in `open-signal-sources.csv`, and all are free.

**All six studies have now been run on real data. Results: `studies/SUMMARY.md`, with a `results.md` in each study folder.**

---

## 1. Do pest and disease detections move commodity prices?

**Question.** After a first detection of a quarantine pest, a locust upsurge or a livestock disease outbreak, did the price of the affected commodity move more than usual over the next one to six months?

**Data to collect.** Dated detections from the EPPO Global Database reporting service (from 1974), FAO Locust Watch bulletins (from 1975), WOAH WAHIS outbreak notifications (from 2005) and CIMMYT RustTracker. Monthly prices from the World Bank Pink Sheet and the FAO Food Price Index, plus EU Agri-food Data Portal prices for olive oil, eggs, pork and butter.

**Steps.**
1. Build an event table: date, pest, crop or animal, country, and that country's share of world exports (from USDA PSD Online).
2. For each event, compute the price change over the following 1, 3 and 6 months.
3. Compare with the price change over every other window of the same length.
4. Split events by the country's export share.

**First one-day test.** Do it for one commodity with clean events: bird flu in laying flocks against egg prices.

**What would prove it wrong.** Price moves after events are no larger than in ordinary months, or only events in countries with a large export share matter.

**What to expect.** The CSV itself warns that desert locusts rarely reach the big wheat exporters. Expect the effect to show for livestock diseases and tree crops, and to be weak for locusts.

**Company ideas that depend on it.** Cal-Maine Foods, Dole, Deoleo, FMC, UPL.

---

## 2. Do crop conditions predict production?

**Question.** When a growing region was too dry or too wet at the critical stage, how much did final yield fall against trend?

**Data to collect.** Vegetation greenness by district from NASA GLAM (from 2000), ten-day condition charts from USDA Crop Explorer, weekly drought grades from the US Drought Monitor, weekly good-or-excellent ratings and final yields from USDA NASS Quick Stats, and country production from USDA PSD Online.

**Steps.**
1. Pick one crop and region with a known calendar, for example corn in Iowa.
2. For each year, record greenness and drought grade in the four weeks around flowering.
3. Compute final yield as a percentage above or below its ten-year trend.
4. Fit yield deviation to greenness deviation.
5. Repeat for a second region to see whether the link holds.

**First one-day test.** Plot July greenness against final corn yield deviation for Iowa, 2000 onward.

**What would prove it wrong.** Greenness at the critical stage explains less than a third of yield deviation, or only the two or three disaster years carry the result.

**Company ideas that depend on it.** GrainCorp, Sao Martinho, SLC Agricola, Adecoagro, The Andersons, Bunge, Vylor.

---

## 3. Does European gas storage explain gas prices, and where does it fail?

**Question.** How much of the European gas price is explained by how full storage is against the normal level for that day of the year, and which periods sit far off that line?

**Data to collect.** Daily fill level by country from AGSI gas storage (from 2011), daily pipeline flows from the ENTSOG Transparency Platform, and the monthly European gas price from the World Bank Pink Sheet (Trading Economics commodities shows the daily price but offers no free download).

**Steps.**
1. Compute, for each day, storage fill minus the average fill for that calendar day over the previous five years.
2. Average that gap by month.
3. Fit the monthly gas price to the gap.
4. List the months with the largest misses and note what happened (a pipeline cut, a cold spell, a strike at an LNG plant).

**First one-day test.** Plot the monthly storage gap against the monthly price for 2015 onward.

**What would prove it wrong.** Outside 2021 to 2023, the storage gap explains almost none of the price.

**Company ideas that depend on it.** Var Energi, Equinor, Yara, Centrica, Uniper.

---

## 4. Does the rig count still lead oil and gas output?

**Question.** How many months does a change in active rigs lead a change in production, and has that link weakened as rigs became more productive?

**Data to collect.** Weekly rigs by basin from the Baker Hughes rig count, and monthly production by region from EIA open data.

**Steps.**
1. Average rigs by month for each basin.
2. Compute the change in production 3, 6, 9 and 12 months later.
3. Fit production change to rig change at each delay.
4. Repeat for 2012 to 2018 and 2019 onward separately.

**First one-day test.** Do it for the Permian only.

**What would prove it wrong.** After 2019, rig changes no longer predict production at any delay.

**Company ideas that depend on it.** Helmerich & Payne, Patterson-UTI, Halliburton, Liberty Energy, Diamondback Energy, Permian Resources.

---

## 5. Does German truck mileage track industrial production?

**Question.** Does the daily truck toll mileage index predict the month's official industrial production figure, and does it track the output of individual German industrial companies?

**Data to collect.** The daily series from the German truck toll mileage index (from 2008), monthly German industrial production from the Eurostat database or DBnomics, the Bundesbank Weekly Activity Index and the ifo Business Climate Index as rivals, and quarterly volumes for a handful of German industrial companies.

**Steps.**
1. Average the seasonally adjusted mileage index by month.
2. Fit the monthly change in industrial production to the monthly change in mileage.
3. Check whether mileage adds anything once the ifo index is included.
4. Repeat against each company's quarterly volume growth.

**First one-day test.** Plot monthly mileage change against industrial production change for 2010 onward.

**What would prove it wrong.** Mileage adds nothing beyond the ifo survey, or the link to individual companies is no better than chance.

**Company ideas that depend on it.** Traton, DHL Group, KION Group, thyssenkrupp, BASF.

---

## 6. Can ship traffic through the Baltic and North Sea flag a supply shortfall?

**Question.** Does an unusual drop in tanker or feeder traffic on a route show up later as lower output at the plant or port it feeds?

**Data to collect.** Daily port calls and chokepoint transits from IMF PortWatch (from 2019), the bulk ship-tracking files from the Danish Maritime Authority AIS archive, Finnish port calls from Digitraffic Marine (Finland), and monthly ship density from EMODnet Human Activities as the picture of normal traffic.

**Steps.**
1. Choose one plant fed mainly by sea, such as a coastal refinery.
2. Count tanker arrivals at its berth each week from the ship-tracking archive.
3. Define "unusual" as a four-week count more than two standard deviations below the same weeks in earlier years.
4. Check what the company reported for the quarters that contained such a spell.

**First one-day test.** Use PortWatch alone: list the weeks since 2019 when tanker calls at one refinery port fell sharply, and look up what happened.

**What would prove it wrong.** The sharp drops line up with planned maintenance the company had already announced, so traffic tells you nothing new.

**Company ideas that depend on it.** Neste, Orlen, HHLA, UPM-Kymmene, DFDS, Tallink.

---

## Two cautions that apply to all six

1. **A handful of extreme events can carry the whole result.** 2020 to 2023 contains a pandemic, a war and an energy crisis. Run each study with and without those years.
2. **A link at market level often vanishes at company level.** Storage explains gas prices far better than it explains any one producer's realised price, because of contracts and hedges. Test the market link first, then the company link separately.
