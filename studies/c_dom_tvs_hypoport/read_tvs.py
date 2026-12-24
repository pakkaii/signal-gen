"""Reads TVS Motor's monthly releases. Writes data/tvs_rows.csv; prints what could not be read."""
import re, html, pathlib, pandas as pd
D = pathlib.Path('data/tvs'); MON = 'january february march april may june july august september october november december'.split()
def text(p):
    t = open(p, encoding='utf-8', errors='replace').read(); t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S); t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); t = re.sub(r'\s+', ' ', t.replace('\xa0', ' '))
    i = t.find('Home Media Press Release'); t = t[i + 25:] if i >= 0 else t; j = min([x for x in (t.find('About TVS Motor Company TVS'), t.find('--> -->')) if x > 0] or [len(t)]); return t[:j].strip()
def date(t):
    m = re.search(r'(\d{1,2})\s*,?\s*([A-Z][a-z]{2})[a-z]*\s*,?\s*(20\d\d)', t[:120]); return pd.Timestamp(f'{m[1]} {m[2]} {m[3]}') if m else pd.NaT
NUM = re.compile(r'(?<![\d.,])(\d{1,3}(?:,\d{2,3})+|\d{4,6})(?![\d%]|\.\d)')
def nums(s): return [n for n in (int(x.replace(',', '')) for x in NUM.findall(s)) if not 2003 <= n <= 2027]
def headline(t):
    """The month's grand total: the first two-count sentence before the two-wheeler section that is not about a quarter or year."""
    for s in re.split(r'(?<=\d{4})\s*\.?\s+(?=[A-Z])|\.\s+(?=[A-Z])', t):
        n = nums(s)
        if len(n) >= 2 and not re.search(r'quarter|\bQ[1-4]|financial year|\bFY|nine months', s, re.I): return (n[-1], n[-2]) if re.search(r'from\s+(?:the\s+)?[\d,]{4,}', s) else (n[0], n[1])
def read(t):
    """Every sentence with two unit counts, filed by its subject; identities are checked afterwards."""
    t = re.sub(r'(units|\d{4}|\d%)\s*\.+\s+(?=[A-Z])', r'\1 ¦ ', t); t = re.sub(r'\s(?=(?:Two[- ]Wheelers?|Three[- ]Wheelers?|Electric Vehicles?|International Business|Exports|EV) (?:Total|Three|Two|The|EV|TVS|Domestic|During))', ' ¦ ', t)
    r, sec = {}, ''
    for s in t.split('¦'):
        s = s.strip(); l = s.lower()
        if re.match(r'(international business|exports)\b', l): sec = 'exp'
        elif re.match(r'(two[- ]wheelers? (total|two|domestic|during|the)|three[- ]wheelers?|electric vehicles?|domestic|motorcycle|scooter|total two)\b', l): sec = ''
        n = nums(s)
        if not n: continue
        if re.search(r'quarter|\bq[1-4]|financial year|nine months|cumulative|fy ?\(?20|half year', l) and not re.search(r'\bin (?:the month of )?(?:' + '|'.join(MON) + ')', l): continue      # period totals, not the month
        v = (n[-1], n[-2]) if len(n) > 1 and re.search(r'from\s+(?:the\s+)?[\d,]{4,}', l) else (n[0], n[1] if len(n) > 1 else None)
        h = re.sub(r'(two|three)[- ]?wheeler', r'\1wheeler', re.split(r'\d{2,3},\d', l)[0]); h = re.sub(r'.*(?:lakh|million|k) units|.*20\d\d:|.*(?:update|performance)[^a-z]*(?=the|tvs)', '', h); h = re.sub(r'(?:global )?(?:leader|manufacturer|player)[^,]*segments?,?', '', h); h = re.sub(r'two(?:wheeler)?s?[- ]*(?:and|&) three', 'all', h); three = 'threewheeler' in h and 'twowheeler' not in h.split('threewheeler')[-1]
        if re.search(r'iqube|electric|\bevs?\b', h): k = 'ev'
        elif re.search(r'motorcycle', h) and 'twowheeler' not in h.split('motorcycle')[-1]: k = 'moto'
        elif 'moped' in h: k = 'moped'
        elif 'scooter' in h or 'scooty' in h: k = 'scoot'
        elif 'domestic' in h and not three: k = 'two_dom'
        elif re.search(r'monthly sales|tvs motor company', h) and not re.search(r'wheeler|export|international', h): k = 'total'
        elif re.search(r'export|international', h) or sec == 'exp' and not three: k = 'two_exp' if 'twowheeler' in h else 'three_exp' if three else 'exp'
        elif three: k = 'three'
        elif 'twowheeler' in h and re.search(r'total|sales', h) and 'total' not in r or 'total twowheeler' in h or h.startswith('twowheeler'): k = 'two'
        else: k = 'total'
        if k not in r or r[k][1] is None and v[1] is not None: r[k] = v
    return r
if __name__ == '__main__':
    rows = []
    for p in sorted(D.glob('*')):
        t = text(p); d = date(t)
        if pd.isna(d) or re.search(r'before tax|\bPBT\b|EBITDA|after tax|\bPAT\b', t): continue
        r = read(t); g = headline(t); r['total'] = r.get('total') or (g if g and g != r.get('two') else None) or (None, None); q = dict(file=p.name, date=d, month=str((d - pd.Timedelta(days=20)).to_period('M')))
        for k in ('total', 'two', 'two_dom', 'moto', 'scoot', 'ev', 'exp', 'two_exp', 'three'): q[k], q[k + '_py'] = r.get(k, (None, None))
        if q['two'] or q['total']: rows.append(q)
        else: print('no counts:', p.name[:90])
    R = pd.DataFrame(rows).sort_values('date').reset_index(drop=True)
    R = R.astype({c: float for c in R.columns if c not in ('file', 'date', 'month')}); N0 = {f: nums(text(D / f)) for f in R.file}
    for s in ('', '_py'):
        two, dom, exp, thr = (R[c + s].astype(float) for c in ('two', 'two_dom', 'two_exp', 'three'))
        ok = lambda t, a, b: (a + b - t).abs() <= 3
        # a part missing or misread is replaced by the difference of the two others, only if that number is itself printed in the release
        for a, b, c in (('two_dom', two, exp), ('two_exp', two, dom)):
            d = b - c; hit = [pd.notna(x) and int(x) in N0[f] for x, f in zip(d, R.file)]; bad = ~ok(two, dom, exp); R.loc[bad & pd.Series(hit), a + s] = d[bad & pd.Series(hit)]
            dom, exp = R['two_dom' + s].astype(float), R['two_exp' + s].astype(float)
        R['ok2' + s] = ok(two, dom, exp)
        R['ok3' + s] = pd.Series([pd.notna(a) and pd.notna(b) and any(abs(a + b - n) <= 3 for n in N0[f]) for a, b, f in zip(two, thr, R.file)], dtype=object)      # two + three is printed as the total
        for i in R.index[~R['ok3' + s].astype(bool)]:      # quarter-end releases may leave the month's three-wheelers out: total less two-wheelers
            c = [n for n in N0[R.file[i]] if pd.notna(two[i]) and 1.01 * two[i] < n < 1.15 * two[i]]; c = [n for n in dict.fromkeys(c) if n != R['two_py' if s == '' else 'two'][i]]
            if len(c) == 1: R.loc[i, 'three' + s] = c[0] - two[i]; R.loc[i, 'ok3' + s] = 'diff'
    R.to_csv('data/tvs_rows.csv', index=False); B = R[~(R.ok2 & R.ok3.astype(bool))]
    print(len(R), 'releases,', len(B), 'fail a sum check for the month itself;', (~(R.ok2_py & R.ok3_py.astype(bool))).sum(), 'for the year-ago month;', (R.ok3.astype(str) == 'diff').sum(), 'three-wheelers by difference')
    print(R[R.month.duplicated(keep=False)][['month', 'date', 'file']].to_string()); print(B[['file', 'month', 'two', 'two_dom', 'two_exp', 'three', 'ev', 'ok2', 'ok3']].to_string())
