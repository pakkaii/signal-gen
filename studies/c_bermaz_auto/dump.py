"""Prints the lines revenue.csv is typed from: report date, statement line, segment note, preceding-quarter line."""
import pathlib, re
from masked import text
H = pathlib.Path(__file__).resolve().parent
for f in sorted(H.glob('data/reports/*.pdf'), key=lambda f: (re.findall(r'\d{4}', f.stem)[-1], f.stem)):
    L = [re.sub(r'\s{2,}', '  ', l.strip()) for l in text(f).splitlines()]; print('==', f.stem, len(L))
    d = [l for l in L[:60] if re.search(r'(?i)^date|\d{1,2}\s+(Mar|Jun|Sep|Dec)\w*\s+20\d\d', l)][:2]; print('  date:', d)
    for i, l in enumerate(L):
        if re.match(r'(?i)(group )?revenue\b.*\d{3}', l) and len(l) < 110 or re.match(r'(?i)(malaysia|philippines|indonesia|total revenue|elimination|sub-?total)\b.*\d{2}', l): print(f'  {i:4} {l}')
