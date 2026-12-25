"""First printed half-years of the five Hong Kong members from data/hk/raw.csv -> data/figures_hk.csv (LOCAL ONLY, private-use terms). Second half = year less first half, both as first printed. Also checks each value against next year's comparison column."""
import re, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
N = {'fountain': 'fountain_set', 'texhong': 'texhong', 'weiqiao': 'weiqiao', 'jiangnan': 'jiangnan', 'leoch': 'leoch'}; START = {'fountain': 2013}
R = pd.read_csv('data/hk/raw.csv'); R['firm'] = R.file.str.split('_').str[0]; R['date'] = R.file.str.split('_').str[1]; out = []
for f, g in R.groupby('firm'):
    H, Y = {}, {}
    for r in g.sort_values(['date', 'file']).itertuples():
        y, mo = int(r.date[:4]), int(r.date[5:7])
        if y < 2011 or (f == 'fountain' and r.date < '2013-08'): continue
        if not r.ok: print('not used', r.file, r.title); continue
        a = re.search(r'\b(year|twelve months?|six[- ]months?( period)?|half[- ]year)\s+(period\s+)?ended\s.{0,20}?((?:19|20)\d\d)', str(r.title), re.I)
        if a: k, Z = int(a[4]), H if a[1].lower()[:3] in ('six', 'hal') else Y                # by the period named in the title, not by the date
        else: k, Z = (y, H) if mo >= 7 else (y - 1, Y); print('period from the date', r.file, r.title)
        if (k, Z is H) != ((y, True) if mo >= 7 else (y - 1, False)): print('printed late', r.file, r.title)
        if k in Z: print('later print skipped', r.file, r.title, '' if (r.rev, r.cost, r.inv) == (Z[k].rev, Z[k].cost, Z[k].inv) else 'DIFFERENT'); continue
        Z[k] = r
    for Z, w in ((H, 'half'), (Y, 'year')):
        for y in sorted(Z):
            if y + 1 in Z:
                a, b = Z[y], Z[y + 1]; d = max(abs(b.rev0 / a.rev - 1), abs(b.cost0 / a.cost - 1))
                if d > 0: print(f'restated a year later: {f} {w} {y}: sales {100 * (b.rev0 / a.rev - 1):+.2f}%, margin {100 * ((1 - b.cost0 / b.rev0) - (1 - a.cost / a.rev)):+.2f} points')
    for y in sorted(set(H) | set(Y)):
        if y in H: h = H[y]; out.append([N[f], f'{y}-06', 6, h.rev, h.cost, h.inv, h.date, 0, h.file])
        if y - 1 in Y and y in Y and abs(Y[y].rev0 / Y[y - 1].rev - 1) > .05: print('second half not formed, year paper on another basis:', f, y); continue   # frozen_amendment.json
        if y in H and y in Y: v = Y[y]; h = H[y]; out.append([N[f], f'{y}-12', 6, v.rev - h.rev, v.cost - h.cost, v.inv, v.date, 0, v.file + ' less ' + h.file])
        if y not in H or y not in Y: print('missing', f, y, 'half' if y not in H else 'year')
D = pd.DataFrame(out, columns='firm period months revenue cost inventory released seen source'.split())
D.to_csv('data/figures_hk.csv', index=False)
print(D.groupby('firm').agg(first=('period', 'min'), last=('period', 'max'), n=('period', 'size')))
D['days'] = D.inventory / D.cost * 182.5; print(D.groupby('firm').days.describe().round(0).iloc[:, [1, 3, 5, 7]])
