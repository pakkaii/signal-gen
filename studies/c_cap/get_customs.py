"""Downloads Chile's customs files 'exports by code and month, FOB dollars' for the years not yet on disk (names from the
service's own list page). 12 seconds apart; stops for good at the first refusal; prints stamps, never a value."""
import pathlib, sys, time
import net
B = "https://www.aduana.cl/aduana/site/docs/20181214/20181214095532/"
D = net.DATA / "customs"
for y, f in {2014: "expomensamto2014.xlsx", 2016: "expomensamto2016.xlsx", 2017: "expomensamto2017.xlsx", 2018: "expo_sa_monto_0112_2018_v2.xlsx",
             2019: "expo_sa_monto_0112_2019_v2.xlsx", 2023: "expo_sa_monto_0112_2023_v2.xlsx", 2020: "expo_sa_monto_0112_2020_v2.xlsx",
             2021: "expo_sa_monto_0112_2021_v2.xlsx", 2022: "expo_sa_monto_0112_2022.xlsx"}.items():
    p = D / f"{y}.xlsx"
    if p.exists(): continue
    if (D / "stopped.txt").exists(): sys.exit("stopped for good earlier")
    s, h, b = net.fetch(B + f, p)
    print(y, s, len(b), b[:2] == b"PK", h.get("Last-Modified"), flush=True)
    if s != 200 or b[:2] != b"PK":
        D.mkdir(parents=True, exist_ok=True); (D / "stopped.txt").write_text(f"{y} {s}"); sys.exit("stopped")
