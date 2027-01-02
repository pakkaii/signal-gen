"""Downloads the inputs: get_data.py flow | prices | reservoir. One request at a time, 10 s apart; stops for good at the first refusal. Nothing after 30 September 2026 is asked for, except that a file of a whole year or week may hold later values; those are dropped.
The NVE key is read from the project's own key file and sent as a header to hydapi.nve.no only; it is never printed, logged or saved."""
import csv, datetime as dt, json, pathlib, sys, time, urllib.error, urllib.request
from net import DATA, LOG, fetch
UTC = dt.timezone.utc; END = dt.datetime(2026, 9, 30, 22, tzinfo=UTC)
def out(name, head, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as g: w = csv.writer(g); w.writerow(head); w.writerows(rows)
    print(name, len(rows), flush=True)


def flow():
    key = (pathlib.Path(__file__).resolve().parents[1] / "idea_scout/data/nve_key.txt").read_text(encoding="utf-8-sig").strip()
    def ask(res, a, b):
        f = DATA / f"raw/flow_{res}_{a[:10]}{'_x' if 'T' in a else ''}.json"
        if not f.exists():
            u = f"https://hydapi.nve.no/api/v1/Observations?StationId=19.127.0&Parameter=1001&VersionNumber=1&ResolutionTime={res}&ReferenceTime={a}/{b}"; time.sleep(10)
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script/1.0", "accept": "application/json", "X-API-Key": key}), timeout=120) as r: st, h, body = r.status, dict(r.headers), r.read()
            except urllib.error.HTTPError as e: st, h, body = e.code, dict(e.headers), b""
            with open(LOG, "a", newline="", encoding="utf-8") as g: csv.writer(g).writerow([dt.datetime.now(UTC).isoformat(timespec="seconds"), "hydapi.nve.no", "GET", u, st, len(body), "", f"data/raw/{f.name}" if st == 200 else ""])
            print(st, len(body), {k: v for k, v in h.items() if "limit" in k.lower()}, flush=True)
            if st != 200: sys.exit("stopped at the first refusal")
            f.parent.mkdir(exist_ok=True); f.write_bytes(body)
        d = json.loads(f.read_text("utf-8"))["data"][0]; print(d["stationName"], d["parameterName"], d["unit"], d["method"], d["observationCount"]); return [(o["time"], o["value"], o.get("quality"), o.get("correction")) for o in d["observations"]]
    D = [o for a, b in (("2007-01-01", "2016-12-31"), ("2017-01-01", "2026-09-30")) for o in ask(1440, a, b)]
    X = lambda d: (d + "T00:00:00Z", d + "T23:59:00Z")            # the service stops at midnight before the last day asked for: the missing last days are asked for singly
    D += ask(1440, *X("2026-09-30"))
    out("flow_d.csv", ["date", "m3s", "quality"], [(t[:10], v, q) for t, v, q, c in D if v is not None])
    L = [o for a, b in (("2016-12-31", "2017-12-31"), ("2018-01-01", "2018-12-31"), ("2019-01-01", "2019-12-31"), ("2022-12-31", "2023-12-31"), ("2024-01-01", "2024-12-31"), ("2025-01-01", "2025-12-31"), ("2026-01-01", "2026-09-30")) for o in ask(60, a, b)]
    L += [o for d in ("2023-12-31", "2024-12-31", "2025-12-31", "2026-09-30") for o in ask(60, *X(d))]
    X = {}                                                        # -9999 marks a missing hour: left out
    for t, v, q, c in L:
        u = dt.datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(UTC)
        if v is not None and v > 0 and u < END: X[u.strftime("%Y-%m-%dT%H")] = (v, q)
    out("flow_h.csv", ["utc", "m3s", "quality"], [(u, *X[u]) for u in sorted(X)])


def prices():
    B = "https://www.smard.de/app/chart_data/4997/DE/"
    def get(n):
        s, h, b = fetch(B + n, DATA / "raw/smard" / n.replace("/", "_"))
        if s != 200: sys.exit(f"stopped: {s} {n}")
        return json.loads(b)
    ms = lambda y, m, d: dt.datetime(y, m, d, tzinfo=UTC).timestamp() * 1000
    from zoneinfo import ZoneInfo
    BE = ZoneInfo("Europe/Berlin"); T = lambda t: dt.datetime.fromtimestamp(t / 1000, UTC); D = {}
    for t in get("index_day.json")["timestamps"]:
        if t > ms(2016, 12, 1):
            for a, v in get(f"4997_DE_day_{t}.json")["series"]:
                if v is not None and T(a) < END: D[T(a).astimezone(BE).date().isoformat()] = v
    out("price_d.csv", ["date", "eur"], sorted(D.items()))
    span = [(ms(y, 1, 1), ms(y, 10, 1)) for y in (2017, 2018, 2019)] + [(ms(2023, 1, 1), ms(2026, 10, 1))]; L = get("index_hour.json")["timestamps"]; H = {}
    want = [t for t in L if any(t < b and t + 7.1 * 864e5 > a for a, b in span)]; print("weeks", len(want), flush=True)
    for i, t in enumerate(want):
        for a, v in get(f"4997_DE_hour_{t}.json")["series"]:
            if v is not None and T(a) < END: H[T(a).strftime("%Y-%m-%dT%H")] = v
        if i % 50 == 0: print(i, flush=True)
    out("price_h.csv", ["utc", "eur"], sorted(H.items()))


def reservoir():
    s, h, b = fetch("https://biapi.nve.no/magasinstatistikk/api/Magasinstatistikk/HentOffentligData", DATA / "raw/reservoir.json")
    if s != 200: sys.exit(f"stopped: {s}")
    d = json.loads(b); print(d[0]); out("reservoir.csv", ["date", "fill"], sorted((x["dato_Id"][:10], x["fyllingsgrad"]) for x in d if x["omrType"] == "EL" and x["omrnr"] == 2 and x["dato_Id"] <= "2026-09-30"))


if __name__ == "__main__": {"flow": flow, "prices": prices, "reservoir": reservoir}[sys.argv[1]]()
