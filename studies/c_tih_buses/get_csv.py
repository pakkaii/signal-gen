"""Open CSV tables of the Monthly Traffic and Transport Digest listed on DATA.GOV.HK (dataset hk-td-tis_17; free reuse with credit), 10 s apart."""
import time, net
net.DEFAULT_GAP = 10
for f in ["mttd_dataspec_eng.pdf", "table21_eng.csv", "table21s_eng.csv", "table22_eng.csv", "table23_eng.csv", "DATA_LAST_REVISION_DATE_eng.csv"]:
    s, h, b = net.fetch("https://www.td.gov.hk/datagovhk_tis/mttd-csv/en/" + f, net.DATA / "csv" / f); print(f, s, len(b), h.get("Last-Modified"), flush=True)
    if s != 200: break
