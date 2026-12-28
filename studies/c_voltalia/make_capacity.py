"""Megawatts of the quarter = average of start and end, without rooftop Helexia and without Oiapoque (rule in frozen_choices.json). Quarter ends as printed: wind row; solar row less Helexia's megawatts less Oiapoque's 4. From September 2023 Voltalia's own solar in Brazil is printed as 584 MW (release of 22 October 2026) = 580 + 4."""
import csv
from net import DATA
W, S = {}, {}
for q in '2017Q4 2018Q1 2018Q2 2018Q3 2018Q4 2019Q1 2019Q2 2019Q3 2019Q4'.split(): W[q], S[q] = 417.3, 0
for q in '2021Q4 2022Q1 2022Q2 2022Q3 2022Q4 2023Q1 2023Q2 2023Q3'.split(): W[q] = 732.3
S.update({'2021Q4': 0, '2022Q1': 18, '2022Q2': 72.7, '2022Q3': 320, '2022Q4': 320, '2023Q1': 320, '2023Q2': 337, '2023Q3': 580})
W['2023Q4'] = 732.3+99.4; S['2023Q4'] = 580   # the farms sold at the end of 2023 (58.5 MW) count to the last day
for y in (2024, 2025, 2026):
    for k in (1, 2, 3, 4): W['%dQ%d' % (y, k)], S['%dQ%d' % (y, k)] = 773.2, 580
prev = lambda q: '%sQ%d' % (q[:4], int(q[5])-1) if q[5] != '1' else '%dQ4' % (int(q[:4])-1)
w = csv.writer(open(DATA/'capacity.csv', 'w', newline='')); w.writerow(['quarter', 'wind', 'solar'])
for q in sorted(W):
    if q == '2017Q4' or q == '2021Q4' or q == '2026Q4': continue
    a = 773.2 if q == '2024Q1' else W[prev(q)]; w.writerow([q, round((a+W[q])/2, 2), round((S[prev(q)]+S[q])/2, 2)])
