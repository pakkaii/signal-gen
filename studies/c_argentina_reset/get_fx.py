"""BCRA official rates: Argentine pesos per Chilean peso (CLP) and per dollar (USD), one file per year."""
import net
for cur in ["CLP", "USD"]:
    for y in range(2017, 2027):
        end = "2026-12-24" if y == 2026 else f"{y}-12-31"
        dest = net.DATA / "fx" / f"{cur.lower()}_{y}.json"
        s, _, b = net.fetch(f"https://api.bcra.gob.ar/estadisticascambiarias/v1.0/Cotizaciones/{cur}?fechadesde={y}-01-01&fechahasta={end}&limit=1000", dest)
        print(cur, y, s, len(b), flush=True)
