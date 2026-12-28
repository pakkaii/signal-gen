"""Day pages "Hong Kong and Mainland Market Highlights" of the Hong Kong exchange (www.hkex.com.hk; permission reported by the
owner, 21 December 2026). This study fetches July 2011 to December 2016 only; 2017 to 2019 and 2023Q4 to 2026Q3 are read from
studies/c_china_galaxy/data/days.

One request at a time, 7 seconds apart or more, shared lock with every other fetcher of the project. Can be stopped at any
time and started again: saved days are not asked for twice. Stops for good (data/STOPPED.txt) at the first refusal, bot page,
timeout, broken line or page that is not a proper one; there is no second try.
Order: October 2011 to December 2016, then September back to July 2011 (it is not known how far back the pages go).
Run:  .venv/Scripts/python -X utf8 studies/c_citic/get_turnover.py        (add a number to fetch only that many pages)"""
import datetime as dt
import json
import sys

import net
from net import fetch, DATA, HERE
from trading_days import open_days

net.GAP["www.hkex.com.hk"] = 7
OWN = [f"{y}Q{n}" for y in range(2011, 2017) for n in (1, 2, 3, 4) if (y, n) >= (2011, 3)]
GALAXY = [f"{y}Q{n}" for y in (2017, 2018, 2019) for n in (1, 2, 3, 4)] + ["2023Q4"] + \
         [f"{y}Q{n}" for y in (2024, 2025, 2026) for n in (1, 2, 3, 4) if (y, n) != (2026, 4)]
QUARTERS = OWN + GALAXY
GDAYS = HERE.parent / "c_china_galaxy/data/days"
URL = "https://www.hkex.com.hk/eng/csm/ws/Highlightsearch.asmx/GetData?LangCode=en&TDD={}&TMM={}&TYYYY={}"
STOP = DATA / "STOPPED.txt"


def path(d):
    return (DATA / "days" if d.year < 2017 else GDAYS) / f"{d:%Y%m%d}.json"


def wanted():
    return [d for q in OWN[1:] for d in open_days(q)] + open_days(OWN[0])[::-1]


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
    todo = [d for d in days if not path(d).exists()]
    print(f"{len(days)} days needed, {len(days) - len(todo)} saved, {len(todo)} to fetch", flush=True)
    for i, d in enumerate(todo[:limit], 1):
        s, h, b = fetch(URL.format(d.day, d.month, d.year))
        if s != 200 or not ok(b):
            STOP.parent.mkdir(parents=True, exist_ok=True)
            STOP.write_text(f"{d} status {s}, {len(b)} bytes")
            raise SystemExit(f"STOPPED at {d}: status {s}. Nothing more will be asked.")
        p = path(d)
        p.parent.mkdir(parents=True, exist_ok=True)
        t = p.with_suffix(".tmp")
        t.write_bytes(b)
        t.replace(p)
        if i % 100 == 0:
            print(dt.datetime.now().strftime("%H:%M"), i, "of", len(todo), "last", d, flush=True)
    left = sum(not path(d).exists() for d in days)
    print("done" if not left else f"{left} days left", flush=True)


if __name__ == "__main__":
    main()
