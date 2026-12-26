"""Reads each quarter-end CEA dgr2 file (copied from the Adani study's data folder) and takes 'April 1 till date, actual' (million units, MU),
station by station, for JSW Energy's plants. Writes stations_april_to_date.csv."""
import glob, re, pathlib, warnings, pandas as pd
H = pathlib.Path(__file__).resolve().parent; warnings.simplefilter('ignore')
KEYS = {'Torangallu I': r'TORANGALLU TPS\s*\(SBU-I\)', 'Torangallu II': r'TORANGALLU TPS\s*\(SBU-II\)', 'Ratnagiri': r'JSW RATNAGIRI', 'Barmer': r'JALIPA KAPURDI',
        'Karcham': r'KARCHAM WANGTOO', 'Baspa': r'^BASPA', 'Utkal': r'IND BARATH|JSW Energy Utkal', 'Mahanadi': r'^AKALTARA|JSW Mahanadi', 'Kutehr': r'^KUTEHR',
        'Bandakhar': r'^BANDAKHAR', 'Tidong': r'^TIDONG'}


def read(p):
    d = pd.read_excel(p, header=None); s = d.fillna('').astype(str)
    name = s.apply(lambda r: next((v for v in r.tolist() if v.strip()), ''), axis=1).str.replace(r'\s+', ' ', regex=True).str.strip()
    hdr = next(i for i in range(12) if 'TILL DATE' in ' '.join(s.iloc[i]).upper()); sub = s.iloc[hdr+1]
    col = [j for j in range(s.shape[1]) if 'ACTUAL' in sub.iloc[j].upper()][-1]
    cap = next(j for j in range(s.shape[1]) if any('MONITORED' in s.iat[i, j].upper() for i in range(hdr+1)))
    out = {}
    for k, rx in KEYS.items():
        m = name[name.str.contains(rx, case=False, regex=True)]
        if len(m) > 1: raise SystemExit(f'{p} {k}: {m.tolist()}')
        if len(m): i = m.index[0]; out[k] = (pd.to_numeric(d.iloc[i, col], errors='coerce'), pd.to_numeric(d.iloc[i, cap], errors='coerce'), m.iloc[0])
    return out


if __name__ == '__main__':
    rows = []
    for p in sorted(glob.glob(str(H/'data/dgr/dgr2_*.xls'))):
        e = re.search(r'dgr2_(\d{4}-\d{2}-\d{2})_from_(\d{4}-\d{2}-\d{2})', p)
        for k, (v, c, n) in read(p).items(): rows.append(dict(quarter_end=e[1], station=k, april_to_date_mu=round(float(v), 2), capacity_mw=c, name=n))
    d = pd.DataFrame(rows); d.to_csv(H/'stations_april_to_date.csv', index=False)
    c = d.pivot(index='quarter_end', columns='station', values='april_to_date_mu'); c.index = pd.PeriodIndex(c.index, freq='Q')
    q = c.copy()
    for t in c.index:
        if t.quarter != 2: q.loc[t] = c.loc[t] - c.loc[t-1].fillna(0) if t-1 in c.index else float('nan')
    print(q.round(0).to_string())
