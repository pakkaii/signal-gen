"""Downloads (1) ONS hourly generation by plant (parquet, CC-BY: Operador Nacional do Sistema Eletrico) for 2013 to Nov 2026, and
(2) Eneva's results releases (2013 on) and operational releases from its file list. One request at a time per host, 11 s apart for ONS.
Usage: get_data.py ons | eneva"""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
if sys.argv[1] == 'ons':
    B = 'https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/GERACAO_USINA-2_'
    names = [str(y) for y in range(2013, 2022)] + [f'{y}_{m:02d}' for y in range(2022, 2027) for m in range(1, 13) if (y, m) <= (2026, 11)]
    for n in names:
        p = D/'ons'/f'{n}.parquet'; p.parent.mkdir(exist_ok=True)
        s, h, b = net.fetch(B+n+'.parquet', p); print('ons', n, s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit('refused')
else:
    docs = json.load(open(D/'files_all_years.json', encoding='utf-8'))['data']['document_metas']
    want = [d for d in docs if (d['category_internal_name'] == 'central-release' and d['file_year'] >= 2013) or d['category_internal_name'] == 'release-operacional']
    for d in sorted(want, key=lambda d: (d['file_year'], d['file_quarter'] or 0)):
        kind = 'op' if d['category_internal_name'] == 'release-operacional' else 'res'
        p = D/'eneva'/f"{d['file_year']}Q{d['file_quarter']}_{kind}.pdf"; p.parent.mkdir(exist_ok=True)
        s, h, b = net.fetch(d['file_url'], p); print('eneva', p.name, s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit('refused')
print('done')
