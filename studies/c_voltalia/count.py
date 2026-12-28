"""Adds up the output of Voltalia's own farms (MWh -> GWh) from ONS's open files (CC BY; credit: Operador Nacional do Sistema Eletrico), and the totals of states and regions
without any names (for the simple forecasts). Writes counted.csv and state.csv. Prints only how complete the files are, never an output figure.
2018 and 2019: three clusters that held only Voltalia's farms (ONS's own table of plants per cluster, usina_conjunto). From 2023: the farm-by-farm file for wind.
Solar: the cluster Serra do Mel C, which holds only Serra do Mel I to VI (same table), from the hourly plant file."""
import glob, pathlib, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; R = H.parent/'c_eneva/data/ons'
FARMS = {'030832-3': 'Carcara I', '030897-8': 'Carcara II', '030898-6': 'Terral', '030831-5': 'Carnaubas', '030843-9': 'Reduto', '030849-8': 'Santo Cristo', '030804-8': 'Sao Joao',
         '030895-1': 'Caicara I', '030915-0': 'Caicara II', '030902-8': 'Junco I', '030914-1': 'Junco II', '031750-0': 'Vila Amazonas V', '031759-4': 'Vila Para I', '031757-8': 'Vila Para II', '031765-9': 'Vila Para III',
         '036981-0': 'Ventos de Vila Paraiba I', '036985-3': 'Ventos de Vila Paraiba II', '036974-8': 'Ventos de Vila Ceara I', '036976-4': 'Ventos de Vila Ceara II',
         '040600-7': 'Potiguar B 31', '040601-5': 'Potiguar B 32', '040602-3': 'Potiguar B 33', '046757-0': 'Canudos I', '046758-8': 'Canudos II', '033752-8': 'Vila Acre I', '033753-6': 'Vila Acre II'}
SOLD = {'033752-8': '2024-01-01', '033753-6': '2024-01-01'}          # sold at the end of 2023 (release of 24 April 2024)
OLD = ['CJU_RNCAD', 'CJU_RNCNB', 'CJU_RNAMZ']; SUN = ['CJU_RNSDMC']; NE = ['BA', 'SE', 'AL', 'PE', 'PB', 'RN', 'CE', 'PI', 'MA']


def main():
    own, st = [], []
    for p in sorted(glob.glob(str(R/'*.parquet'))):
        if int(pathlib.Path(p).name[:4]) not in (2018, 2019, 2022, 2023, 2024, 2025, 2026) or pathlib.Path(p).name[:7] > '2026_09': continue
        d = pd.read_parquet(p, columns=['din_instante', 'id_estado', 'nom_tipousina', 'nom_usina', 'id_ons', 'val_geracao']); d['v'] = pd.to_numeric(d.val_geracao, errors='coerce')
        d['day'] = d.din_instante.dt.normalize()
        o = d[(d.id_ons.isin(OLD) & (d.day < '2020-01-01')) | d.id_ons.isin(SUN)]
        own.append(pd.DataFrame({'day': o.day, 'kind': o.id_ons.isin(SUN).map({True: 'solar', False: 'wind'}), 'v': o.v}).groupby(['day', 'kind']).v.sum().reset_index())
        k = d.nom_tipousina.map({'EOLIELÉTRICA': 'W', 'FOTOVOLTAICA': 'S'}); g = d[k.notna() & ~d.nom_usina.str.contains('MMGD')].copy(); g['k'] = k
        g['q'] = g.day.dt.to_period('Q').astype(str)
        for r, m in (('RN', g.id_estado == 'RN'), ('RNBA', g.id_estado.isin(['RN', 'BA'])), ('NE', g.id_estado.isin(NE)), ('BR', g.id_estado.notna())):
            x = g[m].groupby(['q', 'k']).v.sum().reset_index(); x['name'] = x.k+'_'+r; st.append(x[['q', 'name', 'v']])
    miss = []
    for p in sorted(glob.glob(str(H/'data/farms/wind_*.parquet'))):
        m = pathlib.Path(p).stem[5:]
        if m > '2026_09': continue
        d = pd.read_parquet(p); d['c'] = d.ceg.astype(str).str.extract(r'(\d{6}-\d)')[0]; d = d[d.c.isin(FARMS)].drop_duplicates(['c', 'din_instante'])
        d['day'] = d.din_instante.dt.normalize(); d['v'] = pd.to_numeric(d.val_geracaoverificada, errors='coerce')/2
        d = d[~((d.c == '033752-8') | (d.c == '033753-6')) | (d.day < '2024-01-01')]
        half = pd.Period(m.replace('_', '-')).days_in_month*48
        for c, x in d.groupby('c'): miss.append((m, FARMS[c], round(100*(1-x.v.notna().sum()/half), 2)))
        own.append(d.groupby('day').v.sum().reset_index().assign(kind='wind'))
    a = pd.concat(own).groupby(['day', 'kind']).v.sum().unstack().fillna(0); a['q'] = a.index.to_period('Q').astype(str); a = a[(a.index < '2020-01-01') | (a.index >= '2023-01-01')]
    rows = []
    for q, x in a.groupby('q'):
        P = pd.Period(q); n = (P.end_time.normalize()-P.start_time).days+1; r = {'quarter': q, 'days': len(x)}
        if 'solar' not in x: x['solar'] = 0
        for k in ('wind', 'solar'):
            r[k] = x[k].sum()/1000
            for cut in (3, 10): y = x[x.index <= P.end_time.normalize()-pd.Timedelta(days=cut)]; r[f'{k}_less{cut}'] = y[k].sum()/1000*n/(n-cut)
            y = x[x.index.month != P.end_time.month]; r[k+'_two'] = y[k].sum()/1000*n/len(y)
        rows.append(r)
    pd.DataFrame(rows).round(3).to_csv(H/'counted.csv', index=False)
    s = pd.concat(st).groupby(['q', 'name']).v.sum().unstack().fillna(0)/1000; s.index.name = 'quarter'; s.round(2).to_csv(H/'state.csv')
    M = pd.DataFrame(miss, columns=['month', 'farm', 'empty_pct']); n = M.groupby('month').farm.nunique()
    print('days per quarter', {r['quarter']: r['days'] for r in rows}); print('farms found per month', n.to_dict())
    print('farm-months with over 2% empty half-hours:'); print(M[M.empty_pct > 2].to_string(index=False)); print('mean empty %.3f%%' % M.empty_pct.mean())


if __name__ == '__main__': main()
