"""One request: BTS fuel page with 'American Airlines [AA]' chosen in its own carrier menu -> data/bts/fuel_AA.html -> bts_aa_monthly.csv.
The diesel file is reused from studies/f_refiners/data/eia (downloaded 21 Nov 2026)."""
import csv, html, re, sys, urllib.parse
import net
D = net.DATA / 'bts'
page = (D / 'fuel.html').read_text(encoding='utf8', errors='replace')
val = re.search(r"<OPTION(?: SELECTED)? VALUE ='([^']*)'>(?:&nbsp;)*American Airlines\s+\[AA\]", page).group(1)
dest = D / 'fuel_AA.html'
if not dest.exists():
    import urllib.request
    body = urllib.parse.urlencode({'Carrier': val}).encode()
    # form posts are url-encoded, net.fetch sets JSON: patch header for this one call
    orig = urllib.request.Request
    def req(url, headers=None, data=None, method=None):
        h = dict(headers or {}); h['Content-Type'] = 'application/x-www-form-urlencoded'
        return orig(url, headers=h, data=data, method=method)
    urllib.request.Request = req
    s, h, b = net.fetch('https://www.transtats.bts.gov/fuel.asp?20=E', dest, post=body)
    print('status', s, len(b))
s = dest.read_text(encoding='utf8', errors='replace')
sel = re.search(r"<OPTION SELECTED VALUE ='[^']*'>([^<]*)", s)
print('selected:', html.unescape(sel.group(1)).strip() if sel else None)
rows = []
M = ['January','February','March','April','May','June','July','August','September','October','November','December']
for tr in re.findall(r'<TR.*?(?=<TR|</TABLE)', s, flags=re.S | re.I):
    c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<T[DH][^>]*>(.*?)(?=<T[DH]|</TR|$)', tr, flags=re.S | re.I)]
    if len(c) >= 11 and c[1] in M and re.fullmatch(r'\d{4}', c[0]):
        rows.append([f'{c[0]}-{M.index(c[1])+1:02d}'] + [x.replace(',', '').replace('$', '') for x in c[2:11]])
with open(net.HERE / 'bts_aa_monthly.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f); w.writerow(['month','dom_gal_m','dom_cost_m','dom_ppg','int_gal_m','int_cost_m','int_ppg','tot_gal_m','tot_cost_m','tot_ppg']); w.writerows(rows)
print(len(rows), rows[:1], rows[-1:])
