"""Downloads the per-chain location counts from every All The Places weekly run that has a
statistics file (about 250 runs since late 2021) and writes one table:

    data/panel.csv  with columns run_date, spider, features, errors

Each "spider" is one chain's store-finder scraper; "features" is the number of locations it
returned that week. Run from the project folder:

    .venv/Scripts/python -I studies/store_counts/get_panel.py
"""
import csv
import json
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "signal-research-script/0.1"}


def fetch(url, dest):
    if dest.exists() and dest.stat().st_size > 0:
        return True
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                body = r.read()
            if not body:
                return False
            dest.write_bytes(body)
            return True
        except Exception:
            time.sleep(2 * (attempt + 1))
    return False


hist_path = HERE / "data" / "history.json"
fetch("https://data.alltheplaces.xyz/runs/history.json", hist_path)
runs = [r for r in json.loads(hist_path.read_text()) if r.get("stats_url")]

rows, missing = [], []
for r in runs:
    run_id = r["run_id"]
    dest = RAW / f"{run_id}.json"
    if not fetch(r["stats_url"], dest):
        missing.append(run_id)
        continue
    try:
        data = json.loads(dest.read_text(encoding="utf-8"))
    except Exception:
        missing.append(run_id)
        continue
    for s in data.get("results", []):
        rows.append((run_id[:10], s.get("spider"), s.get("features", 0), s.get("errors", 0)))
    time.sleep(0.3)

with open(HERE / "data" / "panel.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["run_date", "spider", "features", "errors"])
    w.writerows(rows)

print(f"runs with stats: {len(runs)}, read: {len(runs) - len(missing)}, empty or failed: {len(missing)}")
print(f"rows written: {len(rows)}")
