"""Saves the company's results page of each quarter (list of its documents only) and lists the links. Stops at the first refusal."""
import re, sys, net
P = ['2017-18-q1','2017-18-q2','2017-18-q3','2017-18-q4','2018-19-q1','2018-19-q3','2018-19-q4','2019-20-q1','2019-20-q2','2019-20-q3',
     '2023-24-q4','2024-25-q1','2024-25-q1-2','2024-25-q3','2024-25-q4','2025-26-q1','2025-26-q2','2025-26-q3','2025-26-q4','2026-27-q1']
for p in P:
    s, h, b = net.fetch('https://www.jswenergy.in/quarterly-results/'+p, net.DATA/'site'/(p+'.html'))
    print(p, s, len(b))
    if s != 200: sys.exit('stopped')
    for l in sorted(set(re.findall(r'href="([^"]*\.(?:pdf|PDF))"', b.decode('utf8', 'replace')))): print('   ', l)
