"""Robustness checks on score.py, each run in a temporary copy (no study file changes):
1. PAMA posting assumed on the 20th (not the 10th) of the following month: does any input or lead change?
2. H1 FY2025 split by the printed Q2 column (19,497.5m) instead of half year less the original Q1 (merger restatement);
3. 2020-23 quarters and the per-quarter record of the last 8."""
import pathlib, shutil, subprocess, sys, tempfile, pandas as pd
H = pathlib.Path(__file__).resolve().parent


def run(tag, edit=None):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for f in ['score.py', 'reported.csv', 'units_monthly.csv']:
            shutil.copy(H/f, t/f)
        if edit: edit(t)
        out = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(t/'score.py')], capture_output=True, text=True).stdout
        print(f'===== {tag}'); print('\n'.join(l for l in out.splitlines() if l.startswith(('form ', 'Hardest'))))
        return pd.read_csv(t/'periods.csv')


def day20(t):
    s = (t/'score.py').read_text(encoding='utf-8').replace("pd.Timedelta(days=10), 'assumed 10th'", "pd.Timedelta(days=20), 'assumed 20th'")
    (t/'score.py').write_text(s, encoding='utf-8')


def printed_q2(t):
    r = pd.read_csv(t/'reported.csv'); r.loc[r.quarter == '2024Q4', 'net_sales_pkr_m'] = 19497.476; r.to_csv(t/'reported.csv', index=False)


d = run('as scored')
d20 = run('PAMA posting on the 20th', day20)
print('quarters with lead under 1 day at the 20th:', d20[d20.lead_days < 1].quarter.tolist())
run('H1 FY2025 split by the printed Q2 column', printed_q2)
x = d.dropna(subset=['form']).tail(8).copy()
for c in ['form', 'form_d1', 'S_avg2y', 'S_yearago', 'S_last']:
    x[c+'%'] = ((x[c]-x.actual)/x.actual*100).round(1)
print('\nLast 8 quarters, signed misses (%):'); print(x[['quarter', 'lead_days', 'actual']+[c for c in x if c.endswith('%')]].to_string(index=False))
o = d.dropna(subset=['form'])
o = o[~o.quarter.str[:4].isin(['2020', '2021', '2022', '2023'])]
e = ((o.form-o.actual)/o.actual*100)
print('\nOutside 2020-23: quarters with the form missing by more than 15%:', o[e.abs() > 15].quarter.tolist())
print('lead days by quarter end month (median):', o.groupby(o.quarter.str[-1]).lead_days.median().to_dict())
