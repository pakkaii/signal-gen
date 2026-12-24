"""PSO's own quarterly and annual reports, from the list on psopk.com/en/investors/financial. Saves files only; prints no figures."""
import re, net, urllib.parse as U
net.DEFAULT_GAP = 12
t = (net.DATA / 'pso_fin.html').read_text(encoding='utf8', errors='replace')
L = sorted(set(re.findall(r'https://psopk\.com/[^"]+\.pdf', t)))
L = [u for u in L if not re.search(r'use_full_links|Reports-to-Share|Report-to-Share|Condensed-Interim', u)]
for u in L:
    n = re.sub(r'[^A-Za-z0-9]+', '_', U.unquote(u.split('/')[-1])[:-4]) + '.pdf'
    s, h, b = net.fetch(u, net.DATA / 'rep' / n); print(s, n, len(b), flush=True)
    if s in (401, 403, 418, 429): break
