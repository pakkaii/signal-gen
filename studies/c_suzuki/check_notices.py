"""The workbook's three counts against the notice printed at the time, for the last month of each quarter. Prints only differences and totals (Suzuki's tables stay local)."""
import glob, html, pathlib, re
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; U = pd.read_csv(H / 'data/units.csv', index_col=0); n = ok = 0; D = []; miss = []
for f in sorted(glob.glob(str(H / 'data/notices/*.html'))):
    q = (pd.Period(pathlib.Path(f).stem[:7], 'M') - 1)
    if str(q) not in U.index: continue                                       # the workbook starts in January 2016
    t = re.sub(r'(?s)<(script|style).*?</\1>', '', open(f, encoding='utf-8').read())
    t = re.sub(r'\s*\|[\s|]*', ' | ', html.unescape(re.sub('<[^>]+>', '|', t)))
    for lab, c in ((r'Overseas (?:\| )?[Pp]roduction', 'overseas_prod'), (r'Japan sales|Domestic sales|Domestic Sales|Japan Sales', 'sales_Japan'), (r'Exports?', 'export_Total')):
        w = U.loc[str(q), c]; v = [float(x.replace(',', '')) for x in re.findall(rf'\| (?:\d\. )?(?:{lab})[^|]{{0,25}}\| ([\d,]{{5,}}) ', t)]
        if c == 'sales_Japan':                                               # until 2020 the Japan table ends in a 'Total' row
            k = re.search(r'\| Japan sales \| (?:<[^|]*> \| )?[A-Z][a-z]+\.? \|.*?\| Total \| ([\d,]{5,}) ', t)
            if k: v = [float(k[1].replace(',', ''))]
        if not v: miss.append(f'{q} {c}'); continue
        n += 1; ok += v[0] == w
        if v[0] != w: D.append((str(q), c, f'{(w / v[0] - 1) * 100:+.3f}%'))
print(f'{ok} of {n} counts identical; different:', D, '; not found in the notice:', miss)
