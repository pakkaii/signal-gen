"""Statistics Norway (open licence, CC BY 4.0): monthly tables, January 2013 to September 2026 only, so that nothing for October to December 2026 is fetched. Writes data/series.csv. Prints counts of filled months, no value."""
import csv, json, pathlib, sys
import net
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; B = "https://data.ssb.no/api/pxwebapi/v2/tables/"
W = ["94016111_2003", "94016112_2003", "94016119_2003", "94016121_2003", "94016122_2003", "94016129_2003", "94016191_2003", "94016192_2003", "94016199_2003"]; M = ["94017101_2004", "94017109_2004"]
MONTHS = [f"{y}M{m:02d}" for y in range(2013, 2027) for m in range(1, 13) if (y, m) <= (2026, 9)]
def get(table, name, **v):
    q = "&".join(f"valueCodes[{k}]={','.join(x)}" for k, x in v.items())
    s, h, b = net.fetch(f"{B}{table}/data?lang=en&outputFormat=json-stat2&{q}&valueCodes[Tid]={','.join(MONTHS)}", D / "ssb" / name)
    if s != 200: sys.exit(f"STOP {table}: {s}")
    d = json.loads(b); ids, size = d["id"], d["size"]; ix = [list(d["dimension"][i]["category"]["index"]) for i in ids]; o = {}
    for n in range(len(d["value"])):
        k, r = [], n
        for j in range(len(ids) - 1, -1, -1): k.append(ix[j][r % size[j]]); r //= size[j]
        o[tuple(reversed(k))] = d["value"][n]
    print(table, d["label"][:80], "updated", d.get("updated"), "| values", len(o), "empty", sum(x is None for x in o.values())); return ids, o
def add(out, name, ids, o, keep, factor=1):
    t = ids.index("Tid")
    for m in MONTHS:
        v = [x for k, x in o.items() if k[t] == m and keep(k)]
        if not v or any(x is None for x in v): sys.exit(f"{name} {m}: empty")
        out.append([name, m.replace("M", "-"), sum(v) * factor])
if __name__ == "__main__":
    out = []; i, o = get("11008", "seats.json", Varekoder=W + M, ImpEks=["2"], Land=["00"], ContentsCode=["Verdi", "Mengde2"])
    c = i.index("Varekoder"); k = i.index("ContentsCode")
    for n, L, w in (("SEATS_WOOD", W, "Verdi"), ("SEATS_METAL", M, "Verdi"), ("SEATS_NUMBER", W + M, "Mengde2")): add(out, n, i, o, lambda x: x[c] in L and x[k] == w)
    i, o = get("08806", "sitc82.json", SITC=["82"], ImpEks=["2"], Land=["00"], ContentsCode=["Verdi"]); add(out, "FURN_X", i, o, lambda x: True, 1000)
    i, o = get("08864", "mainland.json", HovedVareStrommer=["Etotusorn"], ContentsCode=["UjusterteTall"]); add(out, "MAINLAND_X", i, o, lambda x: True)
    i, o = get("07096", "turnover.json", Marked=["00", "02"], PKoder=["P120", "P105"], ContentsCode=["Ujustert"]); a, b = i.index("Marked"), i.index("PKoder")
    for n, x1, x2 in (("TURN_FURN", "00", "P120"), ("TURN_FURN_X", "02", "P120"), ("TURN_MANUF", "00", "P105")): add(out, n, i, o, lambda x: x[a] == x1 and x[b] == x2)
    i, o = get("07095", "production.json", PKoder=["P120"], ContentsCode=["PeriodeRa"]); add(out, "PROD_FURN", i, o, lambda x: True)
    w = csv.writer(open(D / "series.csv", "w", newline="", encoding="utf-8")); w.writerow(["name", "month", "value"]); w.writerows(out); print("series", len({r[0] for r in out}), "rows", len(out))
