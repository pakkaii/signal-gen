"""Downloads SEC submissions and company facts for screening candidates. Prints names, first and last periods and STOCK DAYS only; no margin is computed or shown."""
import json, sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
C = dict(HAYN=858655, USAP=931584, JVA=1007019, ACNT=95953, ZEUS=917470, FRD=39092, DLA=1101396, ERS=1019272, FARM=34563, KGJI=1089531, ELA=701719, HWCC=1356949, WIRE=850460, UFI=100726, RYI=1481582, CAS=18172)
for t, c in C.items():
    s, h, b = fetch(f'https://data.sec.gov/submissions/CIK{c:010d}.json', DATA / f'sec/{t}_sub.json')
    if s != 200: print(t, 'submissions', s, b[:100]); continue
    d = json.loads(b); print(t, d['name'], d.get('tickers'), 'FY end', d['fiscalYearEnd'], 'filings from', min(d['filings']['recent']['filingDate']), 'to', max(d['filings']['recent']['filingDate']), [x['name'] for x in d['filings']['files']], flush=True)
    s, h, b = fetch(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json', DATA / f'sec/{t}_facts.json')
    print('   facts', s, len(b), flush=True)
