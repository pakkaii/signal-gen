"""Robustness checks on score.py, run in a temporary copy so no study file changes:
1. passengers from the second independent build (extraction/halfpax_B.csv) instead of build A;
2. dropping halves whose revenue or passengers are not exact first prints (H1 2013/2016 comparatives and the H2s built
   on them; halves with implied passengers);
3. per-half misses of the fixed form, the d=1 side form and the hardest simple forecast outside 2020-23."""
import pathlib, shutil, subprocess, sys, tempfile, pandas as pd
H = pathlib.Path(__file__).resolve().parent
PY = sys.executable


def run(tag, edit=None):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for f in ['score.py', 'halves.csv', 'months.csv', 'guidance.csv', 'halfpax.csv']:
            shutil.copy(H/f, t/f)
        if edit: edit(t)
        out = subprocess.run([PY, '-I', '-X', 'utf8', str(t/'score.py')], capture_output=True, text=True).stdout
        print(f'===== {tag}'); print('\n'.join(l for l in out.splitlines() if l.startswith(('form ', 'form_d1', 'Hardest'))))
        return pd.read_csv(t/'periods.csv')


def use_b(t):
    b = pd.read_csv(H/'extraction/halfpax_B.csv'); a = pd.read_csv(t/'halfpax.csv')
    a = a.merge(b[['half', 'pax']], on='half', how='left', suffixes=('', '_b'))
    a['pax'] = a.pax_b.fillna(a.pax); a.drop(columns='pax_b').to_csv(t/'halfpax.csv', index=False)


def exact_only(t):
    hp = pd.read_csv(t/'halfpax.csv'); hp.loc[hp.exact != 'yes', 'pax'] = None; hp.to_csv(t/'halfpax.csv', index=False)
    hv = pd.read_csv(t/'halves.csv'); hv[~hv.note.fillna('').str.contains('comparative')].to_csv(t/'halves.csv', index=False)


d = run('as scored (build A)')
run('passengers from build B', use_b)
run('exact first prints only (no comparatives, no implied passengers)', exact_only)
o = d[~d.half.str[:4].isin(['2020', '2021', '2022', '2023'])].dropna(subset=['form'])
for c in ['form', 'form_d1', 'S_growth', 'guidance']:
    o[c + '_miss%'] = ((o[c] - o.actual) / o.actual * 100).round(2)
print('\nPer-half signed misses outside 2020-23 (percent of reported revenue):')
print(o[['half', 'lead_days', 'actual'] + [c for c in o if c.endswith('_miss%')]].to_string(index=False))
