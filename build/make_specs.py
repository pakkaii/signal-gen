"""Writes one spec file per work group for batch 3 and checks every source name."""
import csv
import json
import sys


def S(c, f, s, w):
    return {"company": c, "figure to forecast": f, "sources (exact CSV Names)": s,
            "known weakness to state honestly": w}


G = {}
G["a"] = [
    S("CarMax", "used unit sales and retail gross profit per unit", "Manheim Used Vehicle Value Index; CarGurus price trends", "both source pages were stale when the CSV was built; check whether the index is still published monthly"),
    S("Auto Trader Group (UK)", "revenue / average revenue per retailer", "Auto Trader Retail Price Index (UK); SMMT car registrations (UK)", "the index is the company's own publication and revenue is dealer subscriptions"),
    S("Ford Motor", "warranty expense / recall charges", "NHTSA datasets and APIs", "complaints are unverified and the mapping to a reported figure is unproven"),
    S("Renault Group", "quarterly worldwide and European sales volumes", "ACEA figures; KBA new registrations (Germany); RDW open data (Netherlands)", "France is not covered by a fast free source; ACEA arrives about three weeks after month end"),
    S("Ferrari", "quarterly shipments by region", "Eurostat Comext", "trade data takes six weeks and mixes other Italian makers; likely no lead"),
    S("Vertu Motors (UK dealer group)", "like-for-like new and used vehicle volumes", "SMMT car registrations (UK); Auto Trader Retail Price Index (UK)", "market-wide signal; dealer share varies"),
    S("ChargePoint", "ports under management / activated ports", "Alternative Fueling Station Locator", "the database covers the US and Canada only"),
    S("Lyft", "rides and active riders", "Google Trends; Apple RSS feed generator", "interest and app rank are loose stand-ins for rides"),
    S("Safran", "LEAP engine deliveries", "Airbus orders and deliveries; Boeing orders and deliveries", "engines reach the plane maker months before the aircraft is delivered; engine choice per Airbus aircraft is not in the file"),
    S("Kuehne+Nagel", "air logistics tonnes and sea logistics container volumes", "WorldACD trends; IATA economics reports; Drewry World Container Index", "market-wide signals; free reports are summaries"),
]
G["b"] = [
    S("Wheels Up Experience", "live flight legs", "adsb.lol; FAA aircraft registry download", "partner-operated flights are invisible; tracker licence not stated"),
    S("Delta Air Lines", "domestic passenger revenue / unit revenue", "TSA passenger volumes; BLS data", "one national total; cannot be split by airline"),
    S("DFDS", "ferry freight lane metres and passengers", "Danish Maritime Authority AIS archive", "DFDS publishes its own monthly volumes; ship movements do not show how full the ferries were"),
    S("Tallink Grupp", "passengers and cargo units", "Digitraffic Marine (Finland)", "Tallink publishes its own monthly statistics"),
    S("Ferrovial", "US managed-lanes toll revenue / traffic", "FHWA Traffic Volume Trends", "national traffic, two months behind; small part of the group"),
    S("Canadian Pacific Kansas City (CPKC)", "cross-border carloads / revenue ton miles", "BTS border crossing data; AAR rail traffic", "monthly with a lag; the railway publishes its own weekly carloads"),
    S("SBS Transit (Singapore)", "rail average daily ridership", "LTA DataMall (Singapore)", "the company posts its own monthly ridership"),
    S("OUTFRONT Media", "transit advertising revenue", "MTA ridership (New York)", "ridership is only one driver of advertising rates; transit is a minority of revenue"),
    S("Traton (MAN, Scania)", "European truck order intake / unit sales", "German truck toll mileage index; VDMA", "economy-wide freight activity, loose link to truck orders"),
    S("Royal Caribbean Group", "booking volumes / customer deposits / net yield", "Google Trends; CruiseMapper", "search is a loose measure; the cruise tracker cannot be collected automatically"),
    S("Melia Hotels International", "RevPAR, Spain in particular", "Eurocontrol performance data; Google Trends", "flights are not hotel guests; files arrive monthly"),
    S("Avolta (formerly Dufry)", "organic growth in airport retail sales", "TSA passenger volumes; Eurocontrol performance data; IATA economics reports", "spend per passenger matters as much as passenger numbers"),
    S("CTS Eventim", "ticketing volumes / revenue", "Google Trends; Tranco list", "on-sale spikes for a few big tours dominate"),
]
G["c"] = [
    S("NetEase", "games revenue", "Steam Charts; SullyGnome", "most revenue is Chinese mobile and PC outside Steam: weak exposure"),
    S("Sega Sammy Holdings", "full-game unit sales", "Steam Charts; Famitsu sales (via Gematsu)", "console sales are invisible on Steam"),
    S("Square Enix Holdings", "HD games sales / unit sales", "Famitsu sales (via Gematsu); Steam Charts", "Japan boxed sales and Steam are both partial"),
    S("Corsair Gaming", "Gamer and Creator Peripherals and Gaming Components revenue", "Steam official charts; Steam Hardware Survey; PCPartPicker price trends", "PC gaming activity is a loose driver of hardware purchases"),
    S("DraftKings", "monthly unique payers / revenue", "Apple RSS feed generator; Google Trends", "rank and search are loose stand-ins; sports calendar dominates"),
    S("Netflix", "revenue; any engagement figure it reports", "Netflix Top 10; Nielsen The Gauge", "Netflix no longer reports subscribers quarterly (confirm); revenue is subscriptions, not hours"),
    S("HYBE", "recorded music streaming revenue and concert revenue", "YouTube Charts; Kworb; Spotify Charts", "streaming is about 5.5% of revenue: weak exposure"),
    S("IMAX Corporation", "IMAX global box office", "The Numbers; Box Office Mojo", "the free sites do not split out IMAX screens"),
    S("The Walt Disney Company", "Experiences segment: domestic parks attendance and revenue", "Queue-Times", "parks are a minority of the group; waits are indirect"),
    S("Compagnie des Alpes", "leisure parks sales and ski area skier-days", "Queue-Times; Open-Meteo", "coverage of its parks in the wait-time site is unknown"),
    S("Melco Resorts & Entertainment", "Macau property revenue", "Macau monthly gaming statistics", "market total; operator share drifts"),
    S("Warner Music Group", "recorded music streaming revenue", "Spotify Charts; Kworb", "charts do not name the label"),
]
G["d"] = [
    S("mixi", "Digital Entertainment segment revenue (Monster Strike)", "AppMagic top charts; Apple RSS feed generator", "public pages show ranks without revenue; history must be self-recorded"),
    S("Nvidia (second idea, gaming only)", "Gaming segment revenue", "Steam Hardware Survey; Geizhals; PCPartPicker price trends", "gaming is under 10% of revenue: weak exposure"),
    S("Apple", "iPhone revenue", "Taiwan MOPS; IDC smartphone market share; Counterpoint Research", "supplier sales now mix iPhones with AI servers"),
    S("Texas Instruments", "quarterly revenue", "WSTS; SIA global sales report; ESIA", "the monthly industry figure arrives about five weeks later, after most chipmakers report"),
    S("Alphabet", "Google Search and other revenue", "StatCounter Global Stats", "search share moves by fractions of a point: weak signal"),
    S("Microsoft", "Azure / AI revenue growth", "OpenRouter rankings; Ramp AI Index", "one router and one card platform; a tiny slice of revenue: weak exposure"),
    S("Alibaba Group", "Cloud Intelligence revenue", "Hugging Face models; Ollama library", "downloads of its open Qwen models are free and earn nothing directly: weak exposure"),
    S("PDD Holdings (Temu)", "revenue / transaction services revenue", "Meta Ad Library; Google Ads Transparency Center", "no spend figures outside the EU; automated collection breaks the terms, so by hand only"),
    S("Crocs", "revenue", "TikTok Creative Center top ads; Google Trends; Pinterest Trends", "rankings and bands only, for adverts whose owners allow display"),
    S("AO World (UK online appliance retailer)", "revenue", "Trustpilot", "only the current score and count are shown, so history must be self-recorded; automated collection needs permission"),
    S("SoFi Technologies", "members and products added", "CFPB Consumer Complaint Database", "complaints follow service failures as much as customer numbers"),
]
G["e"] = [
    S("Douglas (German beauty retailer)", "store sales / like-for-like sales, Germany in particular", "hystreet", "counts passers-by, not shoppers; Germany is part of the group"),
    S("Vicinity Centres", "retail sales / centre visitation", "Melbourne Pedestrian Counting System", "city-centre streets are a small share of the portfolio: weak exposure"),
    S("Darden Restaurants", "same-restaurant sales, fine dining in particular", "OpenTable State of the Industry", "reservation diners skew upscale and urban; no download"),
    S("Portillo's", "same-restaurant sales and transactions", "BestTime; Google Maps popular times", "modelled relative forecasts; few free credits; Google data by hand only"),
    S("On Holding", "net sales", "StockX; Google Trends", "resale covers a sliver of sales; no automated collection"),
    S("Watches of Switzerland Group", "revenue", "WatchCharts; Google Trends", "sales are set by supply allocated by the brand, not second-hand prices"),
    S("Hermes International", "leather goods and saddlery sales", "CITES Trade Database", "annual data one to two years late: no lead"),
    S("Remy Cointreau", "Cognac division sales", "Eurostat Comext", "data arrives after the company's quarterly sales release for the last month"),
    S("ASML", "net system sales by region", "Eurostat Comext", "ASML reports about two weeks after quarter end; trade data takes six"),
    S("Novo Nordisk", "US obesity and diabetes care sales", "Eurostat Comext", "customs values are transfer prices and timing reflects stock building"),
    S("Mowi", "harvest volumes and price achievement", "Eurostat Comext", "the company gives a trading update about two weeks after quarter end"),
    S("Becle (Jose Cuervo)", "US and Canada net sales value / volume", "USITC DataWeb; USA Trade Online", "mixes every tequila brand; data five weeks behind"),
]
G["f"] = [
    S("Dixon Technologies (India)", "revenue, mobile phone segment", "Tradestat India", "about two months behind and marked for general reference"),
    S("Tesco", "UK like-for-like sales", "Trolley; ONS real-time indicators (UK)", "shelf prices say nothing about volumes"),
    S("Persimmon", "completions and average selling price", "UK Price Paid Data; Rightmove House Price Index (UK)", "new-build sales register months late and the file does not name the builder"),
    S("Nexity", "reservations (homes reserved)", "DVF property sales (France)", "published twice a year, six months behind: no lead"),
    S("Wingstop", "net new restaurants", "Wisconsin franchise search; All The Places", "franchise documents are annual; a Wingstop scraper exists in All The Places"),
    S("Shake Shack", "new Shack openings", "NYC restaurant inspection results; All The Places", "one city is a small share of the chain: weak exposure; check whether a Shake Shack scraper exists in All The Places (github.com/alltheplaces/alltheplaces, locations/spiders)"),
    S("Alstom", "order intake", "TED", "large awards are announced by the company the same day; award values often missing"),
    S("Regeneron Pharmaceuticals", "US Eylea net product sales", "CMS spending by drug", "arrives more than a year late: no lead"),
    S("Dexcom", "revenue", "openFDA", "adverse-event reports are unverified and follow reporting practice"),
    S("GoPro", "camera units shipped and revenue", "FCC ID search; USPTO trademark search; ImportYeti", "filings hint at a launch but give no volume"),
    S("SSP Group", "like-for-like sales, UK rail and air", "TfL open data (London); UK CAA airport data; Heathrow traffic statistics", "London station footfall is part of one division"),
    S("Cognizant Technology Solutions", "revenue and headcount", "US foreign labor disclosure data", "applications are not hires; files are quarterly with a lag"),
    S("Corteva", "seed net sales, North America", "USDA CropScape; AAFC Annual Crop Inventory (Canada); USDA NASS Quick Stats", "crop maps are published after the season"),
]
G["g"] = [
    S("Austevoll Seafood", "pelagic catch / raw material intake in Peru and Chile", "Global Fishing Watch", "much of the data is licensed non-commercial; fishing is inferred"),
    S("Southern Copper", "smelter and refined copper output", "Sentinel-5P pollution maps; NASA FIRMS", "wind and gas capture move the reading as much as output"),
    S("Diamondback Energy", "oil production (Permian)", "VIIRS Nightfire (EOG); Baker Hughes rig count", "the flare data needs a licence application since January 2025; flaring reflects pipeline bottlenecks"),
    S("Universal Insurance Holdings", "catastrophe losses / net losses incurred", "NOAA Emergency Response Imagery; Maxar Open Data Program; NOAA GOES Image Viewer", "needs the insurer's policy map; insurers pre-announce losses"),
    S("Permian Resources", "oil and gas production", "Carbon Mapper; Baker Hughes rig count", "non-commercial terms; plumes measure leaks, not output"),
    S("Eutelsat Group (OneWeb) - but first check whether SpaceX is a listed company as of Nov 2026 and, if it is, use SpaceX/Starlink instead", "LEO connectivity revenue / subscribers", "CelesTrak", "launches are public events, so little lead"),
    S("BASF", "volumes, Ludwigshafen site", "PEGELONLINE river levels", "matters only below low-water thresholds: weak exposure"),
    S("Uniper", "gas storage / midstream earnings", "AGSI gas storage", "storage earns pre-booked capacity fees; tiny free float (confirm ownership)"),
    S("Vistra", "generation and realised power price, Texas", "GridStatus; EIA open data", "most output is sold ahead at fixed prices"),
    S("Saudi Aramco", "crude production", "JODI Oil; OPEC Monthly Oil Market Report", "two to three months behind: no lead"),
    S("Antofagasta", "realised copper price and copper sales", "LME warehouse stock reports; Trading Economics commodities; World Bank Pink Sheet", "warehouse stocks are not company data; price series are indicative"),
    S("SD Guthrie (formerly Sime Darby Plantation)", "fresh fruit bunch (palm fruit) production", "NOAA ENSO Diagnostic Discussion; Open-Meteo; World Bank Pink Sheet", "planters publish monthly production; rainfall link has a 6 to 10 month lag"),
    S("Adani Green Energy", "operational capacity added", "Copernicus Browser; Global Energy Monitor", "the company publishes a quick business update after quarter end (confirm timing)"),
    S("Vinh Son - Song Hinh Hydropower (Vietnam, VSH)", "electricity output", "Copernicus Data Space APIs; Open-Meteo", "heavy image processing; thinly traded with foreign-ownership limits"),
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
    with open(f"build/writeups/spec_{g}.json", "w", encoding="utf-8") as fh:
        json.dump(lst, fh, ensure_ascii=False, indent=1)
    total += len(lst)
    print(g, len(lst))
print(total)
