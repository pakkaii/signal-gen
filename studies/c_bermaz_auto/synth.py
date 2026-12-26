"""Dry run of score.py on made-up numbers in a scratch folder, to find coding faults before any real figure is listed."""
import pathlib, shutil, subprocess, sys, numpy as np, pandas as pd
S = pathlib.Path(sys.argv[1]); (S / 'data').mkdir(parents=True, exist_ok=True); H = pathlib.Path(__file__).resolve().parent
for f in ('score.py', 'frozen_choices.json'): shutil.copy2(H / f, S / f)
Q = pd.period_range('2012-01', '2026-10', freq='3M'); n = len(Q); r = np.random.default_rng(1); U = r.uniform(2000, 5000, n)
pd.DataFrame(dict(quarter=[str(q)[:7] for q in Q], U=U, mazda=U, W=U * 1.5, T=U * 40)).to_csv(S / 'registrations.csv', index=False)
pr = [max(pd.Period(str(q)[:7], 'M').end_time + pd.Timedelta(days=40), pd.Timestamp('2014-03-01')).date() for q in Q]
pd.DataFrame(dict(quarter=[str(q)[:7] for q in Q], actual=U * 130, print_date=pr, malaysia=U * 120, philippines=U * 10)).to_csv(S / 'revenue.csv', index=False)
x = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(S / 'score.py')], capture_output=True, text=True); print(x.stdout, x.stderr[-1500:])
