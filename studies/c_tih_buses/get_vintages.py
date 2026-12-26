"""Archive copies of table 2.1 on DATA.GOV.HK: the last one saved on or before each forecast date from 5 Aug 2020 on, the first of all, and the first after the gap of mid-2026. 10 s apart."""
import json, urllib.parse, net
net.DEFAULT_GAP = 10
ts = json.load(open(net.DATA / "versions_table21_eng.csv.json"))["timestamps"]
want = {ts[0], "20261029-2247"} | {max(t for t in ts if t[:8] <= d) for y in range(2020, 2027) for d in (f"{y}0805", f"{y + 1}0305") if d < "20260901"}
for t in sorted(want):
    s, h, b = net.fetch("https://api.data.gov.hk/v1/historical-archive/get-file?url=" + urllib.parse.quote("https://www.td.gov.hk/datagovhk_tis/mttd-csv/en/table21_eng.csv", safe="") + "&time=" + t, net.DATA / "vintages" / f"{t}.csv")
    print(t, s, len(b), h.get("Last-Modified"), flush=True)
    if s != 200: break
