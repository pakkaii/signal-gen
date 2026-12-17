"""Daily saver. Run once a day; each source is asked only when it is due, so running it again is harmless.

  python saver.py            save whatever is due
  python saver.py --list     show every source, how often it is saved and when it last worked
  python saver.py --only ID  save one source now (still never asks a site that has refused today)

Files go to data/<source>/<item>_<UTC date>... (gzipped when text). data/saver_log.csv has one line per file or failure.
Nothing here signs in, uses a key or changes its name. A refusal (401, 403, 429, or a robot-check page) stops every request to that SITE for the
day, and after three days of refusals in a row the site is switched off until someone looks at it (its line under "_sites" in data/state.json).
Ends with exit code 1 if any source had a problem."""
import csv, datetime as dt, gzip, hashlib, json, os, pathlib, re, sys, time, traceback, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
H = pathlib.Path(__file__).resolve().parent; D = H/'data'; UTC = dt.timezone.utc; STALE = 1800
now = lambda: dt.datetime.now(UTC)
day = lambda: now().date().isoformat()
age = lambda d: (now().date()-dt.date.fromisoformat(d)).days
S = {}                                  # everything remembered between runs; _sites holds the refusals
class Refused(Exception): pass

# ---- one gate for every request, including the ones made inside sources.py
raw_fetch = net.fetch
ROBOT = re.compile(rb'(?i)captcha|are you a robot|verify you are (a )?human|access denied|cf-challenge|just a moment\.\.\.')
def fetch(url, **k):
    host = urllib.parse.urlsplit(url).netloc.lower(); r = S.setdefault('_sites', {}).setdefault(host, {})
    if r.get('off'): raise Refused(f'{host} is SWITCHED OFF after three days of refusals')
    if r.get('day') == day(): raise Refused(f'{host} refused earlier today, not asked again')
    s, h, b = raw_fetch(url, **k); page = b[:20000].lstrip(b'\xef\xbb\xbf \r\n\t')
    if s in (401, 403, 429) or (s == 200 and page[:1] == b'<' and len(b) < 60000 and ROBOT.search(page)):
        r['count'] = r.get('count', 0)+1; r['day'] = day(); r['off'] = r['count'] >= 3; write_state()
        raise Refused(f'{host} refused the request (status {s})')
    if s == 200: r['count'] = 0
    return s, h, b
net.fetch = fetch
from sources import SOURCES             # the list itself

def write_state():
    p = D/'state.json'; t = p.with_suffix('.new'); t.write_text(json.dumps(S, indent=1)); os.replace(t, p)

def read_state():
    S.clear(); p = D/'state.json'; prev = D/'state_before_last_run.json'
    for q in (p, prev):
        if not q.exists(): continue
        try: S.update(json.loads(q.read_text()))
        except ValueError: os.replace(q, D/f"{q.stem}_unreadable_{now():%Y%m%dT%H%M%S}.json"); print(f'WARNING {q.name} could not be read and was set aside'); continue
        if q == p and '--list' not in sys.argv: prev.write_text(p.read_text())
        return

HEAD = ['utc_time', 'source', 'item', 'status', 'bytes_received', 'last_modified', 'saved_as', 'note']
def log(row):
    for p in (D/'saver_log.csv', D/'saver_log_while_locked.csv'):       # the second one is used while the first is open in Excel
        try:
            new = not p.exists()
            with open(p, 'a', newline='', encoding='utf-8') as f:
                w = csv.writer(f); new and w.writerow(HEAD); w.writerow(row)
            return
        except OSError: continue
    print('WARNING neither log file could be written')

# ---- only one run at a time: the lock is renewed at every item, so an old one means its run is dead or asleep
def take_lock():
    p = D/'running.lock'
    if p.exists() and time.time()-p.stat().st_mtime > STALE: p.unlink(missing_ok=True)
    try: fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd)
    except FileExistsError: sys.exit('another save is running; try again later')
def mine():
    try: return (D/'running.lock').read_text() == str(os.getpid())
    except OSError: return False
def renew():
    if not mine(): sys.exit('another save took over while this one was asleep; stopping')
    os.utime(D/'running.lock')

def one(sid, src, st, name, url):
    """Ask for one item. Returns (kind, note, path): kind is saved, same, failed, or wrong (it answered, but not with the right thing)."""
    s, h, b, size, path = '', {}, b'', 0, ''
    try:
        s, h, b = net.fetch(url); size = len(b)
        if s != 200: kind, note = ('wrong' if s in (404, 410) else 'failed'), f'status {s}'
        else:
            if src.get('ext', 'json') in ('json', 'csv') and b[:200].lstrip(b'\xef\xbb\xbf \r\n\t')[:1] == b'<': note = 'a web page came back instead of data'
            else: note = src['check'](b) or (src['check_item'](name, b) if 'check_item' in src else '')
            kind = 'wrong' if note else ''
            if not note and src.get('keep'): b = src['keep'](b)
    except Refused: raise
    except Exception as e: kind, note = ('wrong' if s == 200 else 'failed'), f'{type(e).__name__}: {str(e)[:90]}'
    if not kind:
        g = hashlib.sha256(b).hexdigest(); old = st.setdefault('hash', {})
        if old.get(name) == g: kind, note = 'same', 'same as last time'
        else:
            ext = src.get('ext', 'json'); z = ext not in ('xlsx', 'zip'); p = D/sid/f"{name}_{day()}.{ext}{'.gz' if z else ''}"; p.parent.mkdir(parents=True, exist_ok=True)
            t = p.with_name(p.name+'.part'); t.write_bytes(gzip.compress(b, mtime=0) if z else b); os.replace(t, p); old[name] = g; kind, path = 'saved', p.relative_to(H).as_posix()
    log([now().isoformat(timespec='seconds'), sid, name, s, size, next((v for k, v in h.items() if k.lower() == 'last-modified'), ''), path, note]); return kind, note, path

def save(sid, src, st):
    """One round of a source. A round that is cut short or has failures is taken up again the next day, asking only for what is missing."""
    n = dict(saved=0, same=0, failed=0, wrong=0); done = st.setdefault('done', {}); miss = st.setdefault('wrong', {}); first = ''; row = left = aside = 0
    try: items = list(src['urls']())
    except Refused as e: return n, 0, 0, str(e)
    except Exception as e: log([now().isoformat(timespec='seconds'), sid, 'address', '', 0, '', '', str(e)[:120]]); return n, 0, 0, f'address: {e}'
    for i, (name, url) in enumerate(items):
        if done.get(name, '') >= st['round']: continue
        m = miss.get(name, {})
        if src.get('many') and m.get('days', 0) >= 3 and age(m['last']) < 30: aside += 1; continue      # wrong answer on three days: looked at again after a month
        if m.get('last') == day() and '--only' not in sys.argv: left += 1; first = first or f'{name}: wrong answer earlier today'; continue
        renew()
        try: kind, note, path = one(sid, src, st, name, url)
        except Refused as e: first = str(e); left += len([x for x, _ in items[i:] if done.get(x, '') < st['round']]); log([now().isoformat(timespec='seconds'), sid, name, 'refused', 0, '', '', str(e)]); break
        n[kind] += 1
        if kind in ('saved', 'same'): done[name] = day(); miss.pop(name, None); row = 0
        else:
            first = first or f'{name}: {note}'; row += 1
            if kind == 'wrong': miss[name] = dict(days=m.get('days', 0)+1, last=day())
        write_state()
        if row >= 3: left += len([x for x, _ in items[i+1:] if done.get(x, '') < st['round']]); break
    st['done'] = {k: v for k, v in done.items() if age(v) < 120}
    return n, left, aside, first

def run():
    only = sys.argv[sys.argv.index('--only')+1] if '--only' in sys.argv else None; bad = 0
    if only and only not in SOURCES: sys.exit('no such source: '+only)
    for p in D.rglob('*.part'): p.unlink(missing_ok=True)
    for sid, src in SOURCES.items():
        if only and sid != only: continue
        st = S.setdefault(sid, {}); st.setdefault('round', st.get('last_ok') or day()); whole = st.get('last_ok', '') >= st['round']
        if only or age(st['round']) >= src['every']: st['round'] = day()
        elif whole: print(f'{sid:24} not due'); continue
        if src.get('only_if') and not only and not src['only_if'](now().date()): print(f'{sid:24} not due'); continue
        if only: st['done'] = {}
        try: n, left, aside, err = save(sid, src, st)
        except Exception as e: n, left, aside, err = dict(saved=0, same=0, failed=0, wrong=0), 0, 0, f'{type(e).__name__}: {str(e)[:120]}'; traceback.print_exc()
        st.pop('refused', 0); st.pop('refused_day', 0); st['last_error'] = f'{day()}: {err}' if err else ''; bad += bool(err)
        if not err: st['last_ok'] = day()
        try: write_state()
        except OSError as e: print('WARNING the state could not be written:', e)
        print(f"{sid:24} saved {n['saved']}, unchanged {n['same']}, failed {n['failed']+n['wrong']}, not asked {left}"+(f', set aside {aside}' if aside else '')+(f' | PROBLEM {err}' if err else ''), flush=True)
    size = sum(p.stat().st_size for p in D.rglob('*') if p.is_file())/1e6; print(f'done; {bad} source(s) with a problem; folder is {size:.0f} MB'); return bad

def main():
    D.mkdir(exist_ok=True); net.LOG = D/'requests_log.csv'; net.DATA = D
    if '--list' in sys.argv:
        read_state()
        for k, v in SOURCES.items(): st = S.get(k, {}); print(f"{k:24} every {v['every']} day(s) | last complete {st.get('last_ok', 'never')} | {st.get('last_error', '')}")
        for k, r in S.get('_sites', {}).items():
            if r.get('count'): print(f"{k:40} refused on {r['count']} day(s) in a row, last {r['day']}{' | SWITCHED OFF' if r.get('off') else ''}")
        return 0
    take_lock()
    try: read_state(); return run()
    finally:
        if mine(): (D/'running.lock').unlink(missing_ok=True)
if __name__ == '__main__': sys.exit(1 if main() else 0)
