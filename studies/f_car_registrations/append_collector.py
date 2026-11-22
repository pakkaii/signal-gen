"""Appends this test's no-history sources to studies/collector_list.csv (same columns). Run once; skips rows already there."""
import csv
import pathlib

LIST = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["OFV public export file (Norway), https://ofv.no/api/statistikk/export.json",
     "The whole file each day: first registrations by make for yesterday, month to date and year to date (passenger cars and vans)",
     "daily (weekly at least)",
     "A running count of Tesla, Polestar, Volkswagen, BMW and other makes in Norway, public the next day. The file holds only this year and last, with no daily history, so the running-month figures cannot be backtested",
     "None (keyless, robots.txt allows this path, licence CC-BY 4.0)"],
    ["KBA FZ 10 monthly spreadsheet (Germany) and ACEA monthly press release, as first published",
     "The file and the date it appeared (KBA about the 5th to 6th, ACEA about the 22nd)",
     "monthly",
     "Publication dates set the lead for Tesla, Polestar, Volkswagen, BMW and Renault. KBA prints the date inside the file; ACEA's older posts link to the wrong month's file, so first prints before mid-2020 are lost",
     "None (keyless; KBA asks for 30 seconds between requests)"],
    ["RDW open data (Netherlands): new passenger cars by make and day",
     "Server-side count of cars by make and first-registration date for the last 60 days, saved daily",
     "daily",
     "A daily running count for every make. Saving it daily also measures how many cars later leave the register (export, scrapping), which a single download cannot show. The portal was down on 22 Nov 2026",
     "None known (keyless); portal outage on the test day"],
    ["CnEVPost weekly insurance registrations (China), by hand",
     "Week start, week end, registrations for NIO, Onvo, Firefly and Tesla China, article date and link",
     "weekly",
     "The only running read on NIO's month before its day-1 release, and on Tesla's China volume. Unofficial figures scattered across news articles",
     "Hand collection (news site; do not scrape)"],
]

have = LIST.read_text(encoding="utf-8")
with LIST.open("a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
            print("added:", r[0][:60])
