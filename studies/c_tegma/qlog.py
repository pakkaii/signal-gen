"""qlog.py NUMBER PURPOSE: logs a Quartr call by hand."""
import csv, datetime as dt, pathlib, sys
with open(pathlib.Path(__file__).parent / "requests_log.csv", "a", newline="", encoding="utf-8") as f:
    csv.writer(f).writerow([dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "Quartr", "CALL", *sys.argv[1:3], "", "", ""])
