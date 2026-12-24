"""Quarterly revenue (RMB million, as first printed) -> revenue.csv, and the passenger-vehicle share -> shares.csv.
Every number typed here is looked up in the text of the document it is said to come from; a miss stops the script. Q = printed quarter, C = printed year to date."""
import csv, pathlib, re
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; DOC = pd.read_csv(H / 'documents.csv', dtype=str); BASE = 'https://www1.hkexnews.hk'
def find(d, s):
    """page of the printed number, link"""
    r = DOC[(DOC.date == d) & DOC.kind.isin(['results', 'quarterly'])]; assert len(r) == 1, (d, len(r)); r = r.iloc[0]; f = H / 'data/txt' / (r.file.replace('/', '_')[:-4] + '.txt'); pg = 0
    for l in f.read_text(encoding='utf-8').split('\n'):
        if l.startswith('#### page'): pg = int(l.split()[-1])
        elif re.search(r'(?<![\d,.])' + re.escape(s) + r'(?![\d,]|\.\d)', l) and re.search('revenue|total', l, re.I): return pg, BASE + r.link
    raise SystemExit(f'not found: {d} {s}')
Y = {}   # year: Q1, half-year, nine months, year: (document date, printed)
Y[2011] = [('2012-04-27', '2,708,808,019'), ('2012-08-27', '5,187,907'), ('2012-10-31', '7,638,782,749'), ('2012-03-30', '10,984,273')]
Y[2012] = [('2012-04-27', '2,427,613,153'), ('2012-08-27', '5,481,982'), ('2012-10-31', '8,649,561,928'), ('2013-03-28', '12,963,860')]
Y[2013] = [('2013-04-25', '4,016,919,125'), ('2013-08-30', '8,247,265'), ('2013-10-30', '12,431,769,061'), ('2014-03-27', '18,824,199')]
Y[2014] = [('2014-04-28', '4,750,406,649'), ('2014-08-26', '10,766,397'), ('2014-10-28', '15,644,191,564'), ('2015-03-26', '22,375,934')]
Y[2015] = [('2015-04-27', '5,395,314,823'), ('2015-08-28', '11,449,667'), ('2015-10-30', '18,953,812,561'), ('2016-03-29', '29,418,223')]
Y[2016] = [('2016-04-27', '10,144,337,691'), ('2016-08-28', '21,429,106'), ('2016-10-30', '34,387,204,454'), ('2017-03-31', '49,417,676')]
Y[2017] = [('2017-04-28', '16,884,710,478'), ('2017-08-24', '34,765,443'), ('2017-10-26', '51,631,428,553'), ('2018-03-29', '71,574,939')]
Y[2018] = [('2018-04-26', '19,453,976,078'), ('2018-08-24', '37,200,307'), ('2018-10-29', '53,508,407,518'), ('2019-03-31', '72,379,779')]
Y[2019] = [('2019-04-29', '14,374,359,901'), ('2019-08-30', '28,351,459'), ('2019-10-29', '43,031,133,430'), ('2020-03-31', '59,704,322')]
Y[2020] = [('2020-04-28', '10,877,703,889'), ('2020-08-28', '25,641,584'), ('2020-10-29', '43,148,693,478'), ('2021-03-25', '63,156,985')]
Y[2021] = [('2021-04-29', '16,023,651,985'), ('2021-08-30', '34,571,754'), ('2021-10-29', '55,512,643,098'), ('2022-03-30', '75,675,765')]
Y[2022] = [('2022-04-27', '23,267,750,729'), ('2022-08-30', '48,688,649'), ('2022-10-27', '80,367,012,640'), ('2023-03-29', '110,006,437')]
Y[2023] = [('2023-04-28', '26,556,723,915'), ('2023-08-25', '61,911,005'), ('2023-10-26', '98,182,005,108'), ('2024-03-28', '129,706,167')]
Y[2024] = [('2024-04-26', '21,566,434,255'), ('2024-08-30', '46,255,051'), ('2024-10-30', '74,740,864,914'), ('2025-03-28', '107,783,807')]
Y[2025] = [('2025-04-25', '19,879,060,566'), ('2025-08-29', '42,610,941'), ('2025-10-24', '66,928,657,602'), ('2026-03-27', '96,542,390')]
Y[2026] = [('2026-04-29', '20,228,702,898'), ('2026-08-28', '46,500,339'), ('2026-10-30', '75,155,601,295')]
# The Shanghai (Chinese) version came out up to two days before the English one: dates of the Chinese filings on HKEXnews, or Quartr's event date
EARLY = {'2012-10-31': '2012-10-30', '2013-08-30': '2013-08-29', '2016-03-29': '2016-03-28', '2016-08-28': '2016-08-26', '2016-10-30': '2016-10-29', '2017-03-31': '2017-03-30', '2017-08-24': '2017-08-23', '2019-03-31': '2019-03-29'}
O = []
for y, c in Y.items():
    prev = 0.
    for i, (d, s) in enumerate(c):
        pg, link = find(d, s); v = float(s.replace(',', '')) / (1e6 if len(s) > 11 else 1e3); assert v > prev, (y, i)
        O.append(dict(period=f'{y}Q{i + 1}', value=round(v - prev, 3), unit='RMB million', release_date=EARLY.get(d, d), english_date=d, printed=s, printed_period=['Q1', 'half-year', 'nine months', 'year'][i], page=pg, link=link, note='comparative printed a year later' if y == 2011 and i < 3 else '')); prev = v
d = pd.DataFrame(O); d.to_csv(H / 'revenue.csv', index=False)
# printed third-quarter figures (total line) against the difference
for y, s in {2012: ('2012-10-31', '3,167,579,946'), 2014: ('2014-10-28', '4,877,794,818'), 2015: ('2015-10-30', '7,504,145,420'), 2016: ('2016-10-30', '12,958,098,582'), 2017: ('2017-10-26', '16,865,985,637'), 2018: ('2018-10-29', '16,308,101,046'), 2019: ('2019-10-29', '14,679,674,415'), 2020: ('2020-10-29', '17,507,109,578')}.items():
    find(*s); a = float(s[1].replace(',', '')) / 1e6; b = d.set_index('period').value[f'{y}Q3']; print(y, 'Q3 printed less difference:', round(a - b, 3))
S = [('2016-03-29', '175.33', '294.18'), ('2016-08-28', '150.94', '214.29'), ('2017-03-31', '334.00', '494.18'), ('2017-08-24', '250.70', '347.65'), ('2018-03-29', '502.01', '715.75'), ('2018-08-24', '266.00', '372.00'), ('2019-03-31', '503.76', '723.80'), ('2019-08-30', '168.39', '283.51'), ('2020-03-31', '360.39', '597.04'), ('2020-08-28', '149.09', '256.42'), ('2021-03-25', '379.38', '631.57'), ('2021-08-30', '211.58', '345.72'), ('2022-03-30', '491.80', '756.76'), ('2022-08-30', '331.52', '486.89'), ('2023-03-29', '786.72', '1,100.06'), ('2023-08-25', '459.89', '619.11'), ('2024-03-28', '940.15', '1,297.06'), ('2024-08-30', '305.79', '462.55'), ('2025-03-28', '789.34', '1,077.84'), ('2025-08-29', '243.90', '426.11'), ('2026-03-27', '676.22', '965.42'), ('2026-08-28', '311.74', '465.00')]
O = []
for dt, a, b in S:
    r = DOC[(DOC.date == dt) & (DOC.kind == 'results')].iloc[0]; T = (H / 'data/txt' / (r.file.replace('/', '_')[:-4] + '.txt')).read_text(encoding='utf-8').split('\n'); pg = 0; got = None
    for i, l in enumerate(T):
        if l.startswith('#### page'): pg = int(l.split()[-1])
        if re.search(r'(^|\s)' + re.escape(a) + r'\s', l) and 'Passenger vehicles' in l + ' '.join(T[i + 1:i + 2]) and any(re.search(r'(^|\s)' + re.escape(b) + r'\s', x) for x in T[i:i + 12]): got = got or pg
    assert got, dt; x = d[d.english_date == dt].iloc[0]; tot = float(b.replace(',', '')) * 100; assert abs(tot / (float(x.printed.replace(',', '')) / 1e3) - 1) < 2e-4, (dt, tot, x.printed)
    O.append(dict(public=dt, passenger=a.replace(',', ''), total=b.replace(',', ''), unit='RMB 100 million', page=got, link=BASE + r.link))
s = pd.DataFrame(O); s.to_csv(H / 'shares.csv', index=False); print(len(d), 'quarters;', len(s), 'shares, from', (s.passenger.astype(float) / s.total.astype(float)).round(3).min(), 'to', (s.passenger.astype(float) / s.total.astype(float)).round(3).max())
