"""Reads each quarter-end CEA dgr2 file and sums 'April 1 till date, actual' (MU) for Adani Power's stations, station by station.
Names are matched by keyword because the report's spelling changes over the years; every match is printed for checking."""
import glob, re, pathlib, warnings, pandas as pd
H = pathlib.Path(__file__).resolve().parent; warnings.simplefilter('ignore')
KEYS = {'Mundra I-II': r'MUNDRA TP[PS]\s*-\s*I\s*&\s*II', 'Mundra III': r'MUNDRA TP[PS]\s*-\s*III', 'Mundra (one row)': r'^(ADANI POWER LIMITED )?MUNDRA TP[PS]\s*$',
        'Tiroda': r'TIRODA|TIRORA', 'Kawai': r'KAWAI', 'Udupi': r'UDUPI', 'Raipur': r'RAIPUR TPP|RAIKHEDA', 'Raigarh': r'RAIGARH TPP|AVANTHA BHANDAR', 'Mahan': r'^(ESSAR )?MAHAN TPP',
        'Pathadi': r'^PATHADI TPP', 'Butibori': r'BUTIBORI', 'Muthiara': r'MUTHIARA|COASTAL ENERGEN'}     # older names checked by capacity and state: TIRORA TPS 3300 MW, RAIKHEDA TPP 1370 MW, AVANTHA BHANDAR 600 MW
EXCLUDE = r'UMTPP|JSW|LANCO VIDARBHA|PATHADI STAGE'


def read(p):
    d = pd.read_excel(p, header=None); s = d.fillna('').astype(str)
    name = s.apply(lambda r: next((v for v in r.tolist() if v.strip()), ''), axis=1).str.replace(r'\s+', ' ', regex=True).str.strip()      # the first filled cell is the station name
    hdr = next(i for i in range(12) if 'TILL DATE' in ' '.join(s.iloc[i]).upper())
    sub = s.iloc[hdr+1]; cols = [j for j in range(s.shape[1]) if 'ACTUAL' in sub.iloc[j].upper()]
    col = cols[-1] if cols else None                                    # the 'April 1 till date' actual column
    out = {}
    for k, rx in KEYS.items():
        m = name[name.str.contains(rx, case=False, regex=True) & ~name.str.contains(EXCLUDE, case=False, regex=True)]
        if len(m): out[k] = (round(sum(pd.to_numeric(d.iloc[i, col], errors='coerce') for i in m.index), 2), ' / '.join(m.tolist())[:120])
    return out, col


if __name__ == '__main__':
    rows = []
    for p in sorted(glob.glob(str(H/'data/dgr/dgr2_*.xls'))):
        e = re.search(r'dgr2_(\d{4}-\d{2}-\d{2})_from_(\d{4}-\d{2}-\d{2})', p); out, col = read(p)
        for k, (v, nm) in out.items(): rows.append(dict(quarter_end=e[1], file_date=e[2], station=k, april_to_date_mu=v, names=nm, column=col))
    d = pd.DataFrame(rows); d.to_csv(H/'stations_april_to_date.csv', index=False)
    print(d.pivot(index='quarter_end', columns='station', values='april_to_date_mu').round(0).to_string())
    print(d.groupby('station').names.agg(lambda x: sorted(set(x))).to_string())
