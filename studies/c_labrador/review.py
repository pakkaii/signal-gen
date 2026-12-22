"""Independent check of the Labrador Iron Ore Royalty test. Written from frozen_choices.json only; does not import score.py or trio_score.py.
Run: python -X utf8 studies/c_labrador/review.py     (reads the CSVs in extraction/, prints everything, writes nothing)"""
import csv, datetime as dt, re
from pathlib import Path

H = Path(__file__).resolve().parent
X = H / 'extraction'
D = dt.date.fromisoformat


def rows(name, key='quarter'):
    with open(X / name, encoding='utf-8') as f:
        return {r[key]: r for r in csv.DictReader(f)}


def shift(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 + n
    return f'{i // 4}Q{i % 4 + 1}'


def num(d, q, c):
    return float(d[q][c]) if q in d and d[q].get(c, '') not in ('', None) else None


LIF, RIO, VALE, FX = rows('lif_reported.csv'), rows('rio_ioc.csv'), rows('vale_prices.csv'), rows('fx_wb.csv')
SEEN = {'2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3'}
SIMPLE = ['last', 'yearago', 'growth', 'avg2y']


def build(wb=False, extra=(), tonnes=None):
    """One dict a quarter. extra: quarters scored although marked not scoreable. tonnes: {quarter: (pellets, concentrate)} override of Rio's."""
    out = []
    for q in sorted(RIO):
        if q not in LIF or (LIF[q]['scoreable'] != 'yes' and q not in extra):
            continue
        p1q = shift(q, -1)
        fd = D(RIO[q]['rio_date']) if wb else max(D(RIO[q]['rio_date']), D(VALE[q]['price_date']))

        def rev(k):  # only if public on the forecast date
            return float(LIF[k]['revenue_m']) if k in LIF and D(LIF[k]['results_date']) <= fd else None

        def before(d, c):
            v = num(d, q, c + '_prev')
            return v if v is not None else num(d, p1q, c)
        t = [num(RIO, q, 'pellets_kt'), num(RIO, q, 'concentrate_kt'), before(RIO, 'pellets_kt'), before(RIO, 'concentrate_kt')]
        if tonnes:
            t = [*tonnes.get(q, t[:2]), *tonnes.get(p1q, t[2:])]
        if wb:
            a, a1 = num(FX, q, 'wb_iron_ore'), num(FX, p1q, 'wb_iron_ore')
            pr = [a, a, a1, a1]
        else:
            pr = [num(VALE, q, 'pellet_usd'), num(VALE, q, 'fines_usd'), before(VALE, 'pellet_usd'), before(VALE, 'fines_usd')]
        if None in t + pr or rev(p1q) is None:
            continue
        fx = num(FX, q, 'usd_cad') / num(FX, p1q, 'usd_cad')
        v0 = t[2] * pr[2] + t[3] * pr[3]
        y, y5, y8, l1 = rev(shift(q, -4)), rev(shift(q, -5)), rev(shift(q, -8)), rev(p1q)
        l4 = [rev(shift(q, -k)) for k in (1, 2, 3, 4)]
        out.append(dict(q=q, y=float(LIF[q]['revenue_m']), lead=(D(LIF[q]['results_date']) - fd).days,
                        form=l1 * (t[0] * pr[0] + t[1] * pr[1]) / v0 * fx,
                        tonnes=l1 * (t[0] + t[1]) / (t[2] + t[3]),
                        price=l1 * (t[2] * pr[0] + t[3] * pr[1]) / v0 * fx,
                        last=l1, yearago=y, growth=y * l1 / y5 if y and y5 else None, avg2y=(y + y8) / 2 if y and y8 else None,
                        avg4=sum(l4) / 4 if None not in l4 else None))
    return out


def miss(r, c):
    return abs(r[c] / r['y'] - 1) * 100


def mean(v):
    return sum(v) / len(v) if v else float('nan')


def clean(r):
    return not '2020' <= r['q'][:4] <= '2023'


def score(R, f='form', b='last'):
    R = [r for r in R if r[f] is not None and r[b] is not None]
    w = sum(miss(r, f) < miss(r, b) and r['lead'] > 0 for r in R)
    return w, len(R), mean([miss(r, f) for r in R]), mean([miss(r, b) for r in R])


def show(n, R, f='form', b='last'):
    w, k, a, c = score(R, f, b)
    print(f'  {n:62}{w:>3}/{k:<3}{w / k:5.0%}  {a:6.2f} v {c:6.2f}')


def hardest(R):
    pre = [r for r in R[:-8] if clean(r) and None not in [r[s] for s in SIMPLE]]
    if len(pre) < 8:
        pre = [r for r in R[:-8] if None not in [r[s] for s in SIMPLE]]
    m = {s: mean([miss(r, s) for r in pre]) for s in SIMPLE}
    return min(m, key=m.get), m, len(pre)


def views(R):
    n = len(R)
    return {'outside 2020-23': [r for r in R if clean(r)], 'last 8': R[-8:], 'outside, before last 8': [r for r in R[:-8] if clean(r)],
            'outside, not seen': [r for r in R if clean(r) and r['q'] not in SEEN], 'last 8, not seen': [r for r in R[-8:] if r['q'] not in SEEN],
            'all': R, '2020-23': [r for r in R if not clean(r)], '2017-2019': [r for r in R if r['q'] < '2020'], '2024 on': [r for r in R if r['q'] >= '2024']}


def compare(R, text, name):
    """every quarter and every average against score_first_run.txt"""
    bad = seen = 0
    hs, hm, hn = hardest(R)
    print(f'\n{name}: {len(R)} quarters; hardest simple forecast {hs} on {hn} quarters', {k: round(v, 2) for k, v in hm.items()})
    blk = text[text.index('quarter  lead'):]
    q = {m[1]: m for m in re.finditer(r'^ (20\d\dQ\d)\s+(-?\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(S_\w+)\s+NaN\s+(-?[\d.]+)\s+(-?[\d.]+)[ \t]*(yes)?', blk.split('== side')[0], re.M)}
    for r in R:
        m = q[r['q']]
        won = miss(r, 'form') < miss(r, hs) and r['lead'] > 0
        mine = (r['lead'], r['y'], r['form'], r[hs], (r['form'] / r['y'] - 1) * 100, (r[hs] / r['y'] - 1) * 100)
        theirs = tuple(float(m[i]) for i in (2, 3, 4, 5, 7, 8))
        ok = all(abs(a - b) <= .0051 for a, b in zip(mine, theirs)) and m[6] == 'S_' + hs and bool(m[9]) == won
        bad += not ok
        seen += 1
        if not ok:
            print('  DIFFERENT', r['q'], mine, theirs)
    print(f'  quarters compared {seen} of {len(q)} printed, different {bad}')
    bad = seen = 0
    for s in ['bar', 'last', 'yearago', 'growth', 'avg2y']:
        tab = text[text.index('== against ' + (s if s == 'bar' else 'S_' + s)):].split('\n\n')[0]
        for v, rr in views(R).items():
            line = next(x for x in tab.split('\n') if x.startswith(v + '  '))
            got = re.findall(r'(\d+)/(\d+)\s+([\d.]+) v\s*([\d.]+)', line)
            for f, g in zip(['form', 'tonnes', 'price'], got):
                w, k, a, b = score(rr, f, hs if s == 'bar' else s)
                seen += 1
                if (w, k) != (int(g[0]), int(g[1])) or abs(a - float(g[2])) > .0051 or abs(b - float(g[3])) > .0051:
                    bad += 1
                    print('  DIFFERENT', s, v, f, (w, k, a, b), g)
    print(f'  win counts and averages compared {seen}, different {bad}')


def check_fx():
    import openpyxl
    t = (H.parent / 'c_cpkc/data/comb_h10_cad.htm').read_text(encoding='utf-8', errors='replace')
    mon = {m: i + 1 for i, m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
    day = {}
    for d, m, y, v in re.findall(r'(\d{1,2})-([A-Z]{3})-(\d\d)\s*</th>\s*<td[^>]*>\s*([\d.]+)\s*<', t):
        day[dt.date(2000 + int(y) if int(y) < 70 else 1900 + int(y), mon[m], int(d))] = float(v)
    ws = openpyxl.load_workbook(H.parent / 'c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx', read_only=True, data_only=True)['Monthly Prices']
    R = list(ws.iter_rows(values_only=True))
    j = next(i for r in R for i, c in enumerate(r) if isinstance(c, str) and c.lower().startswith('iron ore'))
    wb = {r[0]: r[j] for r in R if isinstance(r[0], str)}
    print('\nfx_wb.csv against the raw files')
    for q in ('2018Q4', '2024Q4', '2025Q1'):
        y, k = int(q[:4]), int(q[5])
        v = [x for d, x in day.items() if d.year == y and (d.month - 1) // 3 + 1 == k]
        w = [wb[f'{y}M{m:02}'] for m in range(3 * k - 2, 3 * k + 1)]
        print(f"  {q} USD/CAD {mean(v):.5f} ({len(v)} days) file {FX[q]['usd_cad']}; iron ore {mean(w):.3f} file {FX[q]['wb_iron_ore']}")
    print('  USD/CAD on payment-type dates:', {str(d): day.get(d) for d in (dt.date(2024, 9, 30), dt.date(2024, 10, 25), dt.date(2024, 12, 31), dt.date(2025, 1, 24), dt.date(2025, 3, 31), dt.date(2025, 4, 25))})


def check_inputs(R):
    print('\nLook-ahead checks on the CSVs')
    late = [(r['q'], shift(r['q'], -k)) for r in R for k in (1, 4, 5, 8) if shift(r['q'], -k) in LIF and D(LIF[shift(r['q'], -k)]['results_date']) >= max(D(RIO[r['q']]['rio_date']), D(VALE[r['q']]['price_date']))]
    print('  earlier revenue not yet public on the forecast date:', late or 'none')
    for n, d, cs in (('Rio', RIO, ('pellets_kt', 'concentrate_kt')), ('Vale', VALE, ('pellet_usd', 'fines_usd'))):
        dif = [(q, c, num(d, q, c + '_prev'), num(d, shift(q, -1), c)) for q in d for c in cs if q >= '2018Q4' and num(d, q, c + '_prev') is not None and num(d, shift(q, -1), c) is not None and abs(num(d, q, c + '_prev') - num(d, shift(q, -1), c)) > .051]
        print(f'  {n}: previous-quarter figure beside this one differs from its own row:', dif or 'none')
    print('  quarters whose Vale date was filled in by hand:')
    for r in R:
        v = VALE[r['q']]
        if v['note'].startswith('DATE'):
            print(f"    {r['q']} price date {v['price_date']}, results {LIF[r['q']]['results_date']}, lead {r['lead']} days; won {miss(r, 'form') < miss(r, 'last') and r['lead'] > 0}")


# From Labrador's own reports (Quartr documents 4062534, 4062536, 4062540, 4062541, 4062542, 4062543, 2061434, 2240902, 4062550, 4062552, 3971213, 3687449):
# royalty tonnes (Mt pellets, Mt concentrate), royalty C$m (3 decimals from accounts where read, else 1), average price it states US$/t, 65% index US$/t, pellet premium US$/t
OWN = {'2024Q1': (2.45, 1.92, 55.983, 133, 136, 40), '2024Q2': (2.54, 1.70, 52.286, 127, 126, 43), '2024Q3': (2.03, 1.99, 41.5, 109, 114, 39),
       '2024Q4': (2.31, 1.94, 56.1, None, 118, 38), '2025Q1': (2.15, 1.10, 35.568, 110, 117, 35), '2025Q2': (2.47, 2.17, 46.222, 107, 108, 35),
       '2025Q3': (2.19, 1.72, 43.454, 114, 117, 27), '2025Q4': (2.65, 1.24, 39.1, None, 119, 24), '2026Q1': (2.11, 1.19, 35.4, 110, 121, None),
       '2026Q2': (2.00, 1.11, 33.7, 111, 122, None), '2026Q3': (2.78, 1.09, 40.068, 105, 113, None)}


def misses(M):
    print('\nWhy the big misses (Labrador\'s own tonnes and royalty)')
    print('  quarter  own pellets/conc Mt   Rio pellets/conc Mt   implied US$/t  stated  65% index  form miss')
    by = {r['q']: r for r in M}
    imp = {}
    for q, (p, c, roy, st, ix, pp) in OWN.items():
        imp[q] = roy / .07 / num(FX, q, 'usd_cad') / (p + c)
        print(f"  {q}   {p:.2f} / {c:.2f}           {num(RIO, q, 'pellets_kt') / 1000:.2f} / {num(RIO, q, 'concentrate_kt') / 1000:.2f}           {imp[q]:6.1f}      {st or '-'}      {ix}      {(by[q]['form'] / by[q]['y'] - 1) * 100:+.1f}%")
    fy = 125 * 16.86 - 133 * 4.37 - 127 * 4.23 - 109 * 4.02
    print(f'  2024Q4 price backed out of the stated yearly average (125) and the three stated quarters: {fy / 4.25:.0f} US$/t')
    own = {r['q']: r for r in build(tonnes={q: (v[0] * 1000, v[1] * 1000) for q, v in OWN.items()})}
    for q in ('2024Q4', '2025Q1'):
        print(f"  {q}: form with Rio tonnes {by[q]['form']:.2f}, with Labrador's own tonnes {own[q]['form']:.2f}, actual {by[q]['y']:.2f}")
    a, b = by['2025Q1'], by['2024Q4']
    for n, r in (("Rio's", a), ("Labrador's", own['2025Q1'])):
        v = r['form'] / b['y'] * b['form']
        print(f"  2025Q1 with {n} tonnes, had 2024Q4 revenue been what the form gave ({b['form']:.2f}): {v:.2f} ({(v / a['y'] - 1) * 100:+.1f}%)")
    G = rows('rio_half.csv', 'half')
    print('  royalty as a share of Rio\'s printed half-year IOC sales, both in C$:', {h: round((OWN[f'{h[:4]}Q{k}'][2] + OWN[f'{h[:4]}Q{k + 1}'][2]) / (float(G[h]['ioc_sales_usd_m']) * (num(FX, f'{h[:4]}Q{k}', 'usd_cad') + num(FX, f'{h[:4]}Q{k + 1}', 'usd_cad')) / 2), 4)
                                                                                       for h, k in (('2024H1', 1), ('2024H2', 3), ('2025H1', 1), ('2025H2', 3), ('2026H1', 1))})


def sensitivities(M, W):
    drop = lambda R, *q: [r for r in R if r['q'] not in q]
    C, CW = [r for r in M if clean(r)], [r for r in W if clean(r)]
    print('\nAFTER THE FACT. Form against "same as last quarter" (S_last) unless said. Wins, share, average miss % form v rival')
    show('as run, outside 2020-23', C)
    M2, W2 = build(extra=('2019Q2', '2019Q3')), build(True, extra=('2019Q2', '2019Q3'))
    C2 = [r for r in M2 if clean(r)]
    print(' (a) add 2019Q2 and 2019Q3 (results dates not confirmed)')
    for r in C2:
        if r['q'] in ('2019Q2', '2019Q3'):
            print(f"    {r['q']} lead {r['lead']}: form {r['form']:.2f} ({(r['form'] / r['y'] - 1) * 100:+.1f}%), last {r['last']:.2f} ({(r['last'] / r['y'] - 1) * 100:+.1f}%), actual {r['y']:.2f}")
    show('main line with both', C2)
    show('World Bank line with both', [r for r in W2 if clean(r)])
    print('    hardest simple forecast with both added:', hardest(M2)[0])
    print(' (b) take out the two big misses')
    for d in (('2025Q1',), ('2024Q4',), ('2024Q4', '2025Q1')):
        show('without ' + ' and '.join(d), drop(C, *d))
        show('   tonnes only, same quarters', drop(C, *d), 'tonnes')
        show('   last 8, same exclusion', drop(M[-8:], *d))
    print(' (c) 2024 on alone')
    R24 = [r for r in M if r['q'] >= '2024']
    show('form', R24); show('tonnes only', R24, 'tonnes'); show('price and currency only', R24, 'price')
    print(' (d) other simple forecasts, outside 2020-23')
    for s in SIMPLE:
        show('against ' + s, C, 'form', s)
    w = [r for r in C if None not in [r[s] for s in SIMPLE]]
    print('    average miss, 13 clean quarters where all four exist:', {s: round(mean([miss(r, s) for r in w]), 2) for s in SIMPLE})
    pre = [r for r in w if r['q'] < '2024Q4']
    print(f'    the same, clean quarters before the last 8 ({len(pre)}):', {s: round(mean([miss(r, s) for r in pre]), 2) for s in SIMPLE})
    show('against the average of the last four quarters (not a frozen one)', C, 'form', 'avg4')
    print(' Quarters not seen, two readings of "seen"')
    show('frozen list (5 seen)', [r for r in C if r['q'] not in SEEN])
    show('everything from 2023 seen (the scout note says it had them)', [r for r in C if r['q'] < '2023'])
    show('   the same with 2019Q2 and 2019Q3 added', [r for r in C2 if r['q'] < '2023'])
    show('   World Bank line, everything from 2023 seen', [r for r in CW if r['q'] < '2023'])
    show('2020-23 before 2023, not seen, main line', [r for r in M if '2020' <= r['q'] < '2023'])
    print(' 2019Q1 counted as a loss (its results date, 13 May 2019, was not confirmed here)')
    n = score(C)
    print(f'    {n[0] - 1}/{n[1]} = {(n[0] - 1) / n[1]:.0%}; not seen, frozen list 7/9 = 78%')
    print(' Later-review tonnes: product split unknown, only the total known and split as the quarter before')
    for q in ('2019Q1', '2025Q1'):
        p1, c1 = num(RIO, q, 'pellets_kt_prev'), num(RIO, q, 'concentrate_kt_prev')
        t = num(RIO, q, 'pellets_kt') + num(RIO, q, 'concentrate_kt')
        r = next(x for x in build(tonnes={q: (t * p1 / (p1 + c1), t * c1 / (p1 + c1))}) if x['q'] == q)
        print(f"    {q}: form {r['form']:.2f} ({(r['form'] / r['y'] - 1) * 100:+.1f}%), last {(r['last'] / r['y'] - 1) * 100:+.1f}%, win {miss(r, 'form') < miss(r, 'last')}")
    print(' Does price add anything? Form against "tonnes only" (wins need the smaller miss)')
    for n, R in (('all', M), ('2018Q4-2019', [r for r in M if r['q'] < '2020']), ('2020-23', [r for r in M if not clean(r)]), ('outside 2020-23', C), ('2024 on', R24),
                 ('2024 on without 2024Q4 and 2025Q1', drop(R24, '2024Q4', '2025Q1'))):
        show(n, R, 'form', 'tonnes')
    print('    size of the quarterly price-and-currency move, average %:', {n: round(mean([abs(r['price'] / r['last'] - 1) * 100 for r in R]), 1) for n, R in (('to 2023', [r for r in M if r['q'] < '2024']), ('2024 on', R24))})


if __name__ == '__main__':
    a, b = (H / 'score_first_run.txt').read_text(encoding='utf-8').split('######## SECOND LINE')
    M, W = build(), build(True)
    compare(M, a, 'MAIN LINE'); compare(W, b, 'WORLD BANK LINE')
    check_fx(); check_inputs(M); misses(M); sensitivities(M, W)
