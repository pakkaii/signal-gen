"""Reads the monthly announcements by position on the page: every table row that has numbers, with the label words at the same height.
Writes data/monthly_rows.csv: company, file, date, row order, label, month value, year-to-date, the same a year earlier, printed changes, ok (changes agree)."""
import csv, json, pathlib, re
import pdfplumber
H = pathlib.Path(__file__).resolve().parent; D = H / 'data'; NUM = re.compile(r'^[(\-–−+]?\d[\d,]*\.?\d*%?\)?$')
def val(t):
    neg = t[0] in '(-–−'; v = float(re.sub(r'[^\d.]', '', t)); return -v if neg else v
def words(pdf):
    with pdfplumber.open(pdf) as d:
        for p, page in enumerate(d.pages[:4]):
            for w in page.extract_words(x_tolerance=1.5, keep_blank_chars=False): yield p, w['x0'], (w['top'] + w['bottom']) / 2, w['x1'], w['text']
def rows(pdf):
    W = list(words(pdf)); N = [w for w in W if NUM.match(w[4]) and w[1] > 180]; R = []
    for w in sorted(N, key=lambda w: (w[0], w[2], w[1])):
        if R and R[-1][0][0] == w[0] and abs(R[-1][0][2] - w[2]) <= 5: R[-1].append(w)
        else: R.append([w])
    out = []
    for g in R:
        g = sorted(g, key=lambda w: w[1])
        if len(g) > 1 and g[0][4] == '10,000': g = g[1:]                  # the unit '10,000 tonnes'
        if len(g) < 3: continue
        p, y, x0 = g[0][0], sum(w[2] for w in g) / len(g), g[0][1]
        for Z in (4, 9, 16, 99):                                  # label words at the same height; look a little wider if there are none
            lab = ' '.join(w[4] for w in sorted([w for w in W if w[0] == p and abs(w[2] - y) <= Z and w[3] < x0 and not NUM.match(w[4])], key=lambda w: (round(w[2]), w[1])))
            if re.search('[a-z]{4}', lab): break
        out.append((p, y, lab, [val(w[4]) for w in g]))
    return out
if __name__ == '__main__':
    O = []; C = D / 'cache.json'; cache = json.load(open(C)) if C.exists() else {}
    for e in json.load(open(D / 'index.json', encoding='utf-8')):
        f = D / e['file']
        if e['kind'] != 'monthly' or not f.exists(): continue
        for i, (p, y, lab, v) in enumerate(cache.get(e['file']) or cache.setdefault(e['file'], rows(f))):
            ok = ''
            if len(v) >= 5:
                k = (v + [None] * 6)[:6]; chk = [(k[0], k[2], k[4]), (k[1], k[3], k[5])]; ok = all(c is None or not b or abs((a / b - 1) * 100 - c) <= max(1.2, 60 / max(abs(b), 1)) for a, b, c in chk)
            O.append([e['company'], e['file'].split('/')[-1], e['date'], i, lab[:120], len(v)] + (v + [''] * 6)[:6] + [ok])
    with open(D / 'monthly_rows.csv', 'w', newline='', encoding='utf-8') as g: w = csv.writer(g); w.writerow('company file date row label n month ytd month_py ytd_py ch_m ch_y ok'.split()); w.writerows(O)
    json.dump(cache, open(C, 'w')); print(len(O), 'rows', len({(r[0], r[1]) for r in O}), 'files; ok', sum(r[-1] is True for r in O), 'not ok', sum(r[-1] is False for r in O), 'short', sum(r[-1] == '' for r in O))
