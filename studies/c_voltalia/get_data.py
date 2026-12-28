"""Downloads ONS open data (dados.ons.org.br, CC BY, credit: Operador Nacional do Sistema Eletrico): wind and solar output by farm, one file a month.
Keeps only Rio Grande do Norte and Bahia rows and the columns needed; the raw file is deleted after that. Stops for good at the first refusal. Can be restarted.
Usage: get_data.py wind|solar FIRST LAST   (months as 2023_01)"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net, pandas as pd
K = {'wind': ('restricao_coff_eolica_detail_tm/RESTRICAO_COFF_EOLICA_DETAIL_', '2021_10'), 'solar': ('restricao_coff_fotovoltaica_detail_tm/RESTRICAO_COFF_FOTOVOLTAICA_DETAIL_', '2024_04')}
C = ['id_estado', 'nom_conjuntousina', 'nom_usina', 'id_ons', 'ceg', 'din_instante', 'val_geracaoreferencia', 'val_geracaoverificada', 'val_disponibilidade']
kind, a, z = sys.argv[1:4]
ms = [f'{y}_{m:02d}' for y in range(2021, 2027) for m in range(1, 13)]
for m in ms:
    if not max(a, K[kind][1]) <= m <= z: continue
    out = net.DATA/'farms'/f'{kind}_{m}.parquet'; out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists(): continue
    raw = net.DATA/'raw'/f'{kind}_{m}.parquet'
    s, h, b = net.fetch('https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/'+K[kind][0]+m+'.parquet', raw)
    print(kind, m, s, len(b), {k: v for k, v in h.items() if k.lower() == 'last-modified'}, flush=True)
    if s != 200: sys.exit('stopped: '+str(s))
    d = pd.read_parquet(raw); d = d[d.id_estado.isin(['RN', 'BA'])][C]; d.to_parquet(out); raw.unlink()
print('done')
