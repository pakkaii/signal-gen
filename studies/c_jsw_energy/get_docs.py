"""Saves each quarter's results slides and press release from jswenergy.in (10 s apart; stops at the first refusal).
Links on the company's file store (jswin.s3...) are skipped: its robots address answers 403."""
import re, sys, net
def cal(fy, q):                                         # fiscal page name -> calendar quarter (Apr-Jun = Q1)
    y = int(fy[:4]); return f'{y+(q == 4)}Q{q % 4+1}'
PG = [f'{y}-{(y+1) % 100:02d}-q{q}' for y in range(2017, 2027) for q in (1, 2, 3, 4)]
PG = ['2024-25-q1-2' if p == '2024-25-q2' else '2020-21-q1-2' if p == '2020-21-q2' else p for p in PG if p not in ('2019-20-q4', '2026-27-q3', '2026-27-q4')]
got = {'2018-19-q2': 'jsw_q2fy19.html'}
for p in PG:
    q = 2 if p.endswith('q1-2') else int(p[-1]); c = cal(p, q); f = net.DATA/'site'/got.get(p, p+'.html')
    s, h, b = net.fetch('https://www.jswenergy.in/quarterly-results/'+p, f)
    if s != 200: sys.exit(f'stopped {p} {s}')
    L = sorted(set(re.findall(r'href="([^"]*\.pdf)"', b.decode('utf8', 'replace'), re.I)))
    for kind, rx in (('pres', r'result.*presentation'), ('press', r'press.?release')):
        m = [l for l in L if re.search(rx, l.rsplit('/', 1)[1], re.I)]
        if not m: print(c, kind, 'NONE', L); continue
        if 'jswin.s3' in m[0]: print(c, kind, 'on the file store, skipped'); continue
        s, h, b = net.fetch(m[0], net.DATA/'docs'/f'{c}_{kind}.pdf'); print(c, kind, s, len(b), m[0].rsplit('/', 1)[1], '' if len(m) == 1 else m, flush=True)
        if s != 200: sys.exit('stopped')
print('done')
