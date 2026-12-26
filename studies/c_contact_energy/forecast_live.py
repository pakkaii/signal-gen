"""Live forecast of Contact Energy's operating profit (EBITDAF) for July to December 2026, from its own December report. Frozen form: score.py.

  python forecast_live.py --check              rebuilds the scored test and one saved report; must say "0 differ"
  python forecast_live.py 2027H1               asks Contact's report list once, downloads the December report if it is there, saves the forecast, once
  python forecast_live.py 2026H1 --rehearse    dry run on last year's report; nothing is asked or saved

2027H1 = Contact's name for July to December 2026. NZ$ million. MAIN = sum of the table + (year-ago profit - year-ago sum), the tested form. RATIO = the same as a ratio.
GUIDANCE_SPLIT = the company's outlook for the year x last year's first-half share (the hardest rival). The monthly table stays in data/."""
import datetime as dt, html, os, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent; os.chdir(H); sys.path[:0] = [str(H), str(H.parent)]
import live_six as L, net, score as z
from extract import grab, text
KEYS = 'sales netback energy_cost contracted steam net_rev spot_sales acquired output unit_cost exposed gwap lwap'.split()
NAMES = dict(MAIN='MAIN', RATIO='S2_ratio', PLAIN_SUM='S3_plain_sum', GUIDANCE_SPLIT='r_g_share|avg_two_years', year_ago='r_year_ago', last_half='r_last_half', guidance_half='x_g_half')
z.G.append(dict(year='2027', printed='2026-08-10', low='', mid='1045', high='', norm_h1=''))      # full-year results presentation of 10 August 2026: "expected FY27 EBITDAF $1,045M"


def put(p, rep):
    """reads the two cumulative columns of a December report into the scorer's table; stops if they do not add up"""
    g = grab(rep, 'new')
    if rep >= '2025-12' and 'ppa' not in g: print('NOTE: no separate line for bought power (PPA); the gap in output is taken as bought power, as in the test')
    miss = [k for k in KEYS + ['mm', 'gas', 'c1', 'c2', 'c3', 'spot_p', 'cfd_s', 'th', 'ge', 'hy'] if k not in g]
    if miss: sys.exit(f'lines not found in the table: {miss}. Read the report by eye; nothing saved')
    bad = []
    for col, j in (('own', -2), ('year_ago', -1)):
        v = {k: x[1][j] for k, x in g.items()}; near = lambda a, b, t, w: None if abs(a - b) <= t else bad.append(f'{col} {w}: {a:.0f} v {b:.0f}')
        near(v['mm'] + v['gas'], v['sales'], 2, 'sales'); near(v['c1'] + v['c2'] + v['c3'], v['contracted'], 3, 'contracted'); near(v['spot_p'] + v['cfd_s'], v['exposed'], 3, 'exposed')
        v['acquired'] += v.get('ppa', 0); gap = v['output'] - v['spot_sales'] - v.get('direct', 0) - v['acquired']
        if abs(gap) > 3:
            if col == 'own' and 'ppa' not in g: v['acquired'] += gap
            else: bad.append(f'{col} output: gap {gap:.0f}')
        z.L[(p, '6', col)] = {**{k: v[k] for k in KEYS}, 'coe': '', 'own_gen': v['th'] + v['ge'] + v['hy'], 'form': 'new'}
    B = [l for l in text(rep) if re.search(r'Battery output\s+GWh', l)]
    if B:                                    # battery output is part of total output; check that it still is
        b = [abs(float(x.replace(',', ''))) if x != '-' else 0 for x in re.findall(r'[\d,]+|-(?=\s|$)', B[0].split('GWh')[-1])][-2:]; own = sum(g[k][1][-2] for k in ('th', 'ge', 'hy')); print('battery output, this half and a year ago, GWh:', b)
        if abs(own + b[0] - g['spot_sales'][1][-2] - (g['direct'][1][-2] if 'direct' in g else 0)) > 5: print('NOTE: plants + battery no longer add up to electricity sold: look at the footnotes and tell the owner')
    return bad


def out(p):
    f = z.forecasts(p); return {k: float(f[v]) for k, v in NAMES.items()}


a = sys.argv[1:]
if a == ['--check']:
    qs = [f'{y}H{h}' for y in range(2016, 2027) for h in (1, 2)]; F = {p: z.forecasts(p) for p in qs}; A = {p: z.actual(p) for p in qs}; qs = [p for p in qs if F[p] and A[p] and not 2020 <= z.ends(p) <= 2023]
    m = lambda k: 100 * sum(abs(F[p][k] / A[p][1] - 1) for p in qs) / len(qs); hard = NAMES['GUIDANCE_SPLIT']; o = F['2026H1']; bad = put('2026H1', '2025-12')
    L.compare(dict(halves=len(qs), MAIN=m('MAIN'), hardest=m(hard), won=sum(abs(F[p]['MAIN'] - A[p][1]) < abs(F[p][hard] - A[p][1]) for p in qs), report_read_again=z.forecasts('2026H1')['MAIN'], sums_that_fail=len(bad)),
              dict(halves=13, MAIN=1.48, hardest=6.90, won=11, report_read_again=o['MAIN'], sums_that_fail=0))
if a == ['2026H1', '--rehearse']: print('sums that fail:', put('2026H1', '2025-12') or 'none', '\nREHEARSAL:', {k: round(v, 1) for k, v in out('2026H1').items()}, 'reported', z.actual('2026H1')[1]); sys.exit()
if a != ['2027H1']: sys.exit(__doc__)
P = '2027H1'; L.guard(H, P, '2026-12-31', '2027-02-11', z.actual(P))
s, b = L.fetch(net, 'https://contact.co.nz/investor-centre/reports-and-results/operating-reports', H / f'data/live/list_{dt.date.today()}.html')
if s != 200: sys.exit(f'the list answered {s}; nothing saved, try tomorrow')
U = sorted({u for u in re.findall(r'[^"\s\\]*getContentAsset/[^"\s\\]*', html.unescape(b.decode('utf-8', 'replace'))) if re.search(r'december[-_ ]?2026[^/]*\.pdf', u, re.I)})
if not U: sys.exit("the December 2026 report is not on Contact's page yet; nothing saved")
if len(U) > 1: sys.exit(f"{len(U)} files could be the report: {[u.split('/')[-1] for u in U]}; nothing saved")
u = U[0] if U[0].startswith('http') else 'https://contact.co.nz' + U[0]
if not u.startswith('https://contact.co.nz/'): sys.exit('the report is on another site; nothing saved')
s, b = L.fetch(net, u, H / 'data/ops/2026-12.pdf', refresh=False)
if s != 200 or b[:4] != b'%PDF': (H / 'data/ops/2026-12.pdf').unlink(missing_ok=True); sys.exit(f'no usable report (answer {s}); nothing saved')
if not re.search(r'December 2026', '\n'.join(text('2026-12'))[:20000]): sys.exit('the file does not say December 2026; nothing saved')
bad = put(P, '2026-12')
if bad: sys.exit(f'the table does not add up: {bad}. Read it by eye; nothing saved')
old, new = z.L[('2026H1', '6', 'own')], z.L[(P, '6', 'year_ago')]; d = z.blocks(new)['S'] - z.blocks(old)['S']; print(f"last year's column gives NZ$ {d:+.1f}m against last year's own report")
if abs(d) > 25: print('NOTE: last year was restated by more than NZ$25m; tell the owner')
z.REP[P] = dict(half=P, saved=(dt.date.today() - dt.timedelta(4)).isoformat())
L.save(H, dict(period=P, months='Jul-Dec 2026', report=u.split('/')[-1].split('?')[0], **out(P)), 500, .7, 1.5)
