"""Independent review: rebuilds counts, forecasts and rivals from the raw files with own code (frozen_choices.json read, score.py not imported).
Prints percentages and counts only, never the table of printed figures. Raw daily sums are cached in data/ (ignored by git)."""
import csv, glob, itertools, pathlib, sys, datetime as dt
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H/'data'; ONS = H.parent/'c_eneva/data/ons'; FARM = H.parent/'c_voltalia/data/farms'
CL = {r['ons_id']: (r['state'], float(r['mw'])) for r in csv.DictReader(open(H/'farms.csv', encoding='utf-8'))}
Q = lambda s: pd.Period(s, 'Q')
TS = [Q(x) for x in ['2019Q3', '2019Q4']]+list(pd.period_range('2024Q1', '2026Q3', freq='Q'))

# ---------- 1 raw files
def raw():
    f = D/'review_daily.pkl'
    if f.exists(): return pd.read_pickle(f)
    pl, st, fm = [], [], []
    for p in sorted(ONS.glob('*.parquet')):
        if p.stem[:4] in ('2018', '2019') or '2022' <= p.stem[:7] <= '2026_09':
            d = pd.read_parquet(p, columns=['din_instante', 'nom_tipousina', 'id_estado', 'id_ons', 'nom_usina', 'val_geracao']); d = d[d.nom_tipousina.str.startswith('EOL')].copy()
            d['v'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['day'] = d.din_instante.dt.floor('D'); d['id'] = d.id_ons.fillna('').str.strip()
            dup = d.duplicated(['din_instante', 'id_estado', 'id', 'nom_usina']).sum(); assert dup == 0, (p, dup)
            pl.append(d.groupby(['day', 'id_estado', 'id']).v.agg(['sum', 'count', 'size']).reset_index()); st.append(d.groupby(['day', 'id_estado']).v.sum().reset_index())
    for p in sorted(FARM.glob('wind_20*.parquet')):
        if p.stem[5:] > '2026_09': continue
        d = pd.read_parquet(p, columns=['nom_conjuntousina', 'nom_usina', 'ceg', 'id_estado', 'din_instante', 'val_geracaoverificada']); d = d[d.id_estado.isin(['RN', 'CE', 'RS'])].drop_duplicates(['ceg', 'din_instante'])
        d['day'] = d.din_instante.dt.floor('D'); d['v'] = d.val_geracaoverificada/2; fm.append(d.groupby(['day', 'nom_conjuntousina', 'nom_usina', 'ceg']).v.agg(['sum', 'count']).reset_index())
    z = tuple(map(pd.concat, (pl, st, fm))); pd.to_pickle(z, f); return z

pl, st, fm = raw(); per = lambda s: pd.PeriodIndex(s, freq='Q')
P = pl[pl.id.isin(CL)].copy(); P['q'] = per(P.day); c = P.pivot_table(index='q', columns='id', values='sum', aggfunc='sum').fillna(0)/1000
fm['q'] = per(fm.day); av = fm[fm.ceg.str.contains('031887-6')].groupby('q')['sum'].sum()/1000
AV = pd.Series({q: c.loc[q, 'CJU_RNMVD']*28.2/171.8 if q.year < 2020 else av.get(q, np.nan) for q in c.index})
own = c.sum(axis=1)-AV; saved = pd.read_csv(H/'counted.csv'); saved.index = [Q(x) for x in saved.quarter]
print('1. RAW FILES. counted quarters rebuilt', len(saved), '| largest difference from counted.csv, GWh: %.4f' % (own[saved.index]-saved.own).abs().max())
z = P.groupby('q')[['count', 'size']].sum(); n = P.groupby('q').id.nunique(); hrs = pd.Series({q: ((q.end_time.normalize()-q.start_time).days+1)*24*n[q] for q in n.index})
print('   hours missing or empty, by quarter (all clusters):', {str(q): int(hrs[q]-z['count'][q]) for q in saved.index if hrs[q] != z['count'][q]})
S = st.copy(); S['q'] = per(S.day); W = S.pivot_table(index='q', columns='id_estado', values='v', aggfunc='sum').fillna(0)/1000
ss = pd.read_csv(H/'state.csv'); ss.index = [Q(x) for x in ss.quarter]; print('   state totals: largest difference from state.csv, GWh: %.3f' % max((W.loc[ss.index, e]-ss['W_'+e]).abs().max() for e in ('RN', 'CE', 'RS')), '| Brazil %.3f' % (W.loc[ss.index].sum(axis=1)-ss.W_BR).abs().max())
own = own[saved.index]

# farm-by-farm file against the clusters, 2023 on (second route to the same count)
names = {'Conj. Santa Clara', 'Conj. Morro dos Ventos', 'Conj. Morro dos Ventos II', 'Conj. Macacos', 'Conj. Campo dos Ventos', 'Conj. Bloco Sul', 'Conj. Gameleira'}
f = fm[fm.ceg.str.contains('|'.join(['030292', '030308', '030293', '030307', '030378', '030304', '030351', '030301', '030310', '030311', '030302', '030300', '030503', '030504', '030889', '030672', '030660', '030661', '030671', '031072', '030500', '031071', '031069', '031427', '031425', '032215', '031372', '031373', '031412', '037959', '037999', '038002', '038006']))]
g = f.groupby('q')['sum'].sum()/1000; rn = saved.RN[[q for q in saved.index if q.year >= 2023]]; print('   Rio Grande do Norte, %d farms by ANEEL code in the farm file against the clusters: middle ratio %.4f, range %.4f to %.4f' % (f.ceg.nunique(), (g[rn.index]/rn).median(), (g[rn.index]/rn).min(), (g[rn.index]/rn).max()))

# ---------- printed figures
R = pd.read_csv(D/'reported.csv'); R.index = [Q(x) for x in R.quarter]; T = R.wind.astype(float); PR = pd.to_datetime(R.printed); FREE = pd.to_datetime(R.rivals_from.fillna(R.printed)); X = pd.read_csv(D/'cuts.csv'); X.index = [Q(x) for x in X.quarter]
cut = lambda t, d=14: t.end_time.normalize()+pd.Timedelta(days=d)

def main_f(cnt, t, k=4, shift=0, lag=14):
    u = [q for q in T.index if q < t and PR[q]+pd.Timedelta(days=shift) <= cut(t, lag) and q in cnt.index][-k:]; return cnt[t]*T[u].sum()/cnt[u].sum()

def s1(cnt, t):
    u = [q for q in T.index if q < t and PR[q] <= cut(t) and q in cnt.index]; y = t-4 if t-4 in u else u[-1]; return cnt[t]*T[y]/cnt[y]

# ---------- rivals, all written anew
NEW, OLD = {'RN': 841.61, 'CE': 428.6, 'RS': 120.0}, {'RN': 759.96, 'CE': 428.6, 'RS': 120.0}
mw = lambda e, q: (NEW if q >= Q('2021Q4') else OLD)[e]; cf = lambda e, q: ss['W_'+e][q]/ss['M_'+e][q]; allmw = lambda q: sum(mw(e, q) for e in NEW); w_ = lambda e: (lambda q: ss['W_'+e][q])
TOT = {'RN': w_('RN'), 'CE': w_('CE'), 'RS': w_('RS'), 'RN+CE': lambda q: ss.W_RN[q]+ss.W_CE[q], 'RN+CE+RS': lambda q: ss.W_RN[q]+ss.W_CE[q]+ss.W_RS[q], 'north-east': w_('NE'), 'Brazil': w_('BR'),
       'cf RN': lambda q: cf('RN', q)*allmw(q), 'cf CE': lambda q: cf('CE', q)*allmw(q), 'cf Brazil': lambda q: cf('BR', q)*allmw(q), 'OWN3': lambda q: sum(cf(e, q)*mw(e, q) for e in NEW), 'OWN2': lambda q: sum(cf(e, q)*mw(e, q) for e in ('RN', 'CE')), 'W x mw': lambda q: sum(ss['W_'+e][q]*mw(e, q) for e in NEW)}

def past(t):
    K = [q for q in T.index if q < t and FREE[q] <= cut(t)]; l, y = K[-1], t-4; a = lambda n: T[K[-n:]].mean(); g1 = T[l]/T[l-4] if l-4 in T.index else 1.; pv = [q for q in K[-4:] if q-4 in T.index]
    g4 = sum(T[q] for q in pv)/sum(T[q-4] for q in pv) if pv else 1.; sea = lambda n: np.mean([T[t-4*j] for j in range(1, n+1) if t-4*j in T.index])
    b = {'last': T[l], 'ya': T[y], 'ya g1': T[y]*g1, 'ya g4': T[y]*g4, 'two': sea(2), 'a3': a(3), 'a4': a(4), 'a6': a(6), 'a8': a(8)}
    o = dict(b); o.update({'a2': a(2), 'three': sea(3), 'ya half g1': T[y]*(1+g1)/2, 'two g4': sea(2)*g4}); Z = [q for q in X.index if q < t and pd.Timestamp(X.printed[q]) <= cut(t)]
    for nm, s in (('lastcut', 1), ('usualcut', 4)): o['ya before cuts '+nm] = T[y]/(1-X.share[y])*(1-X.share[Z[-s:]].mean()) if y in Z else T[y]
    for i, j in itertools.combinations(b, 2): o['half %s half %s' % (i, j)] = (b[i]+b[j])/2
    return K, b, o

def signal_free(t):
    K, b, o = past(t); l, y = K[-1], t-4; w4 = K[-4:]
    s = {}
    for nm, q in TOT.items():
        h = {'four': T[w4].sum()/sum(map(q, w4)), 'last': T[l]/q(l), 'ya': T[y]/q(y)}; h['three'] = np.mean(list(h.values())); h['last+ya'] = (h['last']+h['ya'])/2; h['2y'] = (h['ya']+(T[t-8]/q(t-8) if t-8 in T.index and t-8 in ss.index else h['ya']))/2
        for k, v in h.items(): s[nm+' | '+k] = v*q(t)
    s['OWN3 | none'] = TOT['OWN3'](t); tr = [q for q in K if q in ss.index][-12:]
    for nm, xs in (('RN, CE', lambda q: [ss.W_RN[q], ss.W_CE[q]]), ('cf3', lambda q: [1e3*cf(e, q) for e in NEW]), ('OWN3, const', lambda q: [TOT['OWN3'](q), 1e3])):
        s['line '+nm] = np.linalg.lstsq(np.array([xs(q) for q in tr])/1e3, T[tr].values, rcond=None)[0]@np.array(xs(t))/1e3 if len(tr) >= 8 else s['OWN3 | four']
    for k, v in s.items():
        o['N '+k] = v
        for m, u in b.items(): o['N %s 50/50 %s' % (k, m)] = (v+u)/2; o['N %s 75/25 %s' % (k, m)] = .75*v+.25*u
    return o

V = pd.DataFrame({t: signal_free(t) for t in TS}); y = T[TS]; A = pd.Series({t: main_f(own, t) for t in TS})
E = lambda F: (F-y).abs()
def miss(F, h, ts=TS): e = E(F)[ts]; return 100*(e.sum()/y[ts].sum() if h == 'a' else (e/y[ts]).mean())
def win(F, G, ts=TS): return int((E(F)[ts] < E(G)[ts]-1e-9).sum())
def word(n, w, w8, m, r): return 'too few' if n < 12 else 'worth building' if w >= .7*n and w8 >= 5 and m < r else 'caution' if m <= .9*r and 2*w >= n else 'skip'
def best(VV, h, ts=TS): e = (VV[ts]-y[ts]).abs(); return (e.sum(axis=1) if h == 'a' else (e/y[ts]).mean(axis=1)).idxmin()
def judge(F, VV=V, ts=TS):
    o = []
    for h in 'ab': k = best(VV, h, ts); a = (miss(F, h, ts), miss(VV.loc[k], h, ts), win(F, VV.loc[k], ts), win(F, VV.loc[k], ts[-8:])); o.append('%s %.2f%% v %.2f%%, %d of %d, last 8: %d, %s' % (h, a[0], a[1], a[2], len(ts), a[3], word(len(ts), a[2], a[3], a[0], a[1])))
    return ' | '.join(o)
print('\n2. SCORE REBUILT. rivals', len(V)); print('  ', judge(A)); print('   hardest:', best(V, 'a'), '/', best(V, 'b')); own_past = V[~V.index.str.startswith('N ')]; print("   company's own past only:", judge(A, own_past))
for h in 'ab': e = pd.Series({k: miss(V.loc[k], h) for k in V.index}).nsmallest(5); print('   five hardest', h, [(k, round(v, 2), win(A, V.loc[k])) for k, v in e.items()])
SS1 = pd.Series({t: s1(own, t) for t in TS}); print('   plain count:', judge(own[TS])); print('   year-ago ratio:', judge(SS1)); print('   method beats the plain count in %d, the year-ago ratio in %d' % (win(A, own[TS]), win(A, SS1)))
print('   quarter by quarter, method and hardest, %:', ', '.join('%s %+.1f/%+.1f' % (t, 100*(A[t]/y[t]-1), 100*(V.loc[best(V, 'a')][t]/y[t]-1)) for t in TS))

print('\n3. RIVALS NOBODY NAMED (made after the score: they can lower, never raise)'); U = {}
for h in 'ab':
    top = list(pd.Series({k: miss(V.loc[k], h) for k in V.index}).nsmallest(3).index)
    for r in (2, 3):
        for m in itertools.combinations(top, r): U['mean of hardest: '+' + '.join(m)] = V.loc[list(m)].mean()
for nm in ('OWN3', 'OWN2', 'RN+CE+RS', 'RN', 'Brazil', 'cf RN', 'cf Brazil'):
    q = TOT[nm]; o = {}
    for t in TS:
        K = [k for k in T.index if k < t and FREE[k] <= cut(t)]; l, ya = K[-1], t-4; h = lambda k: T[k]/q(k); inn = [k for k in K if k in ss.index]
        o.setdefault('step 1', {})[t] = q(t)*h(ya)*(h(l)/h(l-4) if l-4 in inn else 1); o.setdefault('step half', {})[t] = q(t)*h(ya)*(1+(h(l)/h(l-4) if l-4 in inn else 1))/2
        pv = [k for k in inn[-4:] if k-4 in inn]; st4 = sum(T[k] for k in pv)/sum(q(k)*h(k-4) for k in pv) if pv else 1; o.setdefault('step four', {})[t] = q(t)*h(ya)*st4; o.setdefault('step four half', {})[t] = q(t)*h(ya)*(1+st4)/2
        half = [k for k in inn if (k.quarter > 2) == (t.quarter > 2)]
        for n in (2, 3, 4): o.setdefault('last %d of the same half-year' % n, {})[t] = q(t)*np.mean([h(k) for k in half[-n:]])
        for n in (6, 8): o.setdefault('mean share of %d' % n, {})[t] = q(t)*np.mean([h(k) for k in inn[-n:]])
        if ya in X.index and pd.Timestamp(X.printed[ya]) <= cut(t): Z = [k for k in X.index if k < t and pd.Timestamp(X.printed[k]) <= cut(t)]; adj = (1-X.share[Z[-1]])/(1-X.share[Z[-1]-4]) if Z[-1]-4 in Z else 1.
        else: adj = 1.
        o.setdefault('ya share, step of company cuts', {})[t] = q(t)*h(ya)*adj
    for k, v in o.items():
        v = pd.Series(v); U['%s | %s' % (nm, k)] = v
        for w in (.1, .25, .5): U['%s | %s, %d%% year ago' % (nm, k, 100*w)] = (1-w)*v+w*V.loc['ya']; U['%s | %s, %d%% ya g4' % (nm, k, 100*w)] = (1-w)*v+w*V.loc['ya g4']
U = pd.DataFrame(U).T[TS]; print('   made:', len(U))
for h in 'ab':
    e = pd.Series({k: miss(U.loc[k], h) for k in U.index}).nsmallest(6)
    for k, v in e.items(): w, w8 = win(A, U.loc[k]), win(A, U.loc[k], TS[-8:]); print('   %s %.2f%%  won %d, last 8: %d  %s  %s' % (h, v, w, w8, word(13, w, w8, miss(A, h), v), k))
VU = pd.concat([V, U]); lo = [(k, win(A, VU.loc[k]), miss(A, 'a')/miss(VU.loc[k], 'a')) for k in VU.index if word(13, win(A, VU.loc[k]), 9, miss(A, 'a'), miss(VU.loc[k], 'a')) == 'skip']; print('   rivals, named or added, that alone would give "skip":', len(lo), lo[:4]); print('   fewest wins against any of the ten hardest of all:', min(win(A, VU.loc[k]) for k in pd.Series({k: miss(VU.loc[k], 'a') for k in VU.index}).nsmallest(10).index))
print('   without hindsight, best record so far among named and added:')
for h in 'ab': B = pd.Series({TS[j]: VU.loc[best(VU, h, TS[:j])][TS[j]] for j in range(1, 13)}); ts = TS[1:]; print('     %s ours %.2f%% | %.2f%% | won %d of 12' % (h, miss(A, h, ts), miss(B.reindex(TS), h, ts), win(A, B.reindex(TS), ts)))
print('   a plain reader\'s rivals (miss a, wins of the method):', {k: (round(miss(V.loc[k], 'a'), 1), win(A, V.loc[k])) for k in ('ya', 'ya g1', 'N RN | ya', 'N RN+CE+RS | ya', 'N Brazil | ya', 'N cf RN | ya', 'N OWN3 | ya', 'N OWN3 | four')})

print('\n4. OTHER FARM LISTS'); base = c.loc[saved.index]
def lst(nm, cnt): F = pd.Series({t: main_f(cnt, t) for t in TS}); print('   %-62s %s' % (nm, judge(F)))
for k in CL: lst('without '+k, own-(base[k]-(AV[saved.index] if k == 'CJU_RNMVD' else 0)))
lst('Aventura I left in', base.sum(axis=1)); lst('Aventura I by megawatts in every year', base.sum(axis=1)-base.CJU_RNMVD*28.2/171.8)
for sh in (.08, .25): lst('Aventura I at %d%% of the cluster in 2018 and 2019' % (100*sh), base.sum(axis=1)-pd.Series({q: base.CJU_RNMVD[q]*sh if q.year < 2020 else AV[q] for q in saved.index}))
r = (av/(c.CJU_RNMVD)).dropna(); print('   Aventura I, share of its cluster since 2023: %.3f to %.3f, by megawatts %.3f' % (r.min(), r.max(), 28.2/171.8))
lst('Gameleira missed (list of 2019 never renewed)', own-base.CJU_RNGAM); lst('Ceara raised for the five small farms (84 MW)', own+(base[[k for k in CL if CL[k][0] == 'CE']].sum(axis=1))*84.3/344.3)
pp = pl.copy(); pp['q'] = per(pp.day); allc = pp[pp.id_estado == 'RN'].groupby(['q', 'id'])['sum'].sum().unstack().fillna(0)/1000; ids = [i for i in allc.columns if i.startswith('CJU_RN') and i not in CL]
nm = fm[fm.nom_conjuntousina.str.contains('Renascen')]; ren = nm.groupby('q')['sum'].sum()/1000; print('   Renascenca clusters since 2023: %.0f%% of the count (farm file; the draft leaves them out)' % (100*(ren/own).dropna().mean()))

print('\n5. DATES'); lead = {str(t): (PR[t]-cut(t)).days for t in TS}; print('   leads:', lead, '| shortest', min(lead.values()))
for sh in (7, 14, 21): print('   printed figures usable %d days later:' % sh, judge(pd.Series({t: main_f(own, t, shift=sh) for t in TS})))
for lag in (5, 21): print('   forecast made %d days after the quarter:' % lag, judge(pd.Series({t: main_f(own, t, lag=lag) for t in TS})))
for t0 in ('2024Q2',): ts = [t for t in TS if t >= Q(t0)]; print('   from %s only:' % t0, judge(A, V, ts)); k = best(V, 'a'); print('     same, against the hardest rival of all 13: %.2f%% v %.2f%%, won %d of %d' % (miss(A, 'a', ts), miss(V.loc[k], 'a', ts), win(A, V.loc[k], ts), len(ts)))

print('\n6. FRAGILITY'); print('   ratio over k quarters:', {k: judge(pd.Series({t: main_f(own, t, k) for t in TS})).split(' | ')[0] for k in (1, 2, 3, 5, 6, 8)})
for h in 'ab':
    o = []
    for t in TS: ts = [u for u in TS if u != t]; k = best(V, h, ts); o.append(word(12, win(A, V.loc[k], ts), win(A, V.loc[k], ts[-8:]), miss(A, h, ts), miss(V.loc[k], h, ts)))
    print('   without one quarter', h, pd.Series(o).value_counts().to_dict())
k = best(V, 'a'); m = ((E(V.loc[k])-E(A))/y*100).sort_values(); print('   margin of each quarter against the hardest, points:', {str(t): round(v, 1) for t, v in m.items()})
print('   +-0.5 GWh rounding of printed figures and of the closest win: closest win margin %.1f GWh' % (E(V.loc[k])-E(A))[(E(V.loc[k]) > E(A))].min())
for nm, F in (('method', A), ('plain count', own[TS]), ('year-ago ratio', SS1)): d = 100*(F/y-1); print('   %-15s mean signed miss %+.2f%%, last four %s' % (nm, d.mean(), [round(v, 1) for v in d[-4:]]))

print('\n7. MORE'); top = [k for k in pd.Series({k: miss(VU.loc[k], 'a') for k in VU.index}).nsmallest(6).index]; M = pd.DataFrame({' + '.join(m): VU.loc[list(m)].mean() for r in (2, 3) for m in itertools.combinations(top, r)}).T[TS]
for h in 'ab': k = best(M, h); print('   means of the six hardest of all, %d mixes, %s: hardest %.2f%%, won %d, last 8: %d; fewest wins against any %d' % (len(M), h, miss(M.loc[k], h), win(A, M.loc[k]), win(A, M.loc[k], TS[-8:]), min(win(A, M.loc[i]) for i in M.index)))
nmz = pd.read_parquet(ONS/'2024_03.parquet', columns=['id_estado', 'nom_usina', 'id_ons']).drop_duplicates(); r_ids = sorted(set(nmz[nmz.nom_usina.str.contains('Renascen', case=False)].id_ons.str.strip())); full = pp.groupby(['q', 'id'])['sum'].sum().unstack().fillna(0)/1000
print('   Renascenca ids', r_ids, '| in the raw files for 2018-19 and since 2023:', bool((full.loc[saved.index, r_ids] > 0).all().all())); lst("both Renascenca clusters added (scouts' first list)", own+full.loc[saved.index, r_ids].sum(axis=1)); lst('the same with Aventura I left in', base.sum(axis=1)+full.loc[saved.index, r_ids].sum(axis=1))
vc = pd.read_csv(H.parent/'c_voltalia/counted.csv'); vc.index = [Q(x) for x in vc.iloc[:, 0]]; col = [x for x in vc.columns if x in ('own', 'total', 'count', 'counted')]; print('   Voltalia columns', list(vc.columns)[:8])
v = vc[col[0]] if col else vc.select_dtypes('number').iloc[:, 1]; ts = [t for t in TS if t in v.index and t-4 in v.index]; print('   change on the year, CPFL count against Voltalia count (%s), %d quarters: correlation %.2f' % (v.name, len(ts), np.corrcoef([own[t]/own[t-4]-1 for t in ts], [v[t]/v[t-4]-1 for t in ts])[0, 1]))
import re
vm = {Q(a): float(b) for a, b in re.findall(r'(20\d\dQ\d) cut-off .*?ours ([+-][\d.]+)', (H.parent/'c_voltalia/out_first.txt').read_text(encoding='utf-8'))}; ts = [t for t in TS if t in vm]
print('   misses of this method against those of the Voltalia test, %d quarters: correlation %.2f' % (len(ts), np.corrcoef([100*(A[t]/y[t]-1) for t in ts], [vm[t] for t in ts])[0, 1]))
print('   wins turned into losses that bring the word to skip:', next(i for i in range(1, 9) if 2*(8-i) < 13))
