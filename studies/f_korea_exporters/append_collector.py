"""Appends this test's no-history sources to studies/collector_list.csv (run once; skips rows already there)."""
import csv
import pathlib

F = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["Korea Customs Service 10-day and 20-day preliminary export releases (customs.go.kr press releases; tradedata.go.kr)",
     "Each release as published: date, days covered, working days, export value for chips, cars and the other headline products, and for China, US, EU, Vietnam",
     "every 10 days (11th and 21st of the month; full month on the 1st)",
     "The earliest read on Korean exports (SK hynix, Samsung memory, Hyundai, Kia). No free history as first published; the value is in the vintages",
     "The customs sites refuse plain scripts (HTTP 400, or a page saying automated programs are blocked), so the owner saves the release by hand, or registers a data.go.kr key"],
    ["Korea trade ministry monthly export release (motir.go.kr, 1st of the month)",
     "The product table as published: chips (and memory within chips), cars, cosmetics, agri-food, with the publication date",
     "monthly",
     "Gives the full month for chips 14 days before the customs detail by HS code; would lift the lead for SK hynix from about 10 days to about 24",
     "The release is a Korean document attachment (HWP or PDF), not a data file, and the English site refused the script. Manual download"],
    ["Korea Customs trade statistics by city or county and HS code (tradedata.go.kr)",
     "Monthly export value and weight of instant noodles (HS 1902.30) from Wonju, Iksan and Miryang (Samyang's plants), and cosmetics by region, as published around the 15th",
     "monthly",
     "Region-level exports isolate one company's plants; national noodle exports are only about two-thirds Samyang",
     "Site blocks automated readers. Manual Excel download, or a registered data.go.kr service key for the customs export APIs"],
    ["Samsung Electronics preliminary earnings (about the 7th of the month after quarter end)",
     "Date, preliminary sales and operating profit as first published",
     "quarterly",
     "A peer reading three weeks before SK hynix reports; could not be collected with history because Samsung's newsroom refused the script",
     "Newsroom JSON feed returns Access Denied to scripts; type by hand from the notice"],
    ["Bank of Korea export value, volume and price indices by product (ECOS tables 403Y001, 403Y002, 402Y016)",
     "The latest months as first published, with the date seen, for chips, DRAM, flash memory, noodles, cosmetics, cars",
     "monthly (price index mid-month; value and volume index at month end)",
     "Publication dates are not recorded by the source and were assumed in studies/f_korea_exporters; first prints are also revised",
     "None: public demo key 'sample' (10 rows a call)"],
    ["App-store and web ranks for Korean consumer export brands (Samyang Buldak; APR's Medicube; Amorepacific's Laneige and COSRX)",
     "Weekly rank of each brand's shop app and site (Tranco rank for the domains)",
     "weekly",
     "Company-level demand signal for the noodle and cosmetics exporters; nothing free has history",
     "No history anywhere free"],
]

have = {r[0] for r in csv.reader(open(F, encoding="utf-8"))}
with open(F, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
print(sum(1 for _ in csv.reader(open(F, encoding="utf-8"))), "rows in", F.name)
