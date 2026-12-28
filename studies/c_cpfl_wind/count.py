"""Adds up the output of CPFL's own wind farms (MWh -> GWh) from ONS's open files (CC BY; credit: Operador Nacional do Sistema Eletrico) and, without names, the wind totals of
states and regions with their installed megawatts (for the simple forecasts). Writes counted.csv and state.csv. Prints only how complete the files are, never an output figure.
Rows are found by ONS's identifier, which did not change when the names did (1 May 2026; Icaraizinho 1 January 2026). The cluster Morro dos Ventos also holds Aventura I, another owner's farm (28.2 of
171.8 MW): taken out with the farm-by-farm file from 2023, and by its share of the megawatts in 2018 and 2019, when no farm file existed."""
import glob, pathlib, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; R = H.parent/'c_eneva/data/ons'; F = H.parent/'c_voltalia/data/farms'
OWN = {'CJU_CEARD': 'CE', 'CEUCZ': 'CE', 'CEUFM': 'CE', 'CJU_CECHE': 'CE', 'CJU_RNBSL': 'RN', 'CJU_RNCDV': 'RN', 'CJU_RNMAC': 'RN', 'CJU_RNMVT': 'RN', 'CJU_RNMVD': 'RN', 'CJU_RNSTC': 'RN', 'CJU_RNGAM': 'RN', 'CJU_RSACA': 'RS'}
AV, AVMW = '031887-6', 28.2/171.8
NE = ['BA', 'SE', 'AL', 'PE', 'PB', 'RN', 'CE', 'PI', 'MA']; YEARS = ('2018', '2019', '2022', '2023', '2024', '2025', '2026')


def main():
    own, st = [], []
    for p in sorted(glob.glob(str(R/'*.parquet'))):
        if pathlib.Path(p).name[:4] not in YEARS or pathlib.Path(p).name[:7] > '2026_09': continue
        d = pd.read_parquet(p, columns=['din_instante', 'id_estado', 'nom_tipousina', 'id_ons', 'val_geracao']); d = d[d.nom_tipousina == 'EOLIELÉTRICA']
        d['v'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['id_ons'] = d.id_ons.astype(str).str.strip(); d['day'] = d.din_instante.dt.normalize()
        st.append(d.groupby(['day', 'id_estado']).v.sum().reset_index()); o = d[d.id_ons.isin(OWN)]; own.append(o.groupby(['day', 'id_ons']).v.sum().reset_index())
    own = pd.concat(own).groupby(['day', 'id_ons']).v.sum().unstack().fillna(0); av = []
    for p in sorted(glob.glob(str(F/'wind_*.parquet'))):
        d = pd.read_parquet(p, columns=['ceg', 'din_instante', 'val_geracaoverificada']); d = d[d.ceg.astype(str).str.contains(AV)].drop_duplicates('din_instante')
        av.append((pd.to_numeric(d.val_geracaoverificada, errors='coerce')/2).groupby(d.din_instante.dt.normalize()).sum())
    av = pd.concat(av).reindex(own.index).fillna(0); old = own.index < '2020-01-01'; av[old] = own['CJU_RNMVD'][old]*AVMW
    y = own.index.year; own = own[y != 2022]; av = av[own.index]; whole = own.sum(axis=1)
    a = pd.DataFrame({s: own[[k for k in OWN if OWN[k] == s]].sum(axis=1) for s in ('RN', 'CE', 'RS')}); a['RN'] -= av; a['own'] = a.RN+a.CE+a.RS; a['whole'] = whole; a['q'] = a.index.to_period('Q').astype(str)
    rows = []
    for q, x in a.groupby('q'):
        P = pd.Period(q); end = P.end_time.normalize(); n = (end-P.start_time).days+1; r = {'quarter': q, 'days': len(x), **{k: x[k].sum()/1000 for k in ('own', 'RN', 'CE', 'RS', 'whole')}}
        for cut in (3, 10): r[f'less{cut}'] = x.own[x.index <= end-pd.Timedelta(days=cut)].sum()/1000*n/(n-cut)
        z = x[x.index.month != end.month]; r['two'] = z.own.sum()/1000*n/len(z); rows.append(r)
    pd.DataFrame(rows).round(3).to_csv(H/'counted.csv', index=False); print('days per quarter', {r['quarter']: r['days'] for r in rows})
    s = pd.concat(st); s['q'] = s.day.dt.to_period('Q').astype(str); s = s.groupby(['q', 'id_estado']).v.sum().unstack().fillna(0)/1000
    c = pd.read_csv(H/'data/plants.csv', sep=None, engine='python'); c = c[c.ceg.astype(str).str.startswith('EOL')]; a0, z0 = pd.to_datetime(c.dat_entradaoperacao), pd.to_datetime(c.dat_desativacao).fillna(pd.Timestamp('2100-01-01'))
    out = []
    for q in s.index:
        P = pd.Period(q); D = pd.date_range(P.start_time, P.end_time.normalize(), freq='15D'); r = {'quarter': q}
        mw = {e: sum(c.val_potenciaefetiva[(a0 <= d) & (z0 > d) & (c.id_estado == e)].sum() for d in D)/len(D) for e in set(c.id_estado)}
        for nm, L in (('RN', ['RN']), ('CE', ['CE']), ('RS', ['RS']), ('NE', NE), ('BR', list(s.columns))): r['W_'+nm] = sum(s.loc[q].get(e, 0) for e in L); r['M_'+nm] = sum(mw.get(e, 0) for e in L)
        out.append(r)
    pd.DataFrame(out).round(2).to_csv(H/'state.csv', index=False); print('state table rows', len(out))


if __name__ == '__main__': main()
