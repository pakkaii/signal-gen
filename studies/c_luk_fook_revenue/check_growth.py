"""Second reading of the typed table data/growth.csv (local) by a parser on the text of the updates in ../c_luk_fook/data/txt.
Prints only counts and disagreements' names, never the rates. Tables with columns: the first column is the new quarter."""
import pathlib, re, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H.parent / 'c_luk_fook/data/txt'
G = pd.read_csv(H / 'data/growth.csv').set_index('quarter'); U = pd.read_csv(H / 'updates_used.csv')
num = lambda s: float(s.replace('+', '').replace(',', '').replace('−', '-')); ok, bad, none = {}, [], {}
def see(q, c, v):
    t = G.at[q, c]
    if pd.isna(t): none.setdefault(c, []).append(q)
    elif abs(t - v) < .51: ok[c] = ok.get(c, 0) + 1
    else: bad.append((q, c, v, t))
for r in U.itertuples():
    f = next(T.glob(f'updates_lf_{r.notice.replace("-", "")}*')); x = re.sub(r'[ \t]+', ' ', f.read_text(encoding='utf-8')).replace('％', '%'); L = [l.strip() for l in x.split('\n')]; mk, kind = 'all', 'sss'
    for i, l in enumerate(L):
        if re.match(r'Highlights|Outlook|SSSG\*? FOR NATIONAL', l): kind = None
        if re.match(r'(SSSG OF )?HONG KONG|Hong Kong(, China)?(\(\d\))?( ?&|,| and) Maca[uo].{0,40}Market', l, re.I) and len(l) < 80 and not re.search(r'\d%', l): mk = 'hk'; kind = 'sss'
        if re.match(r'(Chinese )?Mainland(\(\d\))? ?(China)?(\(\d\))? ?Market$', l, re.I): mk = 'ml'; kind = 'sss'
        if re.match(r'Group Overall$|OVERALL SAME STORE|SAME STORE SALES GROWTH', l): mk = 'all'; kind = 'sss'
        if re.match(r'Other Markets', l): mk = 'other'
        if re.match(r'(SSS|SSSG)$|SSSG of Self', l): kind = 'sss'
        if re.match(r'E-commerce Business|Sales Amount of E|Sales amount of e', l): kind = 'ecom'
        if re.match(r'Same Store Sales Performance', l): kind = 'sss_licensed'
        if re.match(r'RSV\W+Y', l): kind = 'rsv'
        if re.match(r'Retailing Revenue\W+Y', l, re.I): kind = 'rev'
        m = re.match(r'Overall ?([-+]?[\d,.]+) ?%', l) or (re.match(r'([-+]?[\d,.]+) ?%', l) if L[i - 1] == 'Overall' else None)
        if m and mk != 'other' and kind in ('sss', 'rsv', 'rev'): see(r.quarter, {'rsv_hk': 'rev_hk'}.get(f'{kind}_{mk}', f'{kind}_{mk}'), num(m[1]))
        if m and kind == 'sss_licensed': see(r.quarter, 'sss_lic', num(m[1]))
        m = re.match(r'Mainland China ([-+]?\d+) ?%', l) or re.match(r'Mainland China ([-+]?\d+)% ', l)
        if m: see(r.quarter, 'sss_ml', num(m[1]))
        m = re.match(r'Hong Kong & Macau ([-+]?\d+) ?%', l)
        if m and kind: see(r.quarter, 'sss_hk', num(m[1]))
    if '2012' < r.quarter < '2022Q4':
        y = ' '.join(L); hk = re.search(r'(\d+)\s*(?:shops )?in (?:Hong\s*Kong)', y); lic = re.findall(r'(?:with|of) ?(?:licensed shops of )?(\d,?\d{3}|\d{3}) (?:licensed shops )?(?:in|on) (?:the )?Mainland', y)
        if lic and r.quarter < '2019Q3': see(r.quarter, 'shops_lic', num(lic[-1]))
        for a, c in (('own', 'shops_ml'), ('lic', 'shops_lic')):
            m = re.search(r'Total Self-operated [-+0-9]+ (\d+)' if a == 'own' else r'Total Self-operated [-+0-9]+ \d+ Licensed [-+0-9]+ ([\d,]+)', y)
            if m: see(r.quarter, c, num(m[1]))
        h, mc = re.search(r'(\d+) (?:shops )?in Hong ?Kong', y), re.search(r'(\d+) (?:shops )?in Macau', y)
        if h and mc: see(r.quarter, 'shops_hk', num(h[1]) + num(mc[1]))
        m = re.search(r'(?:including|included) (\d+)\s*(?:shops )?in (?:the )?Mainland', y)
        if m and r.quarter < '2019Q3': see(r.quarter, 'shops_ml', num(m[1]))
print('agree:', ok); print('disagree (quarter, column):', [b[:2] for b in bad]); print('parser found, table blank:', none)
if __import__('sys').argv[-1] == '--show': print(bad)
