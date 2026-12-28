"""One table for every live forecast: ours, the benchmark, the reported figure, who was closer. Rules: RULES.md. Lines: registry.csv.

  python scoreboard.py                      rebuilds SCOREBOARD.md and scoreboard.csv from the saved forecasts and actuals.csv
  python scoreboard.py --due [YYYY-MM-DD]   lists lines whose results should be out by that day (default today) and are not recorded
  python scoreboard.py --add ID[,ID...] VALUE YYYY-MM-DD "source 1" "source 2"     records a reported figure (never overwrites), then rebuilds
  python scoreboard.py --void ID[,ID...] "reason"                                  records that the figure is no longer printed

Never changes a saved forecast. Makes no web requests."""
import csv, datetime as dt, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; S = H.parent; ACT = H / 'actuals.csv'; AC = ['id', 'actual', 'reported_on', 'source_1', 'source_2', 'recorded_on', 'void_reason']
read = lambda p: list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''))) if p.exists() else []
num = lambda x: float(x) if str(x).strip() not in ('', 'nan', 'None') else None


def saved(r):
    """The first saved row for the line's period, with the day it was saved (the later of local and UTC day), or None."""
    for pat in r['file'].split('|'):
        for f in sorted(S.glob(pat)):
            for x in read(f):
                if all(x.get(k) == v for k, v in (m.split('=') for m in r['match'].split(';'))):
                    t = next(x[c] for c in ('run_utc', 'saved_utc', 'saved_at', 'run_local', 'made_on') if x.get(c)); d = dt.datetime.fromisoformat(t)
                    if d.tzinfo: d = max(d.astimezone(), d, key=lambda z: z.date())
                    g = r['guidance']; g = num(x.get(g[1:], '')) if g.startswith('@') else num(g)
                    return dict(form=num(x[r['form_col']]), bench=num(x[r['bench_col']]), guid=g, on=d.date())
    return None


def sealed(r):
    """For a forecast whose numbers rest on private-use data: only its fingerprint and, after the results, who was closer are public. Returns (day saved, outcome row or None), or None."""
    F = S / r['file'].split('/')[0]; per = r['match'].split('=')[1]; k = [x for x in read(F / 'live_fingerprint.csv') if x['period'] == per]
    if not k: return None
    t = dt.datetime.fromisoformat(k[0]['sealed_utc']); return max(t.astimezone().date(), t.date()), next((x for x in read(F / 'live_outcome.csv') if x['period'] == per and x['line'] == r['form_col'] and x['against'] == r['bench_col']), None)


def score(r, a, today):
    s = saved(r); o = dict(r, forecast='', benchmark='', guidance_value='', saved_on='', reported='', reported_on='', our_miss_pct='', benchmark_miss_pct='', guidance_miss_pct='', result='')
    if s: o.update(forecast=s['form'], benchmark=s['bench'], guidance_value='' if s['guid'] is None else s['guid'], saved_on=s['on'].isoformat())
    if a and a['void_reason']: o['result'] = 'void'; return o
    if not s and (k := sealed(r)):
        on, w = k; o.update(saved_on=on.isoformat())
        if w: o.update(reported=float(w['reported_gwh']), reported_on=w['reported_on'], result=w['result'] if on.isoformat() < w['reported_on'] else 'too late, not counted')
        else: o['result'] = 'sealed, awaiting results' + (', overdue' if r['due'] < today else '')
        return o
    if not a: o['result'] = ('awaiting results' if s else 'not saved yet') + (', overdue' if r['due'] < today else ''); return o
    y = float(a['actual']); o.update(reported=y, reported_on=a['reported_on'])
    if not s or s['form'] is None or s['bench'] is None: o['result'] = 'no forecast saved'; return o
    m = lambda v: abs(v / y - 1) * 100
    o.update(our_miss_pct=round(m(s['form']), 2), benchmark_miss_pct=round(m(s['bench']), 2), guidance_miss_pct='' if s['guid'] is None else round(m(s['guid']), 2))
    if s['on'].isoformat() >= a['reported_on']: o['result'] = 'too late, not counted'; return o
    o['result'] = 'won' if all(m(s['form']) < m(v) for v in (s['bench'], s['guid']) if v is not None) else 'lost'; return o


def luck(w, n): return sum(math.comb(n, i) for i in range(w, n + 1)) / 2 ** n


def build(today):
    A = {a['id']: a for a in read(ACT)}; O = [score(r, A.get(r['id']), today) for r in read(H / 'registry.csv')]
    with open(H / 'scoreboard.csv', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, list(O[0])); w.writeheader(); w.writerows(O)
    M = [o for o in O if o['role'] == 'main']; W = sum(o['result'] == 'won' for o in M); N = W + sum(o['result'] == 'lost' for o in M); left = sum(o['result'].startswith(('await', 'sealed', 'not saved')) for o in M)
    n = lambda v: '' if v in ('', None) else f'{v:,.0f}' if abs(v) >= 1000 else f'{v:,.1f}' if abs(v) >= 100 else f'{v:,.2f}'
    p = lambda v: '' if v == '' else f'{v:.1f}%'
    def table(R):
        T = ['| Company | Figure | Period | Ours | To beat | Reported | Our miss | Its miss | Result | Results due |', '|---|---|---|---|---|---|---|---|---|---|']
        for o in R:
            g = o['guidance_value'] != ''; res = '**' + o['result'] + '**' if o['result'] in ('won', 'lost') else o['result']
            T.append(f"| {o['company']} | {o['figure']}, {o['unit']} | {o['period']} | {n(o['forecast'])} | {n(o['benchmark'])} ({o['bench_name']}){'; guidance ' + n(o['guidance_value']) if g else ''} | {n(o['reported'])} | {p(o['our_miss_pct'])} | {p(o['benchmark_miss_pct'])}{'; ' + p(o['guidance_miss_pct']) if g and o['guidance_miss_pct'] != '' else ''} | {res} | {o['reported_on'] or 'about ' + o['due']} |")
        return T
    state = 'No main forecast has been scored yet.' if not N else f'**{W} of {N} main forecasts won so far**, {left} still to come. Coin flips would do at least this well {luck(W, N) * 100:.0f}% of the time.'
    if N and not left: state += ' ' + ('**Joint test: passed.**' if W / N >= .7 and luck(W, N) <= .05 else '**Joint test: failed.**' if W / N < .5 else '**Joint test: inconclusive.**')
    T = ['# Live forecast scoreboard', '', f'Built {today} by `scoreboard.py`; do not edit by hand. How a win is counted: [RULES.md](RULES.md). These are forecasts of reported figures, not investment advice.', '', state, '',
         f'## Main forecasts ({len(M)})', '', 'These count toward the joint test and, over time, toward each verdict.', '', *table(M), '', '## Other forecasts', '', 'Second versions, studies recorded as skip, and early copies. They never move a verdict.', '', *table([o for o in O if o['role'] != 'main']), '',
         'Due dates come from a public events calendar or from last year\'s date, and are not confirmed. "Its miss" is the miss of the forecast to beat, followed by guidance where there is one.', '']
    if A: T += ['## Sources for the reported figures', '', *[f"- **{k}** ({a['reported_on'] or a['recorded_on']}): " + (f"void: {a['void_reason']}" if a['void_reason'] else f"{a['source_1']}; {a['source_2']}") for k, a in A.items()], '']
    (H / 'SCOREBOARD.md').write_text('\n'.join(T), encoding='utf-8', newline='\n'); print(state.replace('*', '')); return O


def record(ids, row):
    R = {r['id']: r for r in read(H / 'registry.csv')}; A = {a['id'] for a in read(ACT)}
    for i in ids:
        if i not in R: sys.exit(f'{i} is not in registry.csv; nothing recorded')
        if i in A: sys.exit(f'{i} is already recorded; not overwritten')
        s = saved(R[i])
        if row['actual'] and s and s['bench'] and not .4 < float(row['actual']) / s['bench'] < 2.5 and '--sure' not in sys.argv: sys.exit(f"{i}: {row['actual']} is far from the benchmark {s['bench']} ({R[i]['unit']}): check the unit and period, then add --sure; nothing recorded")
    new = not ACT.exists()
    with open(ACT, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, AC); new and w.writeheader()
        for i in ids: w.writerow(dict(row, id=i))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); v = [x for x in sys.argv[1:] if x != '--sure']; today = dt.date.today().isoformat(); base = dict.fromkeys(AC, '') | dict(recorded_on=today)
    if v[:1] == ['--due']:
        day = v[1] if len(v) > 1 else today; A = {a['id'] for a in read(ACT)}; D = [r for r in read(H / 'registry.csv') if r['due'] <= day and r['id'] not in A]
        for r in D: print(f"{r['id']} | {r['company']} | {r['figure']} | {r['unit']} | {r['period']} | due about {r['due']} ({r['due_basis']}) | {r['definition']} | forecast {'saved' if saved(r) else 'sealed' if sealed(r) else 'NOT saved'}")
        print(len(D), 'due,', len(read(H / 'registry.csv')) - len(A), 'not recorded in all'); sys.exit()
    if v[:1] == ['--add']:
        if len(v) != 6 or not v[4].strip() or not v[5].strip(): sys.exit('give ID VALUE DATE "source 1" "source 2"')
        x = float(v[2].replace(',', '')); d = dt.date.fromisoformat(v[3])
        if x <= 0 or d > dt.date.today(): sys.exit('the value must be positive and the date not in the future')
        record(v[1].split(','), base | dict(actual=repr(x), reported_on=d.isoformat(), source_1=v[4], source_2=v[5]))
    elif v[:1] == ['--void']:
        if len(v) != 3 or not v[2].strip(): sys.exit('give ID "reason"')
        record(v[1].split(','), base | dict(void_reason=v[2]))
    elif v: sys.exit(__doc__)
    build(today)
