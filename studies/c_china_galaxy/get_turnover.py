"""Day pages "Hong Kong and Mainland Market Highlights" of the Hong Kong exchange (owner-reported permission,
21 December 2026). One page per weekday of the quarters the frozen formula needs: 2017Q1 to 2019Q4 and
2023Q4 to 2026Q3. Weekends are skipped, and for 2017 to 2025 the listed mainland holidays too.

Can be stopped at any time and started again: saved days are not asked for twice. Stops for good at the first
answer that is not a proper page. Run:  .venv/Scripts/python -X utf8 studies/c_china_galaxy/get_turnover.py
      add a number to fetch only that many pages."""
import datetime as dt
import json
import sys

from net import fetch, DATA
from trading_days import open_days, quarter_range, weekdays

QUARTERS = [f"{y}Q{n}" for y in (2017, 2018, 2019) for n in (1, 2, 3, 4)] + ["2023Q4"] + \
           [f"{y}Q{n}" for y in (2024, 2025, 2026) for n in (1, 2, 3, 4) if (y, n) != (2026, 4)]
URL = "https://www.hkex.com.hk/eng/csm/ws/Highlightsearch.asmx/GetData?LangCode=en&TDD={}&TMM={}&TYYYY={}"
STOP = DATA / "STOPPED.txt"


def wanted():
    out = []
    for q in QUARTERS:
        out += list(weekdays(*quarter_range(q))) if q.startswith("2026") else open_days(q)
    return out


def ok(body):
    try:
        d = json.loads(body)
        return d.get("title") == "Market highlights" and len(d["data"]) >= 10
    except Exception:  # noqa: BLE001
        return False


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    if STOP.exists():
        raise SystemExit("stopped earlier: " + STOP.read_text())
    days = wanted()
    todo = [d for d in days if not (DATA / "days" / f"{d:%Y%m%d}.json").exists()]
    print(f"{len(days)} days needed, {len(days) - len(todo)} saved, {len(todo)} to fetch", flush=True)
    for i, d in enumerate(todo[:limit], 1):
        s, h, b = fetch(URL.format(d.day, d.month, d.year))
        if s != 200 or not ok(b):
            if isinstance(s, str) and "timed out" not in s.lower() and "timeout" not in s.lower():   # our line dropped: one more try
                import time
                print(d, s, "one more try in 60 seconds", flush=True)
                time.sleep(60)
                s, h, b = fetch(URL.format(d.day, d.month, d.year))
            if s != 200 or not ok(b):
                STOP.parent.mkdir(parents=True, exist_ok=True)
                STOP.write_text(f"{d} status {s}, {len(b)} bytes")
                raise SystemExit(f"STOPPED at {d}: status {s}. Nothing more will be asked.")
        p = DATA / "days" / f"{d:%Y%m%d}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        t = p.with_suffix(".tmp")
        t.write_bytes(b)
        t.replace(p)
        if i % 100 == 0:
            print(dt.datetime.now().strftime("%H:%M"), i, "of", len(todo), "last", d, flush=True)
    left = sum(not (DATA / "days" / f"{d:%Y%m%d}.json").exists() for d in days)
    print("done" if not left else f"{left} days left", flush=True)


if __name__ == "__main__":
    main()
