"""Second run: extra preliminary files (amendment 1) and the cover pages (release dates) of the preliminary files used in counted quarters."""
from net import fetch, DATA
B = "https://www.census.gov/foreign-trade/Press-Release/steel/"
for ym in ("1509", "1703", "1712", "2003", "1412"):
    print(ym, fetch(B + f"steelp-excel_{ym}.zip", DATA / "zip" / f"steelp-excel_{ym}.zip")[0], flush=True)
for y in range(2015, 2027):
    for m in (2, 5, 8, 11):
        ym = f"{y%100}{m:02d}"
        if (y, m) < (2015, 11) or ym in ("2511",): continue
        print("pdf", ym, fetch(B + f"steelp_{ym}.pdf", DATA / "pdf" / f"steelp_{ym}.pdf")[0], flush=True)
print("done")
