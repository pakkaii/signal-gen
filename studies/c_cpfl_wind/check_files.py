"""First check of ONS's hourly plant file and farm file: names, identifiers and hours present per quarter for the rows that hold CPFL's farms. No output figure is printed."""
import glob, pathlib, sys, unicodedata, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; R = H.parent/'c_eneva/data/ons'; F = H.parent/'c_voltalia/data/farms'
n = lambda s: unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().upper()
P = 'ARACATI|ICARA|PRA.* ?FORMOSA|CHEIROSA|BLOCO SUL|CAMPO DOS VENTOS|MACACOS|MORRO DOS VENTOS|SANTA CLARA|GAMELEIRA|ATLANTICA|AVENTURA|PARACURU|FOZ DO|TAIBA|LAGOA DO MATO|CANOA|ROSA DOS|PEQUENAS|^EOL '
out, wt = [], []
for p in sorted(glob.glob(str(R/'*.parquet'))):
    y = pathlib.Path(p).name[:4]
    if y not in ('2018', '2019', '2023', '2024', '2025', '2026'): continue
    d = pd.read_parquet(p, columns=['din_instante', 'id_estado', 'nom_tipousina', 'nom_usina', 'id_ons', 'ceg', 'val_geracao']); d = d[d.nom_tipousina.map({k: n(k).startswith('EOL') for k in d.nom_tipousina.unique()})]
    d['v'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['q'] = d.din_instante.dt.to_period('Q'); u = {k: n(k) for k in d.nom_usina.unique()}; d['n'] = d.nom_usina.map(u)
    wt.append(d.groupby(['q', 'id_estado']).din_instante.nunique().reset_index()); d = d[d.n.str.contains(P)]
    out.append(d.groupby(['q', 'id_estado', 'n', 'id_ons', 'ceg'], dropna=False).agg(n_=('v', 'count'), size=('v', 'size'), inst=('din_instante', 'nunique')).reset_index())
a = pd.concat(out); a['id'] = a.id_estado+'|'+a.n+'|'+a.id_ons.astype(str)+'|'+a.ceg.astype(str)
a = a.groupby(['id', 'q']).sum(numeric_only=True).reset_index()
pd.set_option('display.width', 330); pd.set_option('display.max_columns', 50); pd.set_option('display.max_rows', 300); pd.set_option('display.max_colwidth', 70)
print(a.pivot(index='id', columns='q', values='n_').fillna(0).astype(int).to_string()); print('empty', int((a['size']-a.n_).sum()), 'double', int((a['size']-a.inst).sum())); print(a[(a['size'] != a.n_) | (a['size'] != a.inst)].to_string())
r = {}
for p in sorted(glob.glob(str(F/'wind_*.parquet'))):
    d = pd.read_parquet(p, columns=['id_ons', 'ceg', 'nom_usina', 'nom_conjuntousina', 'din_instante', 'val_geracaoverificada']); d = d[d.ceg.astype(str).str.contains('031887-6')]
    r[pathlib.Path(p).stem[5:]] = (len(d), int(pd.to_numeric(d.val_geracaoverificada, errors='coerce').notna().sum()), int(d.din_instante.nunique()), sorted(set(d.nom_conjuntousina)))
print('Aventura I, farm file:', r)
