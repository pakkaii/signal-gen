"""get_more.py: presentations that may hold a yearly export sales target (own list only, 10 s apart)."""
import sys
from net import fetch, DATA
F="""2018-11-28 BRL-AGM-presentation-2018-final2.pdf
2019-01-31 2019-01-31-December-quarter-update-investor-presentation.pdf
2019-09-10 2019-09-10-Year-end-investor-presentation.pdf
2024-02-29 Half-Year-Results-Webcast-Presentation.pdf
2024-08-27 FY24-Results-Presentation-Aug-2024-.pdf
2025-08-29 2025-08-29-FY25-results-presentation.pdf
2026-09-02 3114143.pdf
2025-02-27 December-2024-Half-Year-Results-Webcast-Presentation.pdf
2019-08-27 2019-08-27-Results-announcement.pdf"""
for l in F.splitlines():
    d,n=l.split(" ",1); s,_,b=fetch("https://www.bathurst.co.nz/assets/reports/"+n,DATA/"p"/f"{d}.pdf"); print(d,s,len(b),flush=True)
    if s in (401,403,429,503) or str(s).startswith("ERR"): sys.exit("stopped")
