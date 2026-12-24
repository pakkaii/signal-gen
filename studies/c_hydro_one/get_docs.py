"""Download Hydro One's results releases and the rate orders it hosts (one copy each, for personal use, as its terms allow).
Addresses come from the saved events, rate schedule and transmission rate pages. Nothing is printed but names and page counts."""
import re, sys, urllib.parse, pathlib
import net
D = net.DATA; B = 'https://www.hydroone.com'
def links(*pages):
    s = ''.join((D / p).read_text(encoding='utf-8', errors='replace') for p in pages)
    return sorted({l if l.startswith('http') else B + l for l in re.findall(r'(?i)href="([^"#]*\.pdf)"', s)})
want = [('res', u) for u in links('h1_events.html') if re.search(r'(?i)results\.pdf|earnings%20release', u)]
want += [('ord', u) for u in links('h1_rates.html', 'h1_txrates.html') if re.search(r'(?i)utr|TX_2017|Rate_Order_HONI_20200716|JRAP_2022', u)]
for k, u in want:
    n = re.sub(r'[^A-Za-z0-9.]+', '_', urllib.parse.unquote(u.rsplit('/', 1)[1]))
    s, h, b = net.fetch(u, D / k / n); print(k, n, s, len(b), flush=True)
    if s in (401, 403, 418, 429): sys.exit('refused: stop')
