"""Appends this study's rows to studies/collector_list.csv (once: rows already present are skipped)."""
import csv
import pathlib

LIST = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["adsb.lol daily aircraft-track archive (GitHub releases adsblol/globe_history_<year>, one per day, open licence ODbL)",
     "Daily arrivals and departures at the 33 airports in studies/f_airports/airports_map.csv (26 Aena airports in Spain, Athens, Frankfurt, Vienna, Zurich, Copenhagen, Paris CDG and Orly), counted from tracks that start or end at each airport",
     "daily",
     "The only free flight count that is public before airport operators report (each day appears the next day; Eurocontrol's official file comes about 16 days after month end, after most releases). The airports deep test found the count useful only through a seasonal formula, and only if it exists before the release",
     "Heavy: about 3.5 GB per day, history from March 2023. Needs a job that downloads each day, counts landings and take-offs near each airport, and discards the rest. Check the count against Eurocontrol's file before trusting it"],
    ["Eurocontrol performance data, airport_traffic_<year>.csv (www.eurocontrol.int/performance/data/download/csv/)",
     "The three most recent yearly files and their Last-Modified dates, each time they change",
     "weekly (the files change about once a month)",
     "Gives the as-first-published daily flight counts and the exact publication date of each month; only 22 past publication dates could be recovered. Recent years are rewritten every month",
     "None (keyless). Terms: copy with credit to EUROCONTROL, not for commercial purposes"],
    ["Monthly traffic releases of Aena, Athens International Airport, Fraport, Flughafen Wien, Flughafen Zuerich, Copenhagen Airports and Aeroports de Paris",
     "Monthly passengers and aircraft movements as first released, with the release date and link",
     "monthly, days 4 to 17",
     "Release dates before 2026 are not archived and Eurostat's newest months run up to 2.5% under the operators' own figures; own releases are the figure the market sees",
     "cph.dk refuses scripts (type by hand); Athens and Fraport files read by script; the others are press releases or PDFs"],
    ["Scheduled flights and seats at each airport (airport departure boards or published seasonal schedules: airline and aircraft type per flight)",
     "For each airport and day: flights scheduled, aircraft type, seats implied",
     "daily",
     "Passengers per flight (bigger and fuller planes) is the part a flight count cannot see; it drifted 22% at Vienna between 2017 and 2024. Scheduled-seat data (OAG, Cirium) is paid and has no free history",
     "Each airport site's terms must be checked; no history exists, so it has to be collected going forward"],
]

have = set()
with open(LIST, encoding="utf-8", newline="") as f:
    for r in csv.reader(f):
        if r:
            have.add(r[0])
new = [r for r in ROWS if r[0] not in have]
with open(LIST, "a", encoding="utf-8", newline="") as f:
    csv.writer(f).writerows(new)
print(f"appended {len(new)} rows")
