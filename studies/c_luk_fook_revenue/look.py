"""Sentences in the saved papers that could give a revenue number ahead of results. Prints them; notes go into company_numbers.csv."""
import pathlib, re
T = pathlib.Path(__file__).resolve().parent.parent / 'c_luk_fook/data/txt'
for f in sorted(T.glob('*_lf_*')):
    if f.name.split('_')[2] < '20130601': continue
    x = re.sub(r'\s+', ' ', f.read_text(encoding='utf-8'))
    for s in re.split(r'(?<=[a-z\)])\. ', x):
        if len(s) < 700 and re.search(r'revenue|turnover|sales', s, re.I) and re.search(r'expect|target|forecast|aim |anticipat|look(s|ing) forward|outlook', s, re.I) and re.search(r'\d+ ?%|digit|growth|flat|surpass|exceed', s, re.I) and not re.search(r'HKFRS|HKAS|fair value|impairment|credit loss', s):
            print('_'.join(f.name.split('_')[:3]), '|', s.strip()[:520])
