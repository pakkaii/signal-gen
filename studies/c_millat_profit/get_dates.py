"""Opens news pages that report the association's monthly count, to prove the day each count was in print. One site per run
(argument mettis or profit), 10 seconds apart, stops for good at the first refusal or timeout. Saved as data/news/<date>_<site>.html."""
import csv, pathlib, re, subprocess, sys, net
site = sys.argv[1]
H = pathlib.Path(__file__).resolve().parent
sys.argv = ['x', '--all']
import io, contextlib
W = """2017-04-11 profit|2017-07-12 mettis|2017-10-10 profit|2018-01-10 profit|2018-04-12 profit|2018-07-11 mettis|2018-10-16 mettis|2019-01-10 mettis|2019-01-14 mettis
2019-04-10 mettis|2019-07-12 mettis|2019-10-11 profit|2020-01-09 profit|2024-01-11 profit|2024-04-17 mettis|2024-04-18 profit|2024-07-09 profit|2024-07-11 mettis|2024-10-10 profit
2025-01-14 mettis|2025-01-15 profit|2025-04-10 profit|2025-07-10 profit|2025-10-10 profit|2025-12-17 profit|2026-01-12 profit|2026-04-13 profit|2026-07-14 profit|2026-10-14 profit|2024-10-24 profit""".replace('\n', '|').split('|')
buf = io.StringIO()
import find_dates
n = 0
for u, d in sorted(find_dates.out.items(), key=lambda x: x[1]):
    s = 'mettis' if 'mettis' in u else 'profit'
    if s != site or f'{d} {s}' not in W: continue
    if re.search(r'china|european|norway|agriautos|ev-bike|hybrid|sazgar', u, re.I): continue
    k = 'data/news/' + d + '_' + s
    p = H / (k + '.html'); i = 1
    while p.exists(): i += 1; p = H / f'{k}_{i}.html'
    st, h, b = net.fetch(u, p); n += 1
    print(st, d, s, p.name, flush=True)
    if st != 200: sys.exit('stopped: ' + str(st))
print('done', n)
