"""Downloads Energy-Charts public power for the UK, Denmark, Germany and the Netherlands, 2015 on (keyless). 7 s apart, generic name."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
for c in ('uk', 'dk', 'de', 'nl'):
    for y in range(2015, 2027):
        p = net.DATA/f'ec_{c}_{y}.json'
        if not p.exists():
            s, h, b = net.fetch(f'https://api.energy-charts.info/public_power?country={c}&start={y-1}-12-31&end={y+1}-01-01', p); print(c, y, s, len(b), flush=True)
print('done')
