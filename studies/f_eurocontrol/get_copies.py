"""Archived copies of Eurocontrol's daily files, for publication timing and revisions. One request each, 8 s apart."""
import urllib.request, time, pathlib, csv
B='https://www.eurocontrol.int/Economics/'
L={'Download/States.xlsx':'20240501152833 20250819191309 20260225105515 20260302122153 20260628153923 20260818204458 20260829045551 20261008220710 20261118065526',
 'tfc_ct_data.json':'20230714133822 20230929024534 20240129115147 20240210232319 20260310030627 20260312043731',
 'tfc_ao_data.json':'20260310031351 20260312044226','tfc_apt_data.json':'20260310031420 20260312044325',
 'Download/Airports.xlsx':'20240501153132'}
out=pathlib.Path('data/copies'); log=open('data/copies_log.csv','a',newline=''); w=csv.writer(log)
for f,ts in L.items():
    for t in ts.split():
        p=out/(t+'_'+f.split('/')[-1])
        if p.exists(): continue
        try:
            r=urllib.request.urlopen(urllib.request.Request(f'https://web.archive.org/web/{t}id_/{B}{f}',headers={'User-Agent':'research-script/1.0'}),timeout=90)
            b=r.read(); p.write_bytes(b); row=[p.name,r.status,r.geturl().split('/web/')[1][:14],r.headers.get('x-archive-orig-last-modified'),len(b)]
        except Exception as e: row=[p.name,'ERR',str(e)]
        w.writerow(row); log.flush(); print(row,flush=True); time.sleep(8)
