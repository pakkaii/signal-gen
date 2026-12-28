"""Checks saver.py against made-up answers, in a temporary folder. No request leaves the computer.   python test_saver.py"""
import sys, pathlib, tempfile, json, datetime as dt, gzip, os, io, contextlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
asked = []; answer = {}
def fake(url, **k): asked.append(url); a = answer.get(url, answer.get('*')); a = a(url) if callable(a) else a; return a
net.fetch = fake
import saver, sources
T = pathlib.Path(tempfile.mkdtemp()); saver.H = T; saver.D = T/'data'; clock = [dt.datetime(2026, 12, 18, 12, 21, tzinfo=dt.timezone.utc)]; saver.now = lambda: clock[0]
G = (200, {}, b'{"ok": 1}'); ok = sources.js(lambda x: x.get('ok')); n = [0]
def fresh(**src): global T; T = pathlib.Path(tempfile.mkdtemp()); saver.H = T; saver.D = T/'data'; saver.SOURCES.clear(); saver.SOURCES.update(src); answer.clear(); answer['*'] = G
def go(*a, days=0):
    clock[0] += dt.timedelta(days=days); sys.argv = ['saver.py', *a]; asked.clear(); o = io.StringIO()
    with contextlib.redirect_stdout(o): saver.main()
    return o.getvalue()
def check(what, good): n[0] += not good; print('ok  ' if good else 'FAIL', what)
src = lambda k, host='a.test', every=1, **x: dict(every=every, check=ok, urls=lambda: [(f'i{i}', f'https://{host}/{i}') for i in range(k)], **x)

for code in (401, 403, 429):
    fresh(one=src(3), two=src(3), other=src(2, 'b.test')); answer['*'] = lambda u: (code, {}, b'') if 'a.test' in u else G; o = go()
    check(f'{code}: one request to the site, other sites still asked', sum('a.test' in u for u in asked) == 1 and sum('b.test' in u for u in asked) == 2)
    go(); check(f'{code}: not asked again the same day', not asked)
go(days=1); go(days=1); check('third day of refusals: asked once, then off', sum('a.test' in u for u in asked) == 1); o = go(days=1); check('switched off after three days', not any('a.test' in u for u in asked) and 'SWITCHED OFF' in o)
fresh(a=src(1)); answer['*'] = (200, {}, b'<html>please solve this CAPTCHA</html>'); go(); go(); check('robot-check page counts as a refusal', saver.S['_sites']['a.test']['count'] == 1 and not asked)
fresh(a=src(1, ext='csv') | dict(check=sources.text('a'))); answer['*'] = (200, {}, b'<html>log in, a,b,c</html>'); o = go(); check('login page is not saved as data', 'PROBLEM' in o and not list((T/'data').glob('a/*')))
fresh(a=src(20, every=7, many=True)); answer['https://a.test/4'] = (404, {}, b''); go(); check('one bad item does not stop the rest', len(asked) == 20)
go(days=1); check('next day only the bad item is asked', asked == ['https://a.test/4']); go(days=1); o = go(days=1); check('after three days it is set aside', not asked and 'set aside 1' in o and 'PROBLEM' not in o)
go(days=4); check('next week the whole round runs again', len(asked) == 19)
fresh(a=src(20, many=True)); [answer.__setitem__(f'https://a.test/{i}', (200, {}, b'{}')) for i in (0, 1, 2)]; o = go(); check('three wrong in a row: stops, says how many were not asked', len(asked) == 3 and 'not asked 17' in o); go(); check('same day again: goes on with the rest', len(asked) == 17)
fresh(a=src(5)); answer['*'] = ('ERR timed out', {}, b''); o = go(); check('time-out: stops after three, problem reported', len(asked) == 3 and 'PROBLEM' in o); answer['*'] = G; o = go(); check('time-out: second run the same day works', len(asked) == 5 and 'PROBLEM' not in o)
def boom(u):
    if u.endswith('/7'): raise KeyboardInterrupt
    return G
fresh(a=src(20)); answer['*'] = boom
try: go()
except KeyboardInterrupt: pass
answer['*'] = G; go(); check('a killed run carries on where it stopped', len(asked) == 13)
(T/'data/state.json').write_text('{"a": {"ha'); o = go(); check('cut-off state file: warned, earlier copy used', 'WARNING' in o and 'a ' in o); go(); check('and later runs work', True)
fresh(a=src(2), b=src(2, 'b.test')); go(); go(); check('second run the same day asks nothing', not asked); o = go(days=1); check('unchanged answers are not saved again', 'unchanged 2' in o and len(list((T/'data/a').iterdir())) == 2)
fresh(a=dict(every=1, check=ok, urls=lambda: 1/0), b=src(1, 'b.test')); o = go(); check('a broken source does not stop the others', len(asked) == 1 and 'PROBLEM' in o)
fresh(a=src(2)); (T/'data').mkdir(); (T/'data/saver_log.csv').mkdir(); o = go(); check('locked log: second log file used', (T/'data/saver_log_while_locked.csv').exists() and 'PROBLEM' not in o)
fresh(a=src(1)); (T/'data').mkdir(); (T/'data/running.lock').write_text('999999')
try: go(); check('a second run stops', False)
except SystemExit: check('a second run stops and leaves the lock', (T/'data/running.lock').exists() and not asked)
os.utime(T/'data/running.lock', (1, 1)); go(); check('a dead lock is taken over and removed', len(asked) == 1 and not (T/'data/running.lock').exists())
fresh(a=src(3)); answer['*'] = lambda u: ((T/'data/running.lock').write_text('5'), G)[1]
try: go(); check('a run that lost its lock stops', False)
except SystemExit: check('a run that lost its lock stops and leaves the other lock', len(asked) == 1 and (T/'data/running.lock').exists())
# ---- the real sources' own rules
sources.D = T/'data'; sources.today = lambda: dt.date(2027, 1, 18); page = b'<a href="/sites/files/LNG-Exports-and-Re-Exports-Details.xlsx">'; net.fetch = lambda u, head=False: (200, {'Last-Modified': 'Fri, 15 Jan 2027 10:00:00 GMT'}, b'' if u.endswith('2027') else page)
check('LNG: empty 2027 page falls back to 2026', [x for x, _ in sources.lng_workbook()] == ['LNG-Exports-and-Re-Exports-Details-xlsx_written20270115'])
feed = json.dumps([{'FilePath': 'https://s21.q4cdn.com/736796105/files/doc_downloads/key-metrics/weekly/2026/12/CPKC-Weekly-Volumes-2026.xlsx'}]).encode(); lm = ['Mon, 21 Dec 2026 14:31:49 GMT']; net.fetch = lambda u, head=False: (200, {'Last-Modified': lm[0]} if head else {}, b'' if head else feed)
(T/'data/cpkc_volumes').mkdir(parents=True); (T/'data/cpkc_volumes/weekly_volumes_posted_2026-12-21_2026-12-22.xlsx').write_bytes(b'x'); check('CPKC: a week already saved is not asked again', not list(sources.cpkc_volumes()))
lm[0] = 'Mon, 28 Dec 2026 14:31:49 GMT'; check('CPKC: a new week at the same address is saved', [x for x, _ in sources.cpkc_volumes()] == ['weekly_volumes_posted_2026-12-28'])
check('Hong Kong: empty day is refused', sources.hk_check('cargo_departures_2026-12-01', b'[{"date":"2026-12-01","list":[]}]') != '')
R = H = pathlib.Path(__file__).resolve().parent/'data'
for k, s in __import__('importlib').reload(sources).SOURCES.items():          # files really saved so far must still pass the checks that apply to them
    if s.get('keep') : continue
    for p in sorted((R/k).glob('*'))[-3:]:
        if p.suffix in ('.gz', '.xlsx'): b = gzip.open(p).read() if p.suffix == '.gz' else p.read_bytes(); w = s['check'](b) or (s['check_item'](p.name.rsplit('_', 1)[0], b) if 'check_item' in s else ''); w and check(f'{k} {p.name}: {w}', False)
p = max((R/'eurocontrol_airlines_full').glob('*.xlsx'), default=None)
if p: sources.today = lambda: dt.date.fromisoformat(p.stem[-10:]); b = sources.airline_table(p.read_bytes()).decode().splitlines(); check(f'airline table: {len(b)-1} rows', len(b) > 1000)
print('\nall passed' if not n[0] else f'\n{n[0]} FAILED'); sys.exit(bool(n[0]))
