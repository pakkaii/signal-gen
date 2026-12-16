import sys; sys.stdout.reconfigure(encoding="utf-8")
import json,re,html,sys,pathlib
D=pathlib.Path('data')

t=html.unescape(re.sub(r'<[^>]+>','|',(D/'ryanair/traffic_20261216.html').read_text(encoding='utf-8')));t=re.sub(r'[|\s]*\|[|\s]*','|',t); i=t.find('FY27'); print(t[max(0,i-100):i+700])
import glob
for f in sorted(glob.glob('data/investegate/wizz_*.html')):
    h=open(f,encoding='utf-8',errors='replace').read(); t=html.unescape(re.sub(r'<[^>]+>','|',re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S))); t=re.sub(r'[|\s]*\|[|\s]*',' | ',t)
    d=re.search(r'Wizz Air Holdings PLC \| (\d{1,2} \w+ 20\d\d) \|',t,flags=re.I); c=re.search(r'Capacity \(seats\)\*{0,2} \| ([\d,]+) \| ([\d,]+) \|',t); p=re.search(r'Passengers\*{0,2} \| ([\d,]+) \| ([\d,]+) \|',t)
    print(f[22:],d and d[1],c and c.groups(),p and p.groups())
    if not c: j=t.find('Capacity'); print('   ',t[j-50:j+250])
