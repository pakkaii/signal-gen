"""Appends this test's no-history sources to studies/collector_list.csv (run once; skips rows already there)."""
import csv
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["Eurostat Comext monthly exports (dataset DS-045409, keyless SDMX API)",
     "First-published values and the LAST UPDATE stamp for: NL 848620 by partner (ASML); IT 87032410, 87036010, 87034010 units and value by partner (Ferrari); FR 22082012 and 22082062 value and quantity by partner (Remy Cointreau); DK chapter 30 by partner (Novo Nordisk)",
     "weekly",
     "The European exporters test had to assume that each month becomes public on the 16th of the second month after it, and used revised values. Saving each vintage gives the real publication dates and first prints",
     "None (keyless)"],
    ["Statistics Norway table 03024, weekly salmon exports (keyless API)",
     "Tonnes and price per kg, fresh and frozen, as first published each Wednesday",
     "weekly",
     "Weekly figures are revised; the Mowi test used today's values. First prints are what a forecast would really have had",
     "None (keyless)"],
    ["Mowi trading updates and quarterly reports (Oslo Bors NewsWeb, mowi.com/investors/reports)",
     "Date of each trading update and the harvest volume by country it gives; the harvest volume in each quarterly report",
     "quarterly",
     "Mowi's harvest figure after Q3 2022 could not be read by script (the report PDFs come out garbled and the news posts round it), and trading-update dates are not on the company's site, so the Mowi test stopped at 15 quarters",
     "Manual: copy the figure from the trading update (about 19 days after quarter end)"],
    ["RDW open data (Dutch vehicle register), new Ferrari registrations",
     "Count of Ferraris by day of first registration (new cars only), saved as a monthly series",
     "monthly",
     "A company-level check on Ferrari shipments; the register lists only cars still on the road, so past months shrink over time. The host could not be reached from the test machine on 22 Nov 2026 (name lookup failed)",
     "None known (keyless); retry"],
]
have = set()
with open(P, newline="", encoding="utf-8") as f:
    for r in csv.reader(f):
        if r:
            have.add(r[0])
with open(P, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    n = 0
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
            n += 1
print("appended", n, "rows")
