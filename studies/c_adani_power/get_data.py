"""Downloads (1) the CEA daily generation report (dgr2) for every quarter end from March 2018, from npp.gov.in, and (2) Adani Power's
results releases and result presentations listed on its investor-downloads page. One request at a time per host, 7 s apart, generic name."""
import sys, re, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
D = net.DATA
ends = [dt.date(y, m, {3: 31, 6: 30, 9: 30, 12: 31}[m]) for y in range(2018, 2027) for m in (3, 6, 9, 12) if dt.date(y, m, 1) <= dt.date(2026, 9, 1)]
for e in ends:
    if any((D/'dgr').glob(f'dgr2_{e}*')): continue
    for back in (0, 1, 2):
        d = e-dt.timedelta(days=back); p = D/'dgr'/f'dgr2_{e}_from_{d}.xls'; p.parent.mkdir(exist_ok=True)
        s, h, b = net.fetch(f'https://npp.gov.in/public-reports/cea/daily/dgr/{d:%d-%m-%Y}/dgr2-{d}.xls', p)
        print('dgr', e, d, s, len(b), flush=True)
        if s == 200 and len(b) > 50000: break
        p.unlink(missing_ok=True)
        if s in (401, 403, 429): sys.exit('refused')
t = (D/'investor_downloads.html').read_text(encoding='utf-8', errors='replace')
L = sorted(set(l for l in re.findall(r'href="(/-/media/[^"]+\.pdf)"', t) if re.search(r'resultpressreleasedynamic|resultspresentationdynamic', l)))
for l in L:
    p = D/'releases'/l.rsplit('/', 1)[1]; p.parent.mkdir(exist_ok=True)
    if p.exists(): continue
    s, h, b = net.fetch('https://www.adanipower.com'+l, p); print('pdf', s, len(b), p.name, flush=True)
    if s in (401, 403, 429): sys.exit('refused')
print('done')
