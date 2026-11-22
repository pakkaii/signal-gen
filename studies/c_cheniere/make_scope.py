"""Writes scope_changes.csv: events that move Cheniere's export volume and are known in advance or at the time.
Fixed before any modelling. Every row was read from the Cheniere earnings release named in `source` (SEC EDGAR 8-K
exhibit 99.1, saved by get_data.py under data/sec/). kind: new_unit (a production unit, or "train", reached
substantial completion, the hand-over from builder to owner), shutdown, maintenance."""
import csv
import pathlib

ROWS = [
    ("2016-06-30", "Sabine Pass", "new_unit", "Train 1 substantial completion, May 2016", "2017-02-28 release"),
    ("2016-09-30", "Sabine Pass", "new_unit", "Train 2 substantial completion, September 2016", "2017-02-28 release"),
    ("2017-03-31", "Sabine Pass", "new_unit", "Train 3 substantial completion, March 2017", "2017-05-04 release"),
    ("2017-09-30", "Sabine Pass", "shutdown", "Hurricane Harvey: release says production continued uninterrupted", "2017-11-14 release"),
    ("2017-12-31", "Sabine Pass", "new_unit", "Train 4 substantial completion, October 2017", "2017-11-14 release"),
    ("2019-03-31", "Sabine Pass", "new_unit", "Train 5 substantial completion, March 2019", "2019-05-09 release"),
    ("2019-03-31", "Corpus Christi", "new_unit", "Train 1 substantial completion, February 2019", "2019-05-09 release"),
    ("2019-09-30", "Corpus Christi", "new_unit", "Train 2 substantial completion, August 2019", "2019-11-01 release"),
    ("2019-09-30", "Sabine Pass", "maintenance", "Maintenance turnarounds of Trains 3 to 5", "2019-11-01 release"),
    ("2020-06-30", "both", "shutdown", "Customers cancelled cargoes (paid for but not lifted) during the 2020 price collapse", "2020-08-06 release"),
    ("2020-09-30", "both", "shutdown", "Cancelled cargoes continued; Hurricane Laura suspended Sabine Pass operations (August to September 2020)", "2020-11-06 release"),
    ("2020-12-31", "Sabine Pass", "shutdown", "Second hurricane near Sabine Pass (October 2020), mentioned without a volume effect", "2020-11-06 release"),
    ("2021-03-31", "both", "shutdown", "February 2021 winter storm: release says no material impact", "2021-02-24 release"),
    ("2021-03-31", "Corpus Christi", "new_unit", "Train 3 substantial completion, March 2021", "2021-05-04 release"),
    ("2022-03-31", "Sabine Pass", "new_unit", "Train 6 substantial completion, 4 February 2022", "2022-02-24 release"),
    ("2023-06-30", "Sabine Pass", "maintenance", "Planned maintenance turnaround at Sabine Pass", "2023-08-03 release"),
    ("2025-03-31", "Corpus Christi", "new_unit", "Stage 3 Train 1 substantial completion, 16 March 2025 (first LNG December 2024)", "2025-05-08 release"),
    ("2025-06-30", "both", "maintenance", "Large planned maintenance turnaround at Sabine Pass; planned maintenance at Corpus Christi", "2025-08-07 release"),
    ("2025-09-30", "Corpus Christi", "new_unit", "Stage 3 Train 2 substantial completion, 6 August 2025", "2025-08-07 release"),
    ("2025-12-31", "Corpus Christi", "new_unit", "Stage 3 Trains 3 and 4 substantial completion, October and December 2025", "2026-02-26 release"),
    ("2026-03-31", "Corpus Christi", "new_unit", "Stage 3 Train 5 substantial completion, March 2026", "2026-05-07 release"),
    ("2026-06-30", "Corpus Christi", "new_unit", "Stage 3 Train 6 substantial completion, June 2026", "2026-08-06 release"),
    ("2026-09-30", "Corpus Christi", "new_unit", "Stage 3 Train 7 substantial completion, August 2026 (project complete)", "2026-10-29 release"),
]
with open(pathlib.Path(__file__).resolve().parent / "scope_changes.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["period_end", "terminal", "kind", "event", "source"])
    w.writerows(ROWS)
print(len(ROWS), "rows")
