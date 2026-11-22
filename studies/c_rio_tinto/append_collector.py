"""Appends this test's rows to studies/collector_list.csv (once)."""
import csv
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "collector_list.csv"
ROWS = [
    ["IMF PortWatch daily port data (Dampier port276, Port Walcott port981, Port Hedland port955)",
     "Every vessel-type column for the three ports as first published, with the service's last-edit stamp",
     "weekly (the service was last edited on a Tuesday, with days up to the Friday before)",
     "Rio Tinto's Pilbara shipments test (studies/c_rio_tinto) used today's revised history; saving each week's version shows the "
     "figures as they stood before each production report and measures the real lag and the size of revisions",
     "None (keyless). Only the as-published vintage is missing"],
    ["AISStream live ship positions, Port Hedland inner harbour",
     "Each bulk carrier's berth (by position) and departure time and draught, to split departures between Fortescue's berths and "
     "those of BHP, Roy Hill and the public berths",
     "continuous (a live feed with no history)",
     "Fortescue's shipments idea needs a berth-level count; PortWatch gives only the port total, shared by several miners",
     "Free account and key needed (owner to register); read its terms before any commercial use"],
]
have = P.read_text(encoding="utf-8")
with open(P, "a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
    for r in ROWS:
        if r[0] not in have:
            w.writerow(r)
            print("added:", r[0])
