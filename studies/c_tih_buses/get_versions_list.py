"""Dates on which DATA.GOV.HK's own archive saved a new version of table21_eng.csv (official list-file-versions interface)."""
import json, urllib.parse, net
net.DEFAULT_GAP = 10
for t in ["table21_eng.csv", "table23_eng.csv"]:
    u = "https://api.data.gov.hk/v1/historical-archive/list-file-versions?url=" + urllib.parse.quote("https://www.td.gov.hk/datagovhk_tis/mttd-csv/en/" + t, safe="") + "&start=20180101&end=20261223"
    s, h, b = net.fetch(u, net.DATA / ("versions_" + t + ".json")); print(t, s, len(b)); d = json.loads(b); print(d.get("version-count"), d.get("timestamps"))
