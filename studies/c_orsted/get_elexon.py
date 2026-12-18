"""Downloads GB offshore wind output (Elexon BMRS, dataset AGWS, half-hourly, keyless) a week at a time, 2017 on.
Used because Energy-Charts stopped splitting UK wind into onshore and offshore in 2022. 7 s apart, generic name; stops on any refusal."""
import sys, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA/'elexon'; D.mkdir(exist_ok=True)
d = dt.date(2017, 1, 1); end = dt.date(2026, 12, 17)
while d < end:
    e = min(d+dt.timedelta(days=6), end); p = D/f'agws_{d}.json'
    if not p.exists():
        s, h, b = net.fetch(f'https://data.elexon.co.uk/bmrs/api/v1/generation/actual/per-type/wind-and-solar?from={d}&to={e}&format=json', p)
        if s != 200: print('stopped', s, d, flush=True); break
    d = e+dt.timedelta(days=1)
print('done', len(list(D.glob('*.json'))), flush=True)
