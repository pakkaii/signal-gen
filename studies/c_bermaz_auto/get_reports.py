"""Downloads the quarterly reports listed on the company's own investor page (list saved 18 December 2026).
Permission to copy figures from them: reported by the owner, 26 December 2026. Stops at the first refusal."""
import pathlib, re, shutil, sys
from net import fetch, DATA
B = 'https://www.bauto.com.my/'
S = DATA.parent.parent / 'idea_scout/data/notes'
t = (S / 'hr_bauto_bursa.html').read_text(encoding='utf8', errors='replace')
L = list(dict.fromkeys(re.findall(r'images/quarterlyreports/[^"\'<>#]+\.pdf', t))); print(len(L), 'reports listed')
P = DATA / 'reports'; P.mkdir(parents=True, exist_ok=True)
for a, b in (('chk_BAuto_Qtr2_2020', 'BAuto_Qtr2_2020'), ('chk_BAuto_Qtr3_2026', 'BAuto_Qtr3_2026'), ('chk_BAuto_Qtr4_2026', 'BAuto_Qtr4_2026'), ('hr_bauto_q2_2027', 'BAuto_Qtr2_2027')):
    if not (P / f'{b}.pdf').exists(): shutil.copy2(S / f'{a}.pdf', P / f'{b}.pdf')      # already held since 18 December
s, h, b = fetch(B + 'robots.txt'); print('robots', s)
if s not in (200, 404): sys.exit('robots refused')
if s == 200: sys.exit('robots now exists: read it first')
for u in L:
    s, h, b = fetch(B + u, P / u.split('/')[-1]); print(s, u.split('/')[-1], len(b), flush=True)
    if s in (401, 403, 429, 503) or (s == 200 and b[:4] != b'%PDF'): sys.exit(f'stopped at {u}: {s}')
