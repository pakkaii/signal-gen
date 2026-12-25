"""Steel tariff proclamations: plain text from the Federal Register (robots allows these pages)."""
import json, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = json.load(open(DATA / "fr/list.json", encoding="utf8"))
for r in d["results"]:
    n = r["document_number"]
    if n in ("2020-01806","2025-06063","2025-07835","2025-14893","2025-17507","2025-19639","2026-22049","2018-19284","2020-19595","2018-05478"):
        continue
    y, m, dd = r["publication_date"].split("-")
    st, h, b = fetch(f"https://www.federalregister.gov/documents/full_text/text/{y}/{m}/{dd}/{n}.txt", DATA / "fr" / (n + ".txt"))
    print(n, r["signing_date"], st, len(b), flush=True)
