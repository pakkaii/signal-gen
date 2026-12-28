"""Further checks, thought of after the score. Prints scores and shares only."""
import score as s
from statistics import mean
CNT = [q for q in s.quarters('2018Q1', '2026Q3') if not '2020' <= q[:4] <= '2023']; f = {q: s.model(q, s.P) for q in CNT}
R = {q: s.rivals(q) for q in CNT}
B4 = {q: s.shorter(q)['B4 customs price only'] for q in CNT}
for t, Q in (('all', CNT), ('2018 to 2019', CNT[:8]), ('2024 on', CNT[8:])):
    for m in (1, 2):
        k = min((x for x in R[CNT[0]] if x.endswith('|p0') and all(R[q][x] for q in Q)), key=lambda x: mean(s.misses({q: R[q][x] for q in Q}, Q, m)))
        a = s.misses(f, Q, m); h = s.misses({q: R[q][k] for q in Q}, Q, m)
        s.line(f'{t}: main v best without any price [{k}] m{m}', s.grade(a, h)); s.line(f'{t}: customs price only v the same m{m}', s.grade(s.misses(B4, Q, m), h))
print('exported tonnes / tonnes made:', ' '.join(f"{q} {s.exp[q] / float(s.S[q]['made']):.0%}" for q in CNT))
print('exported tonnes / tonnes sold:', ' '.join(f"{q} {s.exp[q] / s.soldp(q):.0%}" for q in CNT if s.soldp(q)))
print('customs price / European price:', ' '.join(f"{q} {s.price[q] / 2.20462 / s.bench[q]:.0%}" for q in CNT))
F, S = s.F, s.S; F['2026Q4'] = dict(q='2026Q4', cur='USD', sales='', revenue='', sales_ya='', release='2027-03-25'); S['2026Q4'] = dict(q='2026Q4', fob='1', kg='1', sold='1', notice='2027-02-05', sold_later='', made='', fx='1')
r, k = s.ratio('2026Q4', s.soldp, s.P); r2, k2 = s.ratio('2026Q4', lambda i: s.exp.get(i), s.P)
print(f'live ratio on sold tonnes {r:.3f} ({k} quarters), on exported tonnes {r2:.3f} ({k2})')
s.G['2026Q4'] = dict(q='2026Q4', tonnes='2250', kind='sold')
s.bench['2026Q4'] = s.bench['2026Q3']; b = s.base('2026Q4', 1); print('hardest simple forecast at an unchanged European price, thousand US$:', round((b['YA'] + b['GD']) / 2))
