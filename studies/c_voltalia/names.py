"""First check, names only: which wind and solar rows of ONS's hourly plant file (Rio Grande do Norte, Bahia) could hold Voltalia's farms, first and last day. No output is printed."""
import glob, pathlib, re, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
R = pathlib.Path(__file__).resolve().parents[1]/'c_eneva/data/ons'
P = re.compile(r'AREIA|CARCAR|TERRAL|MIGUEL DO GOST|CARNA|REDUTO|CRISTO|S[AÃ]O JO|CAI[CÇ]ARA|JUNCO|VAMCRUZ|VILA|SERRA DO MEL|SOLAR SERRA|CANUDOS|POTIGUAR|PAR[AÁ]|VENTOS DE|TOUROS|MOSSOR|A[CÇ]U|SM[GI]|LAGOA NOVA|JO[AÃ]O C', re.I)
out = []
for p in sorted(glob.glob(str(R/'*.parquet'))):
    if int(pathlib.Path(p).name[:4]) < 2017: continue
    d = pd.read_parquet(p)
    if not out: print(list(d.columns))
    d = d[d.id_estado.isin(['RN', 'BA']) & d.nom_tipousina.astype(str).str.contains('E[OÓ]L|FOTOV|SOL', case=False, regex=True)]
    out.append(d.groupby(['id_estado', 'nom_tipousina', 'nom_usina', 'id_ons', 'ceg'], dropna=False).din_instante.agg(['min', 'max']).reset_index())
a = pd.concat(out).groupby(['id_estado', 'nom_tipousina', 'nom_usina', 'id_ons', 'ceg'], dropna=False).agg(a=('min', 'min'), z=('max', 'max')).reset_index()
a['a'] = a.a.dt.date; a['z'] = a.z.dt.date
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 900); pd.set_option('display.max_colwidth', 60)
a = a[a.nom_usina.str.contains(P) | (a.id_estado == 'RN')]
print(a[a.id_estado == 'RN'].to_string(index=False)); print(a[a.nom_usina.str.contains('CANUD', case=False)].to_string(index=False))
