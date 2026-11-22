"""Appends this study's rows to studies/collector_list.csv (run once; skips rows already there)."""
import csv
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["US Department of Energy, Natural Gas Imports and Exports Monthly: 'U.S. LNG Exports and Re-Exports Details' workbook",
     "The whole workbook each time a new one is posted (it lists every LNG cargo since 2016 by terminal, ship, date and volume), with the date it first appeared on https://www.energy.gov/hgeo/listings/natural-gas-imports-and-exports-monthly-reports",
     "check daily from the 15th to the 28th of each month",
     "It is Cheniere's and Venture Global's cargo count almost exactly, published about 52 days after each month. The site overwrites old files and re-dates them, so first-publication dates and first-published values (needed to prove the lead) exist only if saved",
     "None (keyless, US government work)"],
    ["IMF PortWatch daily port data, LNG ports",
     "Tanker calls and tanker export tonnes as first published for Sabine Pass (port2388), Corpus Christi (port264), Calcasieu Pass LNG Terminal (port2480) and the port nearest Plaquemines LNG",
     "weekly",
     "Covers the last month of a quarter, which the official cargo list does not reach before the earnings release. Past days are revised, so the as-published values must be saved to test this honestly",
     "None (keyless). Port level only: Golden Pass LNG shares the Sabine Pass waterway from April 2026, and the Corpus Christi port count is mostly oil tankers"],
    ["AISStream live ship positions at LNG berths",
     "Arrivals and departures of LNG carriers inside small boxes around the berths at Sabine Pass, Corpus Christi (La Quinta channel), Calcasieu Pass and Plaquemines: ship name, IMO number, time in, time out",
     "continuous recorder",
     "A berth-level cargo count within a day, for the weeks the official list does not cover; no history exists anywhere free",
     "Needs a free key (GitHub sign-in) and a machine that stays on; read the terms before commercial use"],
    ["MarineCadastre AIS archive (US waters), LNG berths",
     "One-off back-fill, not a collector: filter the archive's daily position files to the same berth boxes for 2019 onward and count LNG carrier departures per day",
     "once, then yearly when a new year is posted",
     "Would give a berth-level history to calibrate the AISStream recorder and to replace PortWatch in the back-test. It arrives months late, so it cannot forecast",
     "Very large files (one file per day for all US waters); needs a long, polite download and disk space. Not started"],
]
with open(P, encoding="utf-8", newline="") as fh:
    have = {r[0] for r in csv.reader(fh)}
add = [r for r in ROWS if r[0] not in have]
with open(P, "a", encoding="utf-8", newline="") as fh:
    csv.writer(fh).writerows(add)
print("appended", len(add))
