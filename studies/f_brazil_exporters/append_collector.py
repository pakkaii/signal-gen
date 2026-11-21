"""Append this test's no-history sources to studies/collector_list.csv (run once; skips rows already there)."""
import csv
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["Comex Stat monthly exports by municipality, as first published (https://api-comexstat.mdic.gov.br/cities)",
     "Tonnes and US$ by municipality and destination for headings 4703 (pulp), 0201/0202 (beef), 2601 (iron ore), 0207 (poultry), with the API's last-updated stamp (/general/dates/updated)",
     "monthly, in the first ten days",
     "The API serves only the latest revision and no publication date; the Brazilian-exporters test (studies/f_brazil_exporters) had to assume the 8th of the next month and could not measure revisions",
     "None (keyless JSON)"],
    ["Brazil's weekly trade release (Secex, 'balanca comercial semanal')",
     "Month-to-date export tonnes and daily averages for pulp, beef, iron ore and poultry", "weekly (Mondays)",
     "Would give a month-so-far reading two to four weeks before the monthly customs file, lengthening the lead on the 60-day forecast",
     "The host balanca.economia.gov.br refused connections from this machine; no archive of past weekly tables was found"],
    ["IMF PortWatch daily port data for Portocel, Paranagua, Santos, Itaqui, Itaguai, Tubarao, Guaiba Island, as first published",
     "Daily calls and export tonnes by ship type", "weekly",
     "History from 2019 is downloadable but revised; a dated copy shows what was known before each release. PortWatch tonnes moved with CSN Mineracao's and Vale's volumes in the test",
     "None (keyless)"],
    ["Ship positions at company-only berths (Portocel for Suzano/Cenibra pulp; TECAR at Itaguai for CSN Mineracao; Ponta da Madeira and Tubarao for Vale)",
     "Vessel name, arrival and departure time, draught change and declared destination for each ship loading at the berth", "daily",
     "The gap between a cargo leaving Brazil and being booked as a sale (weeks at sea, stock at overseas ports) is what customs cannot see; departures with destinations would time each cargo's arrival",
     "Free AIS feeds (AISHub, aisstream.io) need registration or data sharing; no free history"],
]
have = {r[0] for r in csv.reader(open(P, encoding="utf-8", newline=""))}
with open(P, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
print("collector list updated")
