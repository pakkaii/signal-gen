"""Batch 4 specs: ideas the user suggested on 20 Nov 2026, mapped to companies. Checks every source name."""
import csv
import json
import sys


def S(c, f, s, u, w):
    return {"company": c, "figure to forecast": f, "sources (exact CSV Names)": s,
            "the user's idea": u, "known weakness to state honestly": w}


CRUISE = "Track cruise ships to estimate activity and revenue, and spot costs: outbreaks, breakdowns, skipped stops."
BALTIC = "Track tankers and feeders through the Baltic and North Sea to spot a supply shortfall that would hit a company's output."
PEST = "Backtest whether past pest or disease detections moved commodity prices, then use new detections as an indicator."
CROP = "Monitor crop conditions and test whether too wet or too dry led to a real change in production."
STORES = "Track store openings and closures week by week to forecast revenue, or a decline if stores close faster than expected."
PROX = "Map store positions to measure how close a chain's own stores are to each other, to forecast cannibalisation before it shows in sales."
EURO = "Use flight data to read airlines, airports and tourism before they report; backtest for a coefficient."
IMPORT = "Track a company's monthly US sea shipments before its earnings."
OCTO = "Track distributor chip stock, using the Internet Archive for history, as an industry proxy."
RAIL = "Use weekly rail traffic to read product volumes and shifts between rail and trucking."
TOLL = "Test whether German truck toll mileage tracks industrial production and German industrial companies' output."
OFFICE = "Use office attendance to read demand at places that feed office workers."
GAS = "Use European gas storage to read gas prices and spot odd points."
RIG = "Use the rig count to read drilling activity."
JOBS = "Use job postings by sector to spot a boom or bust in hiring."
EV = "Track daily EV registrations to read EV adoption and EV makers' revenue."
KOM = "Use machine working hours and demand data to read industrial companies and expansion."
EMIS = "Use European emissions year on year to estimate plant utilisation, like the China stack-monitor idea."

G = {}
G["h"] = [
    S("Carnival Corporation (capacity and incidents)", "available lower berth days (cruise capacity) and cruise operating costs", "CruiseMapper; Google Trends", CRUISE, "no download and automated collection needs permission, so by hand; sailings follow a published schedule and how full ships are cannot be seen. A Carnival bookings idea already exists in the list, so make this one about capacity, idle ships and incidents."),
    S("Viking Holdings", "capacity passenger cruise days, occupancy and revenue", "CruiseMapper; PEGELONLINE river levels", CRUISE, "river cruises are hit by low or high water on the Rhine and Danube; the tracker must be read by hand"),
    S("Neste", "refinery utilisation / sales volumes at the Porvoo refinery in Finland", "Digitraffic Marine (Finland); IMF PortWatch", BALTIC, "ship calls show deliveries, not what the refinery processed; renewable plants in Rotterdam and Singapore are separate"),
    S("Orlen", "refinery throughput (crude processed)", "Danish Maritime Authority AIS archive; IMF PortWatch", BALTIC, "crude also arrives by pipeline; the archive files are very large"),
    S("HHLA (Hamburger Hafen und Logistik)", "container throughput", "IMF PortWatch; Danish Maritime Authority AIS archive; Kiel Trade Indicator", BALTIC, "Hamburg has a second terminal operator; tiny free float after the MSC deal (confirm)"),
    S("UPM-Kymmene", "pulp and paper deliveries from Finland", "Digitraffic Marine (Finland)", BALTIC, "port calls are a loose measure of one exporter's tonnes: weak exposure"),
    S("Var Energi", "realised gas price", "AGSI gas storage; Trading Economics commodities; ENTSOG Transparency Platform", GAS, "storage level is a driver of price, not the price; the company sells part of its gas on fixed terms"),
    S("Yara International", "European ammonia and fertiliser production / curtailments and gas cost", "AGSI gas storage; Trading Economics commodities; World Bank Pink Sheet", GAS, "storage is two steps removed from Yara's output"),
    S("Centrica", "gas storage and trading results (Rough storage site)", "AGSI gas storage; Trading Economics commodities", GAS, "check whether AGSI covers the UK and Rough; trading results are opaque"),
    S("Halliburton", "North America revenue", "Baker Hughes rig count", RIG, "fewer rigs now drill more wells; pricing matters as much as activity"),
    S("Liberty Energy", "revenue (hydraulic fracturing services)", "Baker Hughes rig count; EIA open data", RIG, "the count is drilling rigs, not fracturing crews"),
    S("Patterson-UTI Energy", "average rigs operating", "Baker Hughes rig count", RIG, "the company publishes its own monthly rig count (confirm)"),
]
G["i"] = [
    S("Dole plc", "fresh fruit revenue / banana volumes and price", "EPPO Global Database; World Bank Pink Sheet", PEST, "a detection is an event, not a volume; banana wilt spreads over years"),
    S("Deoleo", "olive oil sales and raw material cost", "EPPO Global Database; EU Agri-food Data Portal; Copernicus Drought Observatories", PEST, "drought has moved olive oil prices far more than the Xylella disease so far"),
    S("FMC Corporation", "crop protection revenue (fungicides and insecticides)", "CIMMYT RustTracker; EPPO Global Database; FAO Locust Watch", PEST, "the rust tracker had stale items; pest pressure is one small driver of sales: weak exposure"),
    S("UPL Limited (India)", "crop protection revenue", "FAO Locust Watch; EPPO Global Database", PEST, "desert locusts rarely reach major markets; very weak exposure"),
    S("SLC Agricola", "crop yields and production (soybean, cotton, corn)", "USDA Crop Explorer; NASA GLAM; Open-Meteo", CROP, "the company farms specific regions of Brazil; map conditions to its farm states"),
    S("Adecoagro", "crop and sugarcane production", "USDA Crop Explorer; NASA GLAM; NOAA ENSO Diagnostic Discussion", CROP, "operations span Argentina, Brazil and Uruguay"),
    S("The Andersons", "grain volumes handled and ethanol results", "USDA Crop Explorer; USDA NASS Quick Stats; US Drought Monitor", CROP, "a grain handler earns on volume and price spreads, not yield alone"),
    S("Bunge Global", "oilseed crush and merchandising volumes", "USDA Crop Explorer; USDA WASDE; USDA Export Sales", CROP, "a global trader: weak exposure to any one region; the export sales page looked stale"),
]
G["j"] = [
    S("Chagee Holdings", "number of teahouses and net openings", "All The Places; OpenStreetMap; Wayback Machine", STORES, "check whether a Chagee scraper exists in All The Places (github.com/alltheplaces/alltheplaces, locations/spiders); coverage of China in open maps is thin"),
    S("Mixue Group", "number of stores", "All The Places; OpenStreetMap; Wayback Machine", STORES, "check whether a Mixue scraper exists in All The Places; over 40,000 mostly franchised stores in China, thin open-map coverage"),
    S("H&M (Hennes & Mauritz)", "number of stores and net closures", "All The Places; Overpass Turbo", STORES, "check the scraper exists; store count is one driver beside online sales"),
    S("Macy's", "store count and closures under its closure plan", "All The Places; Overpass Turbo", STORES, "closures are announced in advance by the company"),
    S("Starbucks", "net new stores / store closures, North America", "All The Places; Overpass Turbo", STORES, "check the scraper exists; about 40,000 stores, licensed stores may be listed differently"),
    S("Advance Auto Parts", "store count and closures", "All The Places", STORES, "closures were announced as a programme; check the scraper exists"),
    S("Five Below", "new store openings and total stores", "All The Places; Foursquare Open Source Places", STORES, "no five_below scraper was found earlier under that name; search the spiders folder for the right file name before saying none exists"),
    S("Dutch Bros (cannibalisation)", "same-shop sales growth", "All The Places; Overpass Turbo; QGIS", PROX, "the company calls this 'fortressing' and says it lowers same-shop sales; distance is a rough stand-in for overlap of customers. A store-count idea for Dutch Bros already exists; this one is about spacing between its own shops."),
    S("Zabka Group", "like-for-like sales growth and store count", "All The Places; Overpass Turbo; QGIS", PROX, "check a Zabka scraper exists; over 11,000 small shops in Poland, so density is very high already"),
    S("Casey's General Stores", "same-store fuel gallons and inside sales", "Overpass Turbo; All The Places; EIA open data", PROX, "open-map brand tags for petrol stations are incomplete in rural areas"),
]
G["k"] = [
    S("Wizz Air", "passengers and seat capacity", "Eurocontrol performance data; adsb.lol; OurAirports data", EURO, "the airline publishes monthly traffic itself (confirm timing)"),
    S("Deutsche Lufthansa", "passengers / flights, hub airlines", "Eurocontrol performance data; adsb.lol; OpenSky Network", EURO, "check whether it still publishes monthly traffic; cargo and maintenance are separate businesses"),
    S("Flughafen Wien", "passengers and aircraft movements", "Eurocontrol performance data; adsb.lol", EURO, "the airport publishes monthly traffic itself (confirm timing)"),
    S("Athens International Airport", "passengers", "Eurocontrol performance data; adsb.lol; Google Trends", EURO, "the airport publishes monthly traffic itself (confirm timing)"),
    S("JetBlue Airways", "unit revenue and capacity", "TSA passenger volumes; BLS data; adsb.lol", EURO, "one national screening total; fares index is the national average"),
    S("BMW Group", "battery-electric vehicle deliveries", "EU-EVs; KBA new registrations (Germany); RDW open data (Netherlands)", EV, "the enthusiast tracker names no sources; Europe is part of global deliveries"),
    S("Leapmotor", "overseas / European sales", "EU-EVs; RDW open data (Netherlands); CnEVPost", EV, "the company publishes monthly deliveries itself; Europe is a small share"),
    S("Fastned", "energy sold (kWh) and charging sessions", "EU-EVs; RDW open data (Netherlands); Alternative Fueling Station Locator", EV, "the US station database does not cover Europe, so drop it if useless; the EV fleet grows slowly while Fastned's sales depend on its own new stations"),
    S("Kempower", "order intake", "EU-EVs; Alternative Fueling Station Locator", EV, "charger orders follow operators' spending plans, not registrations directly"),
]
G["l"] = [
    S("YETI Holdings", "net sales", "ImportYeti", IMPORT, "the site refuses automated readers, so by hand; companies can ask customs to hide their names; US sea imports only"),
    S("SharkNinja", "net sales", "ImportYeti", IMPORT, "same limits; production is moving out of China, which changes shipment counts"),
    S("Mattel", "net sales", "ImportYeti; Google Trends", IMPORT, "same limits; shipments are seasonal ahead of Christmas"),
    S("Lovesac", "net sales", "ImportYeti", IMPORT, "same limits; small company with few shipments a month"),
    S("Floor & Decor", "net sales / comparable store sales", "ImportYeti; All The Places", IMPORT, "imports show stock arriving, not sales; check a Floor & Decor scraper exists"),
    S("Vita Coco", "net sales (coconut water volume)", "ImportYeti; USITC DataWeb", IMPORT, "the importer may be recorded under another legal name"),
    S("Microchip Technology", "net sales", "Octopart; Wayback Machine", OCTO, "live stock is free to view but history needs the paid API, so past levels must come from irregular archive captures; distributors are a slice of the market"),
    S("Avnet", "sales and inventory", "Octopart; Wayback Machine", OCTO, "same limits; Avnet is itself one of the distributors listed"),
    S("Union Pacific", "carloads / revenue carloads by commodity", "AAR rail traffic", RAIL, "the railroad publishes its own weekly carloads (confirm)"),
    S("CSX", "volume by commodity and intermodal", "AAR rail traffic; Port of Los Angeles container statistics", RAIL, "the railroad publishes its own weekly carloads (confirm)"),
    S("Core Natural Resources (formerly CONSOL and Arch)", "coal sales tons", "AAR rail traffic; EIA open data", RAIL, "coal carloads cover every producer"),
    S("Greenbrier Companies", "railcar orders and deliveries", "AAR rail traffic", RAIL, "rail traffic is a slow, loose driver of railcar orders: weak exposure"),
    S("Knight-Swift Transportation", "truckload revenue per mile and volumes", "AAR rail traffic; DAT Trendlines; Cass Freight Index", RAIL, "rail intermodal gains are only one influence on truckload demand"),
]
G["m"] = [
    S("DHL Group", "Post & Parcel Germany volumes and freight volumes", "German truck toll mileage index; Dashboard Deutschland", TOLL, "an economy-wide index; parcels move mostly in vans, which pay no truck toll"),
    S("KION Group", "order intake (forklifts and warehouse equipment)", "German truck toll mileage index; VDMA; ifo Business Climate Index", TOLL, "freight activity is a loose driver of equipment orders"),
    S("thyssenkrupp", "Materials Services shipments and steel shipments", "German truck toll mileage index; worldsteel data; NASA FIRMS", TOLL, "a conglomerate; steel is one segment"),
    S("Salzgitter", "crude steel production", "European Industrial Emissions Portal; Climate TRACE; NASA FIRMS", EMIS, "the EU portal is yearly and about two years behind, so it explains but cannot forecast; the modelled estimates run months behind"),
    S("voestalpine", "crude steel production", "European Industrial Emissions Portal; Climate TRACE; NASA FIRMS", EMIS, "same limits; financial year ends in March"),
    S("Heidelberg Materials", "cement and clinker volumes, Europe", "European Industrial Emissions Portal; Climate TRACE", EMIS, "same limits; Europe is part of a global group"),
    S("Hitachi Construction Machinery", "revenue by region", "Komatsu demand, orders and KOMTRAX", KOM, "the hours come from a rival's machines"),
    S("Sany Heavy Industry", "excavator sales / revenue, China", "Komatsu demand, orders and KOMTRAX; China NBS output data", KOM, "a rival's fleet; Chinese New Year distorts single months"),
    S("United Rentals", "rental revenue and fleet productivity", "Komatsu demand, orders and KOMTRAX; Census economic indicators", KOM, "machine hours in North America are one region of a rival maker's fleet"),
    S("Epiroc", "orders received, mining equipment", "Komatsu demand, orders and KOMTRAX", KOM, "uses Komatsu's mining book-to-bill figure as an industry read"),
    S("Kubota", "construction machinery and farm equipment revenue, North America", "Komatsu demand, orders and KOMTRAX; AEM market data", KOM, "Kubota sells smaller machines than Komatsu"),
]
G["n"] = [
    S("Compass Group", "organic revenue growth, Business & Industry sector", "Kastle Back to Work Barometer; MTA ridership (New York); TfL open data (London)", OFFICE, "office catering is one sector of several; Kastle covers ten US cities"),
    S("Aramark", "organic revenue growth, US food services (business dining)", "Kastle Back to Work Barometer", OFFICE, "business dining is a minority of revenue"),
    S("Sodexo", "organic growth, corporate services", "Kastle Back to Work Barometer; TfL open data (London)", OFFICE, "mostly outside the cities covered"),
    S("SL Green Realty", "Manhattan same-store occupancy and leasing volume", "Kastle Back to Work Barometer; MTA ridership (New York)", OFFICE, "attendance is not leasing; leases run for years"),
    S("ZipRecruiter", "revenue and paid employers", "Indeed Hiring Lab data; Revelio Labs public labor statistics", JOBS, "postings on a rival's site; the data is by sector and place, not by company"),
    S("SEEK", "revenue / job ad volumes, Australia", "Indeed Hiring Lab data", JOBS, "a rival's index for the same market; SEEK publishes its own monthly employment report (confirm)"),
    S("Hays", "net fees by region", "Indeed Hiring Lab data", JOBS, "quarterly trading updates come about two weeks after quarter end"),
    S("AMN Healthcare", "nurse and allied staffing revenue", "Indeed Hiring Lab data; BLS data", JOBS, "check the sector split includes nursing; travel-nurse demand has its own cycle"),
    S("Randstad", "revenue / organic growth by country", "Indeed Hiring Lab data; Cedefop Skills-OVATE", JOBS, "temporary staffing follows industrial activity more than white-collar postings"),
]

with open(sys.argv[1], encoding="utf-8-sig", newline="") as fh:
    names = {r["Name"]: r for r in csv.DictReader(fh)}
total = 0
for g, lst in G.items():
    for x in lst:
        for s in x["sources (exact CSV Names)"].split(";"):
            s = s.strip()
            assert s in names, (x["company"], s)
            assert names[s]["Cost"] != "Paid", s
    with open(f"build/writeups/spec4_{g}.json", "w", encoding="utf-8") as fh:
        json.dump(lst, fh, ensure_ascii=False, indent=1)
    total += len(lst)
    print(g, len(lst))
print(total)
