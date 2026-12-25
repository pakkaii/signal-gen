"""Downloads the Census release "New Residential Construction" as first printed (PDF) for the middle month of every quarter, 2013 to 2026,
plus October 2024 to 2026 and January 2025 and 2026 (no separate release exists for November 2025 and February 2026, after the government shutdown). Reruns skip files on disk."""
import sys
from net import fetch, DATA
ms = [f"{y}{m:02d}" for y in range(2026, 2012, -1) for m in (11, 8, 5, 2) if (y, m) not in ((2025, 11), (2026, 2))] + ["202510", "202410", "202601", "202501", "202610"]
for ym in ms:
    u = f"https://www.census.gov/construction/nrc/pdf/newresconst_{ym}.pdf"
    st, h, b = fetch(u, DATA / "nrc" / u.rsplit("/", 1)[1])
    print(ym, st, len(b), flush=True)
    if st in (401, 403, 429): sys.exit("refused: stopping")
