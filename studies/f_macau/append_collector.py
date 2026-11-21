"""Append the Macau test's no-history sources to studies/collector_list.csv (run once; skips rows already there)."""
import csv
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["Hotel room rates on each Macau resort's own booking page (Venetian, Londoner, Parisian, Galaxy Macau, City of Dreams, Studio City, Wynn Palace, Wynn Macau, MGM Cotai, MGM Macau, Grand Lisboa Palace)",
     "Lowest nightly rate per property for fixed stay dates (next Saturday, and Saturdays 4 and 8 weeks ahead), and whether the date is sold out",
     "weekly", "Room prices and sell-outs are the only property-level demand signal an outsider can see before results; the pooled Macau test (studies/f_macau) found nothing with history that sees an operator's share of the market",
     "No history anywhere. Read each site's terms first; several booking pages are script-driven and may forbid automated access"],
    ["Review counts per Macau resort (Tripadvisor, Trip.com, Google Maps)",
     "Total number of reviews and average rating per property", "weekly",
     "New reviews per week track visitor volume at each property (company level, Cotai and peninsula separately)",
     "No history; these sites' terms generally forbid scraping, so this may need manual readings"],
    ["App-store ranks of the operators' loyalty apps (Sands Rewards, Galaxy Rewards, Melco Style, MGM Rewards Macau, Wynn Rewards) in the China, Hong Kong and Macau stores",
     "Rank in the Travel and Lifestyle charts, and the number of ratings", "weekly",
     "Loyalty-app installs follow mass-market visitors, the part of each operator's business that now drives share",
     "No free history of app ranks"],
    ["DICJ quarterly gaming statistics page (https://www.dicj.gov.mo/web/en/information/DadosEstat/2026/report_en.xml)",
     "A dated copy of the file each week, to record the day the VIP baccarat / mass baccarat / slots split for the latest quarter first appears",
     "weekly", "The split's publication date is not archived; the Macau test had to assume 20 days after quarter end, which decides whether it is usable for Sands China (reports about day 22)",
     "None (keyless XML)"],
    ["DSEC visitor arrivals by checkpoint, as first published (TimeSeriesApi behind https://www.dsec.gov.mo/ts/)",
     "Monthly arrivals by border gate (Border Gate, Hengqin, Hong Kong-Zhuhai-Macao Bridge, Qingmao, ferry terminals, airport), overnight visitors and hotel occupancy, with the last-update date",
     "monthly (around the 25th)", "The database shows the latest revision only; saving each month's first print gives the figures as they stood before each earnings release",
     "None (keyless JSON). Only the as-published vintage is missing"],
]
have = {r[0] for r in csv.reader(open(P, encoding="utf-8", newline=""))}
with open(P, "a", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    n = 0
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
            n += 1
print("appended", n, "rows")
