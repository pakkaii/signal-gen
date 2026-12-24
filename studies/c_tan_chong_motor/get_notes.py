"""MIDF notes on Tan Chong Motor found by get_midf_list.py and get_midf_old.py. Prints file names only."""
import csv, re, net
N = [r['url'] for r in csv.DictReader(open(net.DATA / 'midf_list.csv', encoding='utf-8')) if re.search(r'(?i)tcm|tan.{0,3}chong', r['url'])]
for f in ('midf_old_run1.log', 'midf_old.log'):
    N += [l.split()[2] for l in open(net.DATA / f, encoding='utf-8') if re.search(r'(?i)tcm|tan.?chong', l) and '.pdf' in l]
N = list(dict.fromkeys(N)); N.sort(key=lambda u: not re.search(r'(?i)[1-4]q|result|280817|weak-start-midf-22', u)); print(len(N))
for u in N:
    d = net.DATA / 'notes' / u.split('/')[-1].replace('%20', '_'); s, h, b = net.fetch('https://www.midf.com.my' + u, d); print(s, len(b), d.name, flush=True)
    if s != 200: break
print('DONE')
