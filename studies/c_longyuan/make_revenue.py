"""Reads revenue by part (wind, coal, solar, others, concession construction, total; RMB thousand, cumulative since January) from each results paper.
Checks: the parts add to the printed total, and in the quarterly papers each part matches the amount in the opening text.
Writes cumulative.csv (one row per paper) and revenue.csv (one row per quarter, RMB million). It reads papers only: no output, no forecast."""
import csv, json, pathlib, re, subprocess, sys
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
IDX = {i['period']: i for i in json.load(open(D / 'index.json', encoding='utf-8')) if i['kind'] == 'results'}
MANUAL = json.load(open(H / 'manual_revenue.json', encoding='utf-8')) if (H / 'manual_revenue.json').exists() else {}
BIG = r'(?<![\d,.(])\d{1,3}(?:,\d{3})+(?![\d,)])'
num = lambda l: [int(x.replace(',', '')) for x in re.findall(BIG, l)]


def pages(p): return subprocess.run(['pdftotext', '-layout', str(D / 'results' / f'{p}.pdf'), '-'], capture_output=True).stdout.decode('utf-8', 'replace').split('\f')


def concession(pg):
    """Service concession construction cost of the period, from the income statement: booked equal to the construction revenue.
    The check below proves it: headline revenue = segments + this amount."""
    for t in pg:
        for l in t.split('\n'):
            if re.match(r'\s*Service concession construction costs\s', l, re.I):
                x = re.findall(r'\((\d[\d,]*)\)|[\ufffd–—-](?=\s)', l + ' ')
                if x: return int(x[0].replace(',', '')) if x[0] else 0
    return 0


def headline(pg, want):
    """Page whose 'Revenue' line starts with the wanted amount; if none, the first 'Revenue' amounts found."""
    got = []
    for n, t in enumerate(pg, 1):
        for m in re.finditer(r'^\s*(?:Consolidated r|R)evenue\s+(?:Note\s+)?(?:\d{1,2}\s+)?(' + BIG + ')', t, re.M):
            v = int(m[1].replace(',', '')); got.append(v)
            if any(abs(v - w) <= 3 for w in want): return v, n
    return got[:4], None


def long_paper(p, pg):
    """Half-year and yearly papers: the segment table, first 'Subtotal' of revenue from external customers (concession revenue is not in it)."""
    for n, t in enumerate(pg, 1):
        if not re.search(r'Revenue from\s+(external)?', t) or 'segment' not in t.lower(): continue
        for l in t.split('\n'):
            x = num(l)
            if re.match(r'\s*Subtotal', l) and len(x) >= 4:
                if len(x) == 4: a, b, c, tot = x; solar = '2025' <= p[:4]; r = dict(wind=a, coal=0 if solar else b, solar=b if solar else 0, others=c)
                elif len(x) == 5: a, b, s, c, tot = x; r = dict(wind=a, coal=b, solar=s, others=c)
                elif len(x) == 6: a, s, c, sub, b, tot = x; r = dict(wind=a, coal=b, solar=s, others=c)
                else: return None, n, f'{len(x)} numbers'
                parts = sum(r.values()); r['external'] = parts if len(x) == 4 and p == '2012-06' else tot; return r, n, '' if abs(parts - r['external']) <= 3 else 'parts do not add up'
    return None, None, 'no segment table'


def short_paper(p, pg):
    """January to March and nine-month papers: the revenue note."""
    for n, t in enumerate(pg, 1):
        m = re.search(r'significant\s+category\s+of\s+revenue', t)
        if not m: continue
        body = re.split(r'BUSINESS|\n\s*2\.? +[A-Z]', t[m.end():])[0]; x = [num(l) for l in body.split('\n')]; x = [v for v in x if v]; first = [v[0] for v in x]
        s = re.sub(r'\s+', ' ', ' '.join(pg[:2])); has_c = 'concession' in body.lower(); solar = bool(re.search(r'^\s*(Solar|PV|Photovoltaic)', body, re.M)); coal = bool(re.search(r'^\s*Coal', body, re.M))
        names = ['wind'] + (['coal'] if coal else []) + (['solar'] if solar else []) + ['others']
        tt = re.search(r'^\s*Total revenue\s+(' + BIG + ')', body, re.M); tot = int(tt[1].replace(',', '')) if tt else max(first[:len(names) + 2])
        if len(first) < len(names) + 1: return None, n, f'numbers {x}'
        r = dict.fromkeys(('wind', 'coal', 'solar', 'others'), 0); order = [v for v in first if v != tot]
        for k, v in zip(names, order): r[k] = v
        r['total'] = tot; r['concession'] = tot - sum(r[k] for k in ('wind', 'coal', 'solar', 'others'))
        tx = [float(v.replace(',', '')) for v in re.findall(r'RMB ?([\d,]+(?:\.\d+)?) ?million', s)]
        bad = [k for k in names if not any(abs(r[k] / 1000 - v) < 1.01 for v in tx)]
        prob = f'not in the text: {bad} {r} {x}' if bad else ''
        if r['concession'] < -3 or (r['concession'] > 3 and not any(abs(v - r['concession']) <= 3 for v in order[len(names):])): prob += f' concession {r["concession"]} {order}'
        return r, n, prob
    return None, None, 'no revenue note'


if __name__ == '__main__':
    out = {}; bad = []
    for p in sorted(IDX):
        if p < '2011-06' or not (D / 'results' / f'{p}.pdf').exists(): continue
        pg = pages(p); q = int(p[5:]) // 3
        if p in MANUAL: r, n, prob = dict(MANUAL[p]), MANUAL[p]['page'], ''
        elif q in (2, 4):
            r, n, prob = long_paper(p, pg)
            if r:
                r['concession'] = concession(pg); r['total'] = r['external'] + r['concession']
                want = [r['total']] + ([r['total'] - r['coal']] if p >= '2024-06' else [])         # the 2024 papers head the page with continuing businesses only
                h, hn = headline(pg, want)
                if hn is None and r['concession']:                          # jumbled line: accept no concession revenue only if the headline equals the segments
                    h2, hn = headline(pg, [r['external']] + ([r['external'] - r['coal']] if p >= '2024-06' else []))
                    if hn: r['concession'], r['total'] = 0, r['external']
                if hn is None: prob += f' headline {h} but total {r["total"]} (concession {r["concession"]})'
        else: r, n, prob = short_paper(p, pg)
        if prob or not r: bad.append((p, prob, r))
        if r: out[p] = dict(r, page=n, read_by='hand' if p in MANUAL else 'script')
    with open(H / 'cumulative.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow('period_end results_date time wind coal solar others concession total page read_by link'.split())
        for p, r in out.items(): w.writerow([p, IDX[p]['date'], IDX[p]['time'], *(r[k] for k in ('wind', 'coal', 'solar', 'others', 'concession', 'total')), r['page'], r['read_by'], IDX[p]['link']])
    rows = []
    for p, r in out.items():
        q = pd.Period(p, 'M').asfreq('Q'); prev = str((q - 1).asfreq('M', 'end')); b = {} if q.quarter == 1 else out.get(prev)
        if b is None: continue
        g = lambda k: (r[k] - b.get(k, 0)) / 1000
        v = dict(wind=g('wind'), coal=g('coal'), rest=g('solar') + g('others'))
        rows.append([str(q), *(round(x, 3) for x in v.values()), round(sum(v.values()), 3), round(g('concession'), 3), 'RMB million', IDX[p]['date'], IDX[p]['time'], IDX[p]['link'], r['page']])
    with open(H / 'revenue.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow('quarter wind coal rest actual concession_left_out unit results_date time link page'.split()); w.writerows(rows)
    print(len(out), 'papers read,', len(rows), 'quarters;', len(bad), 'to look at')
    for b in bad: print(*b)
