"""China Merchants Port: forecasts and score. Rules: frozen_choices.json. Written before any revenue figure was opened.
Needs revenue.csv, parent.csv, timing.csv, data/volumes.csv (local) and the ECB file.   score.py > out_first.txt"""
import pathlib, re, sys
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; nan = np.nan
R = pd.read_csv(H / 'revenue.csv', parse_dates=['release_date']).set_index('half')           # prd, yrd, main, overseas, ports, brazil, brazil_known (date the half's Brazil figure could first be worked out)
assert R.index.is_unique and np.allclose(R[['prd', 'yrd', 'main', 'overseas']].sum(axis=1), R.ports, atol=2.5)
T = pd.read_csv(H / 'timing.csv', parse_dates=['first_upload']).set_index('half'); A = pd.read_csv(H / 'parent.csv', parse_dates=['printed']).set_index('half')
V = pd.read_csv(H / 'data/volumes.csv', dtype={'file': str}); V.terminal = V.terminal.str.replace(r'\s*-\s*', ' - ', regex=True).str.strip()
KEY = dict(wsz=r'^Western Shenzhen(?!/)', cct='^Includ.*CCT', cmps='^CMPS', chiwan='^Chiwan', dongguan='^Dongguan', shunde='^Shunde', shantou='^Shantou', zz='^Zhangzhou', cict='Colombo', hipg='Hambantota', lct='Lom', tcp='TCP', nph='NPH', daxie='Daxie', total='^(CMHI Ports|CMPort ?Total)')
V['key'] = V.terminal.map(lambda t: next((k for k, p in KEY.items() if re.search(p, t)), None)); V = V.dropna(subset='key').groupby(['file', 'kind', 'key'])[['ytd', 'ytd_yearago']].sum()
def g(f, kind, k, c='ytd'): return float(V[c].get((f, kind, k), 0.))
def back(h, n=1): k = 2 * int(h[:4]) + int(h[-1]) - 1 - n; return f'{k // 2}-H{k % 2 + 1}'
def vol(h, kind, k, m=0, c='ytd'):                                                            # volume in the half; m = 1: without its last month
    y, s = h[:4], h[-1]; return g(f'{y}{"06" if s == "1" else "12"}' if not m else f'{y}{"05" if s == "1" else "11"}', kind, k, c) - (g(f'{y}06', kind, k, c) if s == '2' else 0)
CCT = g('201706', 'teu', 'cct') / g('201706', 'teu', 'wsz')
def est(h, kind, k, early):
    if not early: return vol(h, kind, k)
    a, b = vol(h, kind, k, 1), vol(h, kind, k, 1, 'ytd_yearago'); return vol(back(h, 2), kind, k) * a / b if b > 0 and vol(back(h, 2), kind, k) > 0 else a * 6 / 5
def units(h, early=False):                                                                    # units by region and terminal: thousand TEU + bulk/10
    t = lambda k: est(h, 'teu', k, early); b = lambda k: est(h, 'bulk', k, early) / 10; gone = 0 if h < '2018-H1' else 1 / 6 if h == '2018-H1' else 1
    return {'prd': t('wsz') * (1 - CCT * gone) + b('cmps') + t('shunde') + b('shunde') + (b('chiwan') + b('dongguan') if h <= '2018-H1' else 0),
            'yrd': t('daxie') * (0 if h < '2020-H2' else 1 / 3 if h == '2020-H2' else 1), 'main': t('zz') + b('zz') + t('shantou') + b('shantou'),
            'cict': t('cict'), 'hipg': t('hipg') + b('hipg'), 'lct': t('lct'), 'tcp': t('tcp'), 'nph': t('nph')}
X = pd.read_csv(H / 'data/eurofxref-hist-2026-12-23.zip', parse_dates=['Date']).set_index('Date').sort_index(); X = X.loc[:, ['HKD', 'CNY', 'BRL', 'USD']].apply(pd.to_numeric, errors='coerce')
E = pd.DataFrame({'cny': X.HKD / X.CNY, 'brl': X.HKD / X.BRL, 'usd': X.HKD / X.USD, 'eur': X.HKD}); E = E.groupby([f'{d.year}-H{1 if d.month < 7 else 2}' for d in E.index]).mean()
CUR = dict(cict='usd', hipg='usd', nph='usd', lct='eur', tcp='brl')
def form(h, n, early=False, fd=None):                                                         # base = n halves ago
    b = back(h, n); u, v, r = units(h, early), units(b), R.loc[b]; fx = lambda c: E[c][h] / E[c][b]; per = r.prd / v['prd']; out = 0
    for k in ('prd', 'yrd', 'main'): out += r[k] * u[k] / v[k] * fx('cny') if v[k] > 0 and r[k] > 0 else u[k] * per * fx('cny')
    ov, ter = r.overseas, list(CUR)
    if pd.notna(r.brazil) and pd.Timestamp(r.brazil_known) < (fd or R.release_date[h]): out += r.brazil * u['tcp'] / v['tcp'] * fx('brl'); ov -= r.brazil; ter.remove('tcp')
    q = sum(v[k] for k in ter); w = sum(u[k] * fx(CUR[k]) for k in ter); return out + (ov * w / q if q > 0 and ov > 0 else w * per)
rows, h = [], '2012-H1'
while h <= '2026-H1':
    a = {n: R.ports[back(h, n)] for n in (1, 2, 3)}; rel = R.release_date[h]; fd = T.first_upload[h]; assert R.release_date[back(h)] < (fd if pd.notna(fd) else rel)
    d = dict(half=h, first_upload=fd, results=rel, lead=(rel - fd).days if pd.notna(fd) else nan, actual=R.ports[h], form=form(h, 1), F_yearago=form(h, 2), F_early=form(h, 1, True), S_last=a[1], S_yearago=a[2], S_growth=a[2] * a[1] / a[3],
             S_head=a[2] * vol(h, 'teu', 'total') / vol(h, 'teu', 'total', 0, 'ytd_yearago'), S_headlast=a[1] * vol(h, 'teu', 'total') / vol(back(h), 'teu', 'total'), S_pyoy=nan, S_pseq=nan)
    if h in A.index:
        p = A.loc[h]; assert p.printed < rel
        d['S_pyoy'] = a[2] * p.quarter / p.quarter_yearago * E.cny[h] / E.cny[back(h, 2)]; d['S_pseq'] = a[1] * p.quarter / (p.last_half / 2) * E.cny[h] / E.cny[back(h)]
    d['F_mean'] = (d['form'] + d['F_yearago']) / 2; rows.append(d); h = back(h, -1)
P = pd.DataFrame(rows); F = ['form', 'F_yearago', 'F_mean', 'F_early']; S = ['S_last', 'S_yearago', 'S_growth', 'S_head', 'S_headlast']; PA = ['S_pyoy', 'S_pseq']; assert len(P) == 29 and P[F + S].notna().all().all()
M = pd.DataFrame({c: (P[c] / P.actual - 1).abs() * 100 for c in F + S + PA}); y = P.half.str[:4].astype(int); out = ~y.between(2020, 2023); assert out.sum() == 21
hm = {s: round(M[s][out].mean(), 2) for s in S}; HARD = min(hm, key=hm.get); has = out & P.S_pyoy.notna(); hp = {s: round(M[s][has].mean(), 2) for s in PA + [HARD]}; PB = min(PA, key=hp.get)
M['S_mix'] = np.where(P[PB].notna(), M[PB], M[HARD]) if hp[PB] < hp[HARD] else M[HARD]; proven = out & P.first_upload.notna(); assert proven.sum() == 13
l8 = P.index.isin(P.index[out][-8:]); moved = P.half.isin(['2017-H2', '2018-H1', '2018-H2', '2024-H1', '2024-H2'])
views = {'counted (outside 2020-23)': out, 'last 8 counted': l8, 'last 8 of the calendar': P.index >= len(P) - 8, '2012 to 2019': out & (y < 2020), '2024 on': out & (y > 2023), 'proven dates (tally C)': proven, 'timing not proven': out & ~proven, 'with parent figures': has,
         'counted, no big purchase/sale': out & ~moved, 'counted, without June 2026': out & (P.half != '2026-H1'), 'counted, Jan-Jun': out & P.half.str.endswith('1'), 'counted, Jul-Dec': out & P.half.str.endswith('2'), '2020 to 2023': ~out, 'all 29': out | ~out}
def rec(f, s, k, d=1.): e = (P[f] * d / P.actual - 1).abs() * 100; k = k & e.notna() & M[s].notna(); return int(((e < M[s]) & k).sum()), int(k.sum()), e[k].mean(), M[s][k].mean()
print(f'{len(P)} halves, {out.sum()} counted. Average miss of the simple forecasts on the counted halves: {hm}; hardest: {HARD}\non the counted halves with parent figures: {hp}; used in tally B: {PB if hp[PB] < hp[HARD] else HARD}\n')
for s in dict.fromkeys(['S_mix', HARD] + S + PA):
    print(f'== against {s}\n{"":32}' + ''.join(f'{f:>24}' for f in F))
    for n, k in views.items():
        if (k & M[s].notna()).any(): print(f'{n:32}' + ''.join('{:>6}/{:<3}{:6.2f} v {:5.2f}'.format(*rec(f, s, k)) for f in F))
    print()
def verdict(s, k, name):
    w, n, a, b = rec('form', s, k); e = P.index.isin(P.index[k][-8:]); w8 = rec('form', s, e)[0]
    print(f'{name}, against {s}: {w}/{n} = {w / n:.0%}, miss {a:.2f} v {b:.2f}, last 8 {w8}/8 ->', 'worth building' if w / n >= .7 and w8 >= 5 and a < b else 'build with caution' if a <= .9 * b and w / n >= .5 else 'skip')
verdict(HARD, out, 'TALLY A'); verdict('S_mix', out, 'TALLY B'); verdict('S_mix', proven, 'TALLY C (proven dates)'); verdict(HARD, proven, 'proven dates, general rivals only')
print('the worst is the verdict\n\nlead days where proven:', P[proven].lead.agg(['min', 'median', 'max']).to_dict(), P[proven].groupby(P.half.str[-2:]).lead.median().to_dict())
rise = np.sign(P.form - P.S_yearago) == np.sign(P.actual - P.S_yearago); print('rise or fall on a year ago called right:', f'{(rise & out).sum()}/{out.sum()}'); e = P.form / P.actual - 1; print(f'average signed error, counted: {e[out].mean():+.2%}')
print('forecast shifted by', {f'{d:+d}%': tuple(round(x, 2) for x in rec('form', 'S_mix', out, 1 + d / 100)) for d in (-3, -2, -1, 1, 2, 3)})
lo = [(rec('form', 'S_mix', out & (P.index != i)), P.half[i]) for i in P.index[out]]; f = lambda x: (round(x[0][2] / x[0][3], 3), x[1], x[0][:2]); print('dropping one half: ratio of misses from', min(map(f, lo)), 'to', max(map(f, lo)))
print('\n' + P.drop(columns=['F_early']).round(0).to_string(index=False)); print('\nmisses, %\n' + pd.concat([P[['half']], ((P[F + S + PA].div(P.actual, axis=0) - 1) * 100).round(1), pd.Series(np.where(out, 'yes', ''), name='counted')], axis=1).to_string(index=False))
P.to_csv(H / 'periods.csv', index=False, float_format='%.6g', date_format='%Y-%m-%d')
