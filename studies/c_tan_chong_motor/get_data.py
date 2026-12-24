"""Registration files 2011 to 2024 from data.gov.my (CC BY 4.0), parquet copies. 2018, 2019, 2025 and 2026 were copied from an earlier study's downloads of 18 December 2026."""
import net
for y in range(2011, 2025):
    if y in (2018, 2019): continue
    s, h, b = net.fetch(f'https://storage.data.gov.my/transportation/cars_{y}.parquet', net.DATA / f'cars_{y}.parquet'); print(y, s, len(b), {k: v for k, v in h.items() if k.lower() == 'last-modified'}, flush=True)
    if s != 200: break
