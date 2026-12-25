"""Humana members by month from CMS 'Monthly Enrollment by Plan' files: members_monthly.csv (month, parent rule, members per group) and files.csv (dates).
Groups: ind = Medicare Advantage plans numbered below 800; grp = plans numbered 800 and up (employer and union plans); pdp = stand-alone drug plans;
mmp = Medicare-Medicaid demonstration plans (Humana books these with state contracts, so they are left out). ma_d / grp_d = part of ind / grp in plans with drug cover.
Members of plans with 10 or fewer are printed as '*' and counted as 0; how many such plans is shown."""
import zipfile, io, csv, pathlib, re, collections
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; log = pd.read_csv(H/'requests_log.csv'); log = log[log.saved_as.astype(str).str.startswith('data/zips/plan') & log.status.astype(str).eq('200')].drop_duplicates('saved_as', keep='last').set_index('saved_as')
rows, files, types = [], [], collections.Counter()
for f in sorted((H/'data/zips').glob('plan_*.zip')):
    m = f.stem[5:12]
    if len(f.stem) > 12: print('second copy left out', f.name); continue   # July 2021 is listed twice on cms.gov; the two files are identical
    z = zipfile.ZipFile(f); names = [n for n in z.namelist() if n.lower().endswith('.csv')]
    if len(names) != 1 or not re.search('by_?plan', names[0], re.I): print('skipped', f.name, z.namelist()); continue
    inside = re.search(r'(20\d\d)_?(\d\d)\.csv$', names[0]); assert inside and '-'.join(inside.groups()) == m, (f.name, names)
    d = pd.read_csv(io.BytesIO(z.read(names[0])), dtype=str, encoding='latin-1', keep_default_na=False); d.columns = [c.strip() for c in d.columns]
    d['n'] = pd.to_numeric(d.Enrollment.str.replace(',', '').str.strip(), errors='coerce'); par = d['Parent Organization'].str.strip()
    h = d[par.str.fullmatch(r'Humana,? Inc\.?', case=False)]; o = d[~d.index.isin(h.index) & (par.str.contains('humana', case=False) | d['Organization Marketing Name'].str.contains('humana', case=False) | d['Organization Name'].str.contains('humana', case=False))]
    pid = pd.to_numeric(h['Plan ID'], errors='coerce'); org = h['Organization Type'].str.strip(); pdp = org.str.contains('PDP'); mmp = (org + h['Plan Type']).str.contains('Medicare-Medicaid|MMP|Demo', case=False); D = h['Offers Part D'].str.strip().str.lower().eq('yes'); ma = ~pdp & ~mmp & ~org.str.contains('LI NET', case=False)
    for a, b, n in zip(org, h['Plan Type'], h.n.fillna(0)): types[(a, b.strip())] += n
    s = lambda k: int(h.n[k].sum())
    rows.append(dict(month=m, ind=s(ma & (pid < 800)), grp=s(ma & (pid >= 800)), pdp=s(pdp), mmp=s(mmp), ind_d=s(ma & (pid < 800) & D), grp_d=s(ma & (pid >= 800) & D), pdp_employer=s(pdp & (pid >= 800)), contracts=h['Contract Number'].nunique(), plans=len(h), hidden_plans=int(h.n.isna().sum()), other_parent_named_humana=int(o.n.sum()), other_parents='; '.join(sorted(set(o['Parent Organization']))[:4]), all_us=int(d.n.sum())))
    k = 'data/zips/' + f.name; i = z.getinfo(names[0]).date_time; files.append(dict(month=m, table_made='%04d-%02d-%02d' % i[:3], server_date=log.last_modified.get(k, ''), url=log.url.get(k, '')))
M = pd.DataFrame(rows); assert M.month.is_unique; M.to_csv(H/'members_monthly.csv', index=False); pd.DataFrame(files).to_csv(H/'files.csv', index=False)
print(len(M), M.month.min(), M.month.max()); print({k: int(v) for k, v in types.items()}); print(M.iloc[::6 if len(M) > 30 else 1].drop(columns=['other_parents']).to_string(index=False)); print(M[M.other_parent_named_humana > 0][['month', 'other_parent_named_humana', 'other_parents']].iloc[::12].to_string(index=False))
