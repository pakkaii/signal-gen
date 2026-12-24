"""Date printed inside each notice and report (first full Hungarian date on the first three pages) next to the date in the site's list -> dates.csv"""
import re, subprocess, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent; M = 'január február március április május június július augusztus szeptember október november december'.split()
N = pd.read_csv(H / 'names.csv'); out = []
for r in N[N.kind.isin(['measures', 'report', 'guidance'])].itertuples():
    f = H / f'data/{r.kind}/{r.quarter}.bin'
    if not f.exists(): continue
    t = subprocess.run(['pdftotext', '-layout', '-l', '3' if r.kind == 'measures' else '2', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
    d = [f'{y}-{M.index(m.lower()) + 1:02d}-{int(k):02d}' for y, m, k in re.findall(r'(20\d\d)\s*\.\s*(' + '|'.join(M) + r')\s*(\d{1,2})\s*\.', t, re.I)]
    out.append(dict(kind=r.kind, quarter=r.quarter, listed=r.listed, inside=' '.join(dict.fromkeys(d)), date=d[0] if d else r.listed))
D = pd.DataFrame(out); D.to_csv(H / 'dates.csv', index=False); print(len(D)); print(D[D.date != D.listed].to_string()); print(D[D.inside == ''].to_string())
