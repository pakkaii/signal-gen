"""Three monthly series from the central bank's open data service (Open Database License)."""
from net import fetch, DATA
for c in (7384, 7385, 1380):
    s, h, b = fetch(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{c}/dados?formato=json&dataInicial=01/01/2008&dataFinal=31/12/2026", DATA / f"sgs_{c}.json")
    print(c, s, len(b), b[:90], b[-50:])
