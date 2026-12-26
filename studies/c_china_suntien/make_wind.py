"""Farm-area wind index from the CORe monthly fields. Needs eccodes: run with data/venv/Scripts/python. Writes wind.csv."""
import csv, json, pathlib
import eccodes as e, numpy as np
H = pathlib.Path(__file__).resolve().parent; FC = json.load(open(H / 'frozen_choices.json', encoding='utf-8'))
A, w = FC['areas'], FC['weights']; tot = sum(w.values()); R = {}
for f in sorted((H / 'data/wind').glob('*.grb')):
    h = e.codes_new_from_message(f.read_bytes()); ym = f.stem
    assert e.codes_get(h, 'dataDate') == int(ym + '01') and e.codes_get(h, 'parameterName') and e.codes_get(h, 'level') == 10, ym
    la, lo, v = e.codes_get_array(h, 'latitudes'), e.codes_get_array(h, 'longitudes'), e.codes_get_values(h); e.codes_release(h)
    near = lambda y, x: v[np.argmin((la - y) ** 2 + (lo - x) ** 2)]
    d = {a: float(np.mean([near(y, x) for y, x in sq])) for a, sq in A.items()}
    d['box'] = float(v[(la > 38) & (la < 42.8) & (lo > 113.5) & (lo < 119.9)].mean()); R[f'{ym[:4]}-{ym[4:]}'] = d
base = {a: np.mean([d[a] for m, d in R.items() if '2016' <= m[:4] <= '2022']) for a in next(iter(R.values()))}
with open(H / 'wind.csv', 'w', newline='', encoding='utf-8') as f:
    c = csv.writer(f); c.writerow(['month', 'index', 'box'] + [a + '_ms' for a in A])
    for m, d in sorted(R.items()): c.writerow([m, round(sum(w[a] * d[a] / base[a] for a in A) / tot, 5), round(d['box'] / base['box'], 5)] + [round(d[a], 3) for a in A])
print(len(R), 'months', min(R), max(R))
