"""Candidate news pages for the day the association's monthly count was in print, from the two news sites' own page lists
already on disk (c_pso/data, no request sent). Numbers in headlines are masked."""
import re, glob, pathlib
H = pathlib.Path(__file__).resolve().parents[1] / 'c_pso/data'
out = {}
for f in glob.glob(str(H / '**/*'), recursive=True):
    if not re.search(r'sitemap|profit_sm|mettis', f): continue
    try: t = open(f, encoding='utf8', errors='replace').read()
    except OSError: continue
    for u, l in re.findall(r'<loc>([^<]+)</loc>\s*(?:<lastmod>([^<]*))?', t):
        s = u.split('//')[1].split('/', 1)[-1]
        if not re.search(r'tractor|auto|car-sale|cars-sale|vehicle|pama|bike|two-wheeler', s, re.I): continue
        if not re.search(r'sale|pama|sold|demand|offtake', s, re.I): continue
        if re.search(r'profit|earning|eps|loss|payout|dividend|result', s, re.I): continue
        m = re.search(r'/(20\d\d)/(\d\d)/(\d\d)/', u)
        d = '-'.join(m.groups()) if m else l[:10]
        out[u] = d
import sys
if __name__ == "__main__":
    allm = '--all' in sys.argv
    for u, d in sorted(out.items(), key=lambda x: x[1]):
        if allm or d[5:7] in ('01', '04', '07', '10') and int(d[8:10] or 0) < 26:
            s = re.sub(r'https://(mettis|profit)[^/]*/(20\d\d/\d\d/\d\d/)?', r'\1 ', u)
            print(d, re.sub(r'\d[\d.,-]*(?=\D|$)', '#', s)[:130])
