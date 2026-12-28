"""Independent review, 28 December 2026. Written from frozen_choices.json; uses nothing from score.py, count.py or checks.py.
Part 1 adds up the raw ONS files again, farms found by NAME (not by licence number). Then forecasts, rivals, farm lists by date, dates.
Prints percentages and counts only, never the printed company figures. Data: Operador Nacional do Sistema Eletrico (ONS), CC BY."""
import csv, datetime as dt, glob, itertools, pathlib, sys, unicodedata
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; HOUR = H.parent/'c_eneva/data/ons'
Q = pd.Period; q = lambda s: Q(s, 'Q')
flat = lambda s: unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().strip().lower()
G = {'AreiaBranca3': ['carcara i', 'carcara ii', 'terral'], 'Gostoso': ['carnaubas', 'reduto', 'santo cristo', 'sao joao'],
     'Vamcruz': ['caicara i', 'caicara ii', 'junco i', 'junco ii'], 'VilaPara': ['vila para i', 'vila para ii', 'vila para iii', 'vila amazonas v'],
     'VSM1': ['ventos de vila paraiba i', 'ventos de vila paraiba ii', 'ventos de vila ceara i', 'ventos de vila ceara ii'],
     'VSM3': ['potiguar b 31', 'potiguar b 32', 'potiguar b 33'], 'Canudos': ['canudos i', 'canudos ii'],
     'VilaAcre': ['vila acre i', 'ventos de vila acre ii'], 'ScoutExtra': ['areia branca']}
WHO = {n: g for g, l in G.items() for n in l}
MIX = {'CJU_RNSDMA': 'mixA', 'CJU_RN5ESMA': 'mixA', 'CJU_RNSM2A': 'mixB'}        # clusters holding VSM 1 and VSM 3 beside other owners' farms


def raw():
    rows = []
    for p in sorted(glob.glob(str(H/'data/farms/wind_*.parquet'))):
        m = pathlib.Path(p).stem[5:]
        if m > '2026_09': continue
        d = pd.read_parquet(p, columns=['id_estado', 'nom_usina', 'din_instante', 'val_geracaoverificada']); d = d[d.id_estado.isin(['RN', 'BA'])]
        nm = {u: WHO.get(flat(u)) for u in d.nom_usina.unique()}; d = d.assign(g=d.nom_usina.map(nm)); d = d[d.g.notna()].drop_duplicates(['nom_usina', 'din_instante'])
        for g, v in d.groupby('g').val_geracaoverificada.sum().items(): rows.append((Q(m.replace('_', '-'), 'M').asfreq('Q'), g, v/2000))
        want = sum(len(l) for l in G.values()); got = d.nom_usina.nunique()
        if got != want: print('  farms found in', m, got, 'of', want)
    st = []
    for p in sorted(glob.glob(str(HOUR/'*.parquet'))):
        y = pathlib.Path(p).stem
        if y[:4] not in ('2018', '2019', '2022', '2023', '2024', '2025', '2026') or y > '2026_09': continue
        d = pd.read_parquet(p, columns=['din_instante', 'id_estado', 'nom_tipousina', 'id_ons', 'nom_usina', 'val_geracao']); d['v'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['q'] = d.din_instante.dt.to_period('Q')
        o = d[d.id_ons.isin(['CJU_RNCAD', 'CJU_RNCNB', 'CJU_RNAMZ'])]
        for (k, i), v in o.groupby(['q', 'id_ons']).v.sum().items(): rows.append((k, 'cl_'+i, v/1000))
        for k, v in d[d.id_ons == 'CJU_RNSDMC'].groupby('q').v.sum().items(): rows.append((k, 'solar', v/1000))
        for (k, i), v in d[d.id_ons.isin(list(MIX))].groupby(['q', 'id_ons']).v.sum().items(): rows.append((k, MIX[i], v/1000))
        d = d[~d.nom_usina.str.contains('MMGD')]; d['t'] = d.nom_tipousina.map(flat).map({'eolieletrica': 'W', 'fotovoltaica': 'S'}); d = d[d.t.notna()]
        for (k, s, t), v in d.groupby(['q', 'id_estado', 't']).v.sum().items(): st.append((k, t+'_'+s, v/1000))
    A = pd.DataFrame(rows, columns=['q', 'g', 'v']).groupby(['q', 'g']).v.sum().unstack().fillna(0); S = pd.DataFrame(st, columns=['q', 'g', 'v']).groupby(['q', 'g']).v.sum().unstack().fillna(0); return A, S


def rd(p): return list(csv.DictReader(open(p, encoding='utf-8')))


A, S = raw()
OWN = ['AreiaBranca3', 'Gostoso', 'Vamcruz', 'VilaPara', 'VSM1', 'VSM3', 'Canudos']
def count(groups=OWN, acre_until='2023Q4', sun=True, extra=()):
    c = {}
    for t in A.index:
        r = A.loc[t]
        if t.year < 2020: c[t] = r.cl_CJU_RNCAD+r.cl_CJU_RNCNB+r.cl_CJU_RNAMZ
        elif t.year >= 2023: c[t] = sum(r[g] for g in groups)+sum(r[g] for g in extra)+(r.VilaAcre if t <= q(acre_until) else 0)+(r.solar if sun else 0)
    return c


REP = {q(r['quarter']): (float(r['total']), dt.date.fromisoformat(r['printed'])) for r in rd(H/'data/reported.csv')}; KIND = {q(r['quarter']): {k: float(r[k]) for k in ('wind', 'solar', 'hybrid')} for r in rd(H/'data/reported.csv')}
F18 = rd(H/'data/fy2018.csv')[0]; MW = {q(r['quarter']): float(r['wind'])+float(r['solar']) for r in rd(H/'data/capacity.csv')}
TS = [q('%dQ%d' % (y, k)) for y in (2019, 2024, 2025, 2026) for k in (1, 2, 3, 4) if (y, k) != (2026, 4)]
CUT = lambda t: t.end_time.date()+dt.timedelta(days=14)
T = {t: v[0] for t, v in REP.items()}
g18 = [float(F18['group_q%d' % i]) for i in (1, 2, 3, 4)]
RIV = dict(T); KR = dict(KIND)
for i in range(4):
    RIV[q('2018Q%d' % (i+1))] = float(F18['total'])*g18[i]/sum(g18); KR[q('2018Q%d' % (i+1))] = {k: float(F18[k])*g18[i]/sum(g18) for k in ('wind', 'solar', 'hybrid')}


def known(t, d=T): return [i for i in sorted(d) if i < t and (REP[i][1] if i in REP else dt.date(2019, 4, 12)) <= CUT(t)]


def ours(c, own=None):
    """own: what the ratio is worked out with (None = the same count)"""
    o = {}; b = own or c
    for t in TS:
        if t.year == 2019:
            k = [i for i in known(t) if i.year == 2019]; num = float(F18['total'])+sum(T[i] for i in k); den = sum(b[q('2018Q%d' % j)] for j in (1, 2, 3, 4))+sum(b[i] for i in k)
        else: k = known(t)[-4:]; num, den = sum(T[i] for i in k), sum(b[i] for i in k)
        o[t] = c[t]*num/den
    return o


def rivals():
    V = {}; P = lambda n, t, v: V.setdefault(n, {}).update({t: v})
    tot = {'RN': ['RN'], 'BA': ['BA'], 'RN+BA': ['RN', 'BA'], 'NE': 'BA SE AL PE PB RN CE PI MA'.split(), 'BR': None}
    def s(t, r, k):
        z = [x[2:] for x in S.columns if x[0] == k] if tot[r] is None else tot[r]; return sum(S.loc[t, k+'_'+x] for x in z if k+'_'+x in S.columns)
    for t in TS:
        K = known(t, RIV); w = [i for i in K if i.year >= 2018] if t.year == 2019 else K[-4:]; l, y = K[-1], t-4; m = lambda n: float(np.mean([RIV[i] for i in K[-n:]]))
        base = {'last': RIV[l], 'year ago': RIV[y], 'average of 4': m(4), 'average of 8': m(8), 'year ago x capacity': RIV[y]*MW[t]/MW[y], 'last x capacity': RIV[l]*MW[t]/MW[l], 'two years': (RIV[y]+RIV[t-8])/2 if t-8 in RIV else RIV[y]}
        ideas = {}
        for r in tot:
            if r == 'BA' : continue
            for nm, f in (('wind', lambda i: s(i, r, 'W')), ('wind+solar', lambda i: s(i, r, 'W')+s(i, r, 'S'))):
                sh = {'four': sum(RIV[i] for i in w)/sum(f(i) for i in w), 'last': RIV[l]/f(l), 'year-ago': RIV[y]/f(y), 'four per MW': sum(RIV[i] for i in w)/sum(f(i)*MW[i] for i in w)*MW[t], 'year-ago per MW': RIV[y]/f(y)/MW[y]*MW[t]}
                sh['mean of three'] = (sh['four']+sh['last']+sh['year-ago'])/3
                for a, x in sh.items(): ideas['%s %s x %s share' % (r, nm, a)] = f(t)*x
            for u in ('RN', 'NE', 'BR'):
                for a, ks in (('four', w), ('last', [l]), ('year-ago', [y])):
                    ds = sum(s(i, u, 'S') for i in ks); ideas['%s wind + %s solar, %s shares' % (r, u, a)] = s(t, r, 'W')*sum(KR[i]['wind'] for i in ks)/sum(s(i, r, 'W') for i in ks)+s(t, u, 'S')*sum(KR[i]['solar'] for i in ks)/ds+sum(KR[i]['hybrid'] for i in ks)/len(ks)
        # new: the two states weighted by announced megawatts per state (674 MW in Rio Grande do Norte, 99 in Bahia from 2024), share of four quarters, with solar of the north-east
        wt = (lambda i: s(i, 'RN', 'W')*674/s(q('2024Q1'), 'RN', 'W')+s(i, 'BA', 'W')*99/s(q('2024Q1'), 'BA', 'W')) if t.year > 2023 else (lambda i: s(i, 'RN', 'W'))
        ideas['two states weighted by megawatts + NE solar, four shares'] = wt(t)*sum(KR[i]['wind'] for i in w)/sum(wt(i) for i in w)+s(t, 'NE', 'S')*sum(KR[i]['solar'] for i in w)/sum(s(i, 'NE', 'S') for i in w)+sum(KR[i]['hybrid'] for i in w)/len(w)
        for n, v in base.items(): P(n, t, v)
        for n, v in ideas.items():
            P(n, t, v)
            for b, u in base.items():
                for a in (.5, .25, .75): P('%d%% %s, rest %s' % (100*a, n, b), t, a*v+(1-a)*u)
            for (b, u), (b2, u2) in itertools.combinations(base.items(), 2): P('third each: %s, %s, %s' % (n, b, b2), t, (v+u+u2)/3)
    return V


def miss(F, ts, h): e = [abs(F[t]-T[t]) for t in ts]; return 100*sum(e)/sum(T[t] for t in ts) if h == 'a' else 100*float(np.mean([x/T[t] for x, t in zip(e, ts)]))
def won(F, R, ts): return sum(abs(F[t]-T[t]) < abs(R[t]-T[t]) for t in ts)
def word(n, w, w8, m, r): return 'too few' if n < 12 else 'worth building' if w >= .7*n and w8 >= 5 and m < r else 'caution' if m <= .9*r and w >= n/2 else 'skip'
def line(name, F, V, ts):
    for h in 'ab':
        k = min(V, key=lambda k: miss(V[k], ts, h)); w, w8, m, r = won(F, V[k], ts), won(F, V[k], ts[-8:]), miss(F, ts, h), miss(V[k], ts, h)
        print('  %-52s %s ours %.2f%% | %.2f%% (%s) | %d of %d, last 8: %d | %s' % (name if h == 'a' else '', h, m, r, k, w, len(ts), w8, word(len(ts), w, w8, m, r)))


print('1. RAW COUNT against counted.csv and state.csv (largest difference, GWh)')
C = count(); cc = {q(r['quarter']): float(r['wind'])+float(r['solar']) for r in rd(H/'counted.csv')}; print('  own farms, %d quarters: %.3f' % (len(cc), max(abs(C[t]-cc[t]) for t in cc)))
ss = {q(r['quarter']): r for r in rd(H/'state.csv')}; print('  Rio Grande do Norte, wind and solar: %.3f' % max(max(abs(S.loc[t, k+'_RN']-float(ss[t][k+'_RN'])) for k in 'WS') for t in ss))
V = rivals(); M = ours(C); OLD = {k: v for k, v in V.items() if k in ('50% RN wind x four share, rest year ago', 'RN wind + NE solar, four shares', 'RN wind x last share', 'year ago', 'two years', 'average of 4')}
print('\n2. FORECASTS AND RIVALS'); line("main, against the draft's hardest", M, {k: V[k] for k in ['50% RN wind x four share, rest year ago']}, TS); print('   quarter by quarter, %:', ', '.join('%s %+.1f' % (t, 100*(M[t]/T[t]-1)) for t in TS))
line('main, against all %d rivals of this script' % len(V), M, V, TS)
for h in 'ab':
    print('   ten hardest,', h)
    for k in sorted(V, key=lambda k: miss(V[k], TS, h))[:10]: print('     %.2f%% won against %d, last 8: %d  %s' % (miss(V[k], TS, h), won(M, V[k], TS), won(M, V[k], TS[-8:]), k))
print('   fewest wins against any rival with a miss under 12%%: %d of 15' % min(won(M, v, TS) for v in V.values() if miss(v, TS, 'a') < 12))
print('\n3. FARM LISTS A READER COULD HAVE HAD (against all rivals)')
line('sale of Vila Acre not noticed before the April 2024 release', {**M, q('2024Q1'): ours(count(acre_until='2024Q1'))[q('2024Q1')]}, V, TS)
line('sale never noticed', ours(count(acre_until='2030Q1')), V, TS)
line('VSM 1 and VSM 3 not matched to farms: left out', ours(count([g for g in OWN if g not in ('VSM1', 'VSM3')])), V, TS)
line('VSM 1 and 3: whole clusters with other owners', ours(count([g for g in OWN if g not in ('VSM1', 'VSM3')], extra=('mixA', 'mixB'))), V, TS)
line("scout's list, one farm too many", ours(count(extra=('ScoutExtra',))), V, TS)
line('Canudos left out', ours(count([g for g in OWN if g != 'Canudos'])), V, TS)
line('no sun: wind farms only', ours(count(sun=False)), V, TS)
print('\n4. DATES'); sub = lambda f: [t for t in TS if f(t)]
print('  leads in days:', ', '.join('%s %d' % (t, (REP[t][1]-CUT(t)).days) for t in TS)); print('  2025Q4 is dated 28 January 2026 in the release (table: 29): lead 14; no forecast changes')
line('cut-off after 27 May 2024 (stamp of the ONS pages)', M, V, sub(lambda t: CUT(t) > dt.date(2024, 5, 27))); line('without 2019', M, V, sub(lambda t: t.year > 2019)); line('without 2024Q1', M, V, sub(lambda t: t != q('2024Q1'))); line('without the two long leads', M, V, sub(lambda t: t not in (q('2019Q2'), q('2024Q2'))))
print('\n5. SHORTER FORM'); line('plain count', {t: C[t] for t in TS}, V, TS); line('plain count x 0.99 (hindsight, for information)', {t: .99*C[t] for t in TS}, V, TS)
print('  main beats plain count in %d of 15, last 8: %d' % (won(M, C, TS), won(M, C, TS[-8:])))
for h in 'ab': print('  %s: main %.2f%%, plain %.2f%%; since 2025 main %.2f%%, plain %.2f%%' % (h, miss(M, TS, h), miss(C, TS, h), miss(M, TS[-7:], h), miss(C, TS[-7:], h)))
print('\n6. ONE WIN LESS'); w = won(M, V['50% RN wind x four share, rest year ago'], TS); print('  bar for the full word: 11 of 15; won', w, '; with one less:', word(15, w-1, 5, 2.3, 8.7))
R0 = {'draft': V['50% RN wind x four share, rest year ago']}; line("ten quarters after the stamp, draft's hardest rival", M, R0, sub(lambda t: CUT(t) > dt.date(2024, 5, 27)))
print('\n7. CANUDOS IN 2023: missing from the farm file until December 2023; hourly file, GWh by month')
z = []
for p in sorted(glob.glob(str(HOUR/'2023_*.parquet')))+[str(HOUR/'2024_01.parquet')]:
    d = pd.read_parquet(p, columns=['nom_usina', 'id_ons', 'val_geracao']); d = d[d.id_ons.eq('CJU_BACAN') | d.nom_usina.map(flat).str.contains('canudos')]; z.append('%s %.0f' % (pathlib.Path(p).stem, pd.to_numeric(d.val_geracao, errors='coerce').sum()/1000))
print('  '+', '.join(z)); print('  farm file, December 2023 (the quarter): %.0f' % A.loc[q('2023Q4')].Canudos)
