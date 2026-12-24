"""Reads wind, coal, the rest (solar and other renewable) and the total from each monthly notice: month and year to date, with the year-ago
values printed beside them. Many PDFs jumble the table lines, so each pair of numbers must (1) reproduce the growth printed in the notice's
own text or row and (2) leave a remainder that is itself printed (or is the sum of the printed parts). Writes volumes.csv (kept local)."""
import csv, itertools, json, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'
IDX = {i['period']: i for i in json.load(open(D / 'index.json', encoding='utf-8')) if i['kind'] == 'monthly'}
MANUAL = json.load(open(H / 'manual_volumes.json', encoding='utf-8')) if (H / 'manual_volumes.json').exists() else {}
BIG = r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?![\d,])'


def text(p): return subprocess.run(['pdftotext', '-layout', str(D / 'monthly' / f'{p}.pdf'), '-'], capture_output=True).stdout.decode('utf-8', 'replace')


def growths(t, name):
    """Printed growth of month and year to date for one business, from the opening text."""
    s = re.sub(r'\s+', ' ', t.split('Details of the power generation')[0])
    g = [(-1 if m[1].lower() == 'decrease' else 1) * float(m[2].replace(',', '')) for m in re.finditer(name + r'[^,;.%]*?(increase|decrease) of ([\d,]+(?:\.\d+)?) ?%', s, re.I)]
    return g if len(g) == 2 else None


def solve(p):
    t = text(p); body = t.split('Details of the power generation')[-1]
    m = re.search(r'^\s*Total\s+(' + BIG + r')\s+(' + BIG + r')\s+-?[\d.,]+\s+(' + BIG + r')\s+(' + BIG + ')', body, re.M)
    N = sorted({int(x.replace(',', '')) for x in re.findall(BIG, body)} | {0} | {int(x) for x in re.findall(r'(?<![\d,.%])\d{3}(?![\d,.])', body)})
    ok = lambda a, b, g: b > 0 and abs((a / b - 1) * 100 - g) < .0101
    amt = [int(x.replace(',', '')) for x in re.findall(r'amounted\s+to\s+(' + BIG + ')', t)]      # the text gives the month and the year to date
    if m and amt and int(m[1].replace(',', '')) != amt[0]: m = None                              # a jumbled row, not the total
    if m: tot = [int(x.replace(',', '')) for x in m.groups()]
    else:                                           # total row split over two lines: this year's totals and their growth from the text
        s = re.sub(r'\s+', ' ', t.split('Details of the power generation')[0]); tot = []
        for a, d, g in re.findall(r'amounted to (' + BIG + r') ?MWh, representing an? (?:year-on-year )?(increase|decrease) of ([\d.]+) ?%', s):
            a = int(a.replace(',', '')); g = float(g) * (-1 if d == 'decrease' else 1); c = [b for b in N if ok(a, b, g)]
            if a not in N or len(c) != 1: return None, f'total {a} {g} candidates {c}'
            tot += [a, c[0]]
        if len(tot) != 4: return None, 'no total row or text'
    out = {'total': tot}
    w = re.search(r'^\s*Wind power business\s+(' + BIG + r')\s+(' + BIG + r')\s+-?[\d.,]+\s+(' + BIG + r')\s+(' + BIG + ')', body, re.M)
    gw = growths(t, 'wind power generation')
    if w: out['wind'] = [int(x.replace(',', '')) for x in w.groups()]; note = ''
    if w and gw and not (ok(out['wind'][0], out['wind'][1], gw[0]) and ok(out['wind'][2], out['wind'][3], gw[1])): return out, f'wind row and text disagree {gw} {out["wind"]}'
    if not w:
        if not gw: return out, 'no wind row or text growth'
        got = []
        for j, g in ((0, gw[0]), (2, gw[1])):
            c = [(a, b) for b in N if b > .3 * tot[j + 1] for a in N if .3 * tot[j] < a <= tot[j] and ok(a, b, g) and b <= tot[j + 1]]
            c = sorted(c)[-1:]                       # the wind total is larger than any province with the same growth
            if len(c) != 1: return out, 'no wind candidate'
            got += c[0]
        out['wind'] = got
    rest = [a - b for a, b in zip(tot, out['wind'])]
    has_coal = re.search(r'coal', body, re.I)
    if not has_coal: out['coal'] = [0, 0, 0, 0]
    else:
        gc = growths(t, r'coal(?:[- ]fired)?(?: power)? generation')
        if not gc and p >= '2024-10':          # last coal plant sold in September 2024: the row shows a dash for this year
            n = [int(x.replace(',', '')) for l in body.split('\n') if re.match(r'\s*Coal', l) for x in re.findall(BIG, l)]
            if p == '2024-12' and len(n) == 3: out['coal'] = [0, *n]
            elif p > '2024-12' and len(n) == (1 if p == '2025-12' else 2): out['coal'] = [0, 0, 0, n[0]] if p == '2025-12' else [0, n[0], 0, n[1]]
            else: return out, f'coal row {n}'
        elif not gc: return out, f'no coal growth in text; rest {rest}'
        got = []
        for j, g in ((0, gc[0]), (2, gc[1])) if gc else ():
            c = [(a, b) for b in N if b <= rest[j + 1] + 3 for a in N if a <= rest[j] + 3 and ok(a, b, g)]
            f = [(a, b) for a, b in c if any(abs(rest[j] - a - x) <= 3 for x in N) and any(abs(rest[j + 1] - b - x) <= 3 for x in N)]
            f = f if len(f) == 1 else c
            if len(f) != 1: return out, f'coal candidates {f} rest {rest[j:j+2]} g {g}'
            got += f[0]
        if gc: out['coal'] = got
    out['rest'] = [a - b for a, b in zip(rest, out['coal'])]
    if min(out['rest']) < -3: return out, 'negative rest'
    return out, ''


if __name__ == '__main__':
    res = []; bad = []
    for p in sorted(IDX):
        if not (D / 'monthly' / f'{p}.pdf').exists(): continue
        r, prob = (MANUAL[p], '') if p in MANUAL else solve(p)
        if prob: bad.append((p, prob, r)); continue
        for k, v in r.items(): res.append([p, IDX[p]['date'], IDX[p]['time'], k, *v, 'hand' if p in MANUAL else 'script', IDX[p]['link']])
    with open(H / 'volumes.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow('month notice_date time type month_mwh month_yearago ytd_mwh ytd_yearago read_by link'.split()); w.writerows(res)
    print(len({x[0] for x in res}), 'notices read;', len(bad), 'with a problem')
    for b in bad: print(*b)
    if '--show' in sys.argv:
        for x in res: print(x[0], x[1], x[3], x[4:8])
