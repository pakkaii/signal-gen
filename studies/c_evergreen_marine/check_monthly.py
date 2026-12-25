"""Checks the stand-in: reported quarterly revenue against the exchange's open monthly file (Open Government Data Licence, saved daily by studies/daily_sources)."""
import glob, gzip, json, csv, io
f = sorted(x for x in glob.glob('../daily_sources/data/taiwan_monthly_revenue/**/*', recursive=True) if x.lower().endswith(('.json', '.gz', '.csv', '.txt')))
print(len(f), f[-1]); b = open(f[-1], 'rb').read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; t = b.decode('utf-8-sig')
rows = json.loads(t) if t.lstrip()[0] in '[{' else list(csv.DictReader(io.StringIO(t)))
for r in rows:
    if r['公司代號'] in ('2603', '2609', '2615'): print({k: v for k, v in r.items()})
