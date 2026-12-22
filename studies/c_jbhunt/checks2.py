"""Review checks (22 Dec 2026), after the first run. score.py is not edited or re-run; this reads periods.csv and scores.csv
and prints only (> checks2_output.txt).
1 lead (main form): median and range of the assumed lead; 2 the outside-2020-23 record without 2024Q1 and 2024Q2 (hindsight,
shown only to say how many quarters the skip hangs on); 3 last 8 against S_last; 4 CSX normal weekly median (containers
originated, every week in the file); 5 number of versions tried (score.py forms x timing views, plus checks.py variants)."""
import sys, pathlib
sys.dont_write_bytecode = True          # importing score.py must not leave a __pycache__ folder
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import score as S
sys.stdout.reconfigure(encoding='utf-8')
HARD = 'S_yearago'
P = pd.read_csv(H/'periods.csv')
d = P[P.weeks_left_out == 0].reset_index(drop=True)

print('1. Lead, main form (results date minus assumed forecast date, quarter end + 8 days), 34 scored quarters')
print(f'   median {d.lead_days.median():.0f} days, min {d.lead_days.min()}, max {d.lead_days.max()}')

print('\n2. Outside 2020-23 without 2024Q1 and 2024Q2 (dropping them is hindsight; shown only to count what the skip hangs on)')
o = S.out(d); x = o[~o.quarter.isin(['2024Q1', '2024Q2'])]
s = S.score(x, 'form', HARD)
print(f"   {s['wins']}/{s['of']} = {s['wins']/s['of']:.0%} v {HARD}; miss {s['miss']}% v {s['hard_miss']}%; "
      f"miss {(1 - s['miss']/s['hard_miss'])*100:.0f}% smaller (caution needs >= 10% and at least half won; pass needs >= 70%)")
s0 = S.score(o, 'form', HARD)
print(f"   with them (as scored): {s0['wins']}/{s0['of']}; miss {s0['miss']}% v {s0['hard_miss']}%; "
      f"miss {(1 - s0['miss']/s0['hard_miss'])*100:.0f}% smaller")

print('\n3. Last 8 (2024Q4-2026Q3) against S_last (same as last quarter)')
L8 = d.dropna(subset=['form', 'actual']).tail(8)
w, n, m = S.score(L8, 'form', HARD)['all']['S_last']
print(f"   {L8.quarter.iloc[0]}-{L8.quarter.iloc[-1]}: {w}/{n} won; form miss {S.score(L8, 'form', HARD)['miss']}% v S_last {m}%")

print('\n4. CSX containers originated per week, every week in the STB file')
W = S.weekly(); c = W['CSX'].dropna()
print(f'   {len(c)} weeks ({c.index.min().date()} to {c.index.max().date()}): median {c.median():,.0f}; '
      f'without the two odd weeks (2017-06-30, 2020-09-18): median {c.drop([pd.Timestamp("2017-06-30"), pd.Timestamp("2020-09-18")]).median():,.0f}')

print('\n5. Versions tried')
sc = pd.read_csv(H/'scores.csv')
pairs = sc[['weeks_left_out', 'form']].drop_duplicates()
k0 = pairs[pairs.weeks_left_out == 0].form.tolist(); kmain = sorted(pairs[(pairs.form == 'form') & (pairs.weeks_left_out > 0)].weeks_left_out)
CHECKS_VARIANTS = ['main form with the two odd CSX weeks dropped (checks.py section 6)']   # the only new forecast in checks.py
SWEEP = [3, 7, 14]                      # checks.py section 3: the same main forecasts at later posting dates (lead only)
print(f'   score.py: {len(pairs)} forecast versions = {len(k0)} forms with all weeks ({", ".join(k0)}) + main form with the last '
      f'{", ".join(map(str, kmain))} weeks left out; each scored in up to {sc.view.nunique()} views (subsets of quarters)')
print(f'   checks.py: {len(CHECKS_VARIANTS)} more forecast version ({CHECKS_VARIANTS[0]}); plus {len(SWEEP)} later posting dates '
      f'(+{", +".join(map(str, SWEEP))} days) for the main form, which change only the lead')
print(f'   total forecast versions: {len(pairs) + len(CHECKS_VARIANTS)} (1 frozen main form counts; the rest are side forms and views)')
