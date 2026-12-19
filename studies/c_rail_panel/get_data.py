"""Downloads (1) quarterly revenue facts from SEC XBRL (data.sec.gov companyconcept) for UP, CSX and NS, and (2) each railroad's own
weekly EP 724 files on stb.gov from October 2014 to early April 2017, the weeks before the consolidated file begins.
The consolidated EP 724 file (through 16 Dec 2026) and EIA monthly diesel prices are copies saved by the idea scout on 18 Dec 2026.
One request at a time per host, 7 s apart; a plain User-Agent with no contact details."""
import sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
for name, cik in [('UP', '0000100885'), ('CSX', '0000277948'), ('NS', '0000702165')]:
    for concept in ('Revenues', 'RevenueFromContractWithCustomerExcludingAssessedTax'):
        s, h, b = net.fetch(f'https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/us-gaap/{concept}.json', D/'sec'/f'{name}_{concept}.json')
        print('sec', name, concept, s, len(b), flush=True)
        if s in (401, 403, 429): sys.exit('refused')
t = (pathlib.Path(__file__).resolve().parent.parent/'idea_scout'/'data'/'notes'/'transport_infra_stb_rsd.html').read_text(encoding='utf-8', errors='replace')
L = sorted(set(re.findall(r'href="(https://www\.stb\.gov/wp-content/uploads/files/rsir/(?:UP|CSX|NS)/(?:up|csx|ns)_data_(\d{4}-\d\d-\d\d)\.xlsx?)"', t)))
L = [(u, d) for u, d in L if d <= '2017-04-05']
print(len(L), 'weekly files', flush=True)
for u, d in L:
    p = D/'weekly'/u.rsplit('/', 1)[1]; p.parent.mkdir(parents=True, exist_ok=True)
    s, h, b = net.fetch(u, p); print('stb', p.name, s, len(b), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
print('done')
