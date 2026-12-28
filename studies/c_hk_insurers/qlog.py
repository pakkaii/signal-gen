"""Adds one line for a Quartr call to requests_log.csv: qlog.py "what was asked" ["time note"]"""
import csv, datetime as dt, pathlib, sys
L = pathlib.Path(__file__).resolve().parent / "requests_log.csv"
new = not L.exists()
with open(L, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if new: w.writerow(["utc_time", "host", "method", "url", "status", "bytes", "last_modified", "saved_as"])
    w.writerow([sys.argv[2] if len(sys.argv) > 2 else dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "quartr", "CALL", sys.argv[1], "answered", "", "", ""])
