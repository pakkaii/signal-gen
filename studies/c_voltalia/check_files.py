"""First check of the hourly plant file: hours present per quarter for the clusters that hold Voltalia's farms, and rows per quarter for the state totals. No output is printed."""
import glob, pathlib, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
R = pathlib.Path(__file__).resolve().parents[1]/'c_eneva/data/ons'
ID = ['CJU_RNCAD', 'CJU_RNCNB', 'CJU_RNAMZ', 'CJU_RN4EMSD', 'CJU_RNFIG', 'CJU_BACAN', 'CJU_RNSDMC', 'CJU_RNSDMX', 'RNSSM1', 'RNSSM2', 'CJU_RNSDMA', 'CJU_RNSM2A', 'CJU_RN5ESMA']
out, days, typ = [], [], []
for p in sorted(glob.glob(str(R/'*.parquet'))):
    if int(pathlib.Path(p).name[:4]) not in (2018, 2019, 2023, 2024, 2025, 2026): continue
    d = pd.read_parquet(p, columns=['din_instante', 'id_estado', 'nom_tipousina', 'nom_usina', 'id_ons', 'val_geracao']); d['v'] = pd.to_numeric(d.val_geracao, errors='coerce')
    d['q'] = d.din_instante.dt.to_period('Q'); e = d[d.id_ons.isin(ID)]
    out.append(e.groupby(['q', 'id_ons']).agg(n=('v', 'count'), nan=('v', lambda s: int(s.isna().sum())), dup=('din_instante', lambda s: int(s.duplicated().sum()))).reset_index())
    typ.append(d[d.id_estado == 'RN'].groupby(['q', 'nom_tipousina']).agg(rows=('v', 'size'), nan=('v', lambda s: int(s.isna().sum())), inst=('din_instante', 'nunique')).reset_index())
a = pd.concat(out).groupby(['q', 'id_ons']).sum().reset_index(); pd.set_option('display.width', 250); pd.set_option('display.max_rows', 500)
print('hours'); print(a.pivot(index='q', columns='id_ons', values='n').to_string()); print('empty or double', a[(a.nan > 0) | (a.dup > 0)].to_string())
t = pd.concat(typ).groupby(['q', 'nom_tipousina']).sum().reset_index(); print(t.pivot(index='q', columns='nom_tipousina', values='inst').to_string()); print(t.nan.sum())
