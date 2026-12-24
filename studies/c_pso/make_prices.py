"""Build prices.csv (eklitre), gst.csv (typed from the notices and news named) and fo_prices.csv (PSO's own HSFO notices)."""
import re, html, json, pathlib, statistics as st, csv
H = pathlib.Path(__file__).resolve().parent
n = json.load(open(H / 'data/eklitre_prices.json', encoding='utf8'))['notifications']
with open(H / 'prices.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['date', 'ms', 'hsd', 'sko'])
    for d, ms, hsd, sko, *_ in n:
        if d >= '2015-12': w.writerow([d, ms, hsd, sko if sko is not None else hsd])   # no kerosene price: diesel's (frozen rule)
G = [('2015-12-01', 17, 33.5, 33.5, 'Mettis 1 Jun 2017 (diesel 33.5); petrol placeholder. Rows before July 2018 only feed the furnace-oil ratio'),
     ('2017-08-01', 23.5, 40, 40, 'Mettis 2 Aug 2017'), ('2018-01-01', 15, 27.5, 27.5, 'Profit 30 Nov 2018 gives the May 2018 rates; assumed for January to June'),
     ('2018-07-08', 12, 24, 24, 'Mettis 3 Aug 2018'), ('2018-08-01', 9.5, 22, 22, 'Mettis 3 Aug 2018'),
     ('2018-10-01', 4.5, 17.5, 17.5, 'Profit 29 Sep 2018'), ('2018-11-01', 4.5, 12, 12, 'Profit 6 and 30 Nov 2018'),
     ('2018-12-01', 8, 13, 13, 'search summary of a Dawn story (rates until January 2019); page not opened, unverified; petrol 8 before the rise also in The News (search summary)'),
     ('2019-01-01', 17, 17, 17, 'Profit 4 Jan 2019'), ('2022-03-01', 0, 0, 0, 'FBR SRO 321(I)/2022 (search summary)')]
with open(H / 'gst.csv', 'w', newline='') as f:   # where kerosene is priced as diesel (2018-2019) it carries diesel's rate
    w = csv.writer(f); w.writerow(['date', 'ms', 'hsd', 'sko', 'source']); w.writerows(G)
out = {}
for p in range(1, 13):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', (H / f'data/arch/hsfo_{p}.html').read_text(encoding='utf8', errors='replace'), flags=re.S))))
    for b in t.split('Effective From:')[1:]:
        d = b[:10]; v = [float(x.replace(',', '')) for x in re.findall(r'(?<![\d,])(\d{2,3},\d{3}\.\d\d)', b)]
        if v: out.setdefault(d, []).extend(v)
with open(H / 'fo_prices.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['date', 'price', 'places'])
    for d in sorted(d for d in out if d >= '2016'): w.writerow([d, round(st.mean(out[d]), 2), len(out[d])])
