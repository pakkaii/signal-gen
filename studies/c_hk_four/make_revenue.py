"""Revenue as first printed -> revenue_<co>.csv; fares -> yields.csv (local); Cathay's early traffic -> data/cathay_early.csv.
Every number typed here is looked up in the text of the document it is said to come from (second extractor, data/txt2; pdfplumber text as fallback); a miss stops the script. Chinese airlines on mainland accounting rules throughout, as the quarterly reports."""
import glob, pathlib, re
import pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = {}
def text(co, d, k=2):
    if (co, d, k) not in T:
        fs = sorted(glob.glob(str(H / f"data/txt{'2' if k == 2 else ''}/{co}_results_{d}_*.txt"))); assert fs, (co, d)
        T[co, d, k] = re.sub(r'\s+', ' ', ' '.join(open(f, encoding='utf-8', errors='replace').read() for f in fs))
    return T[co, d, k]
def num(co, d, s):
    p = r'(?<![\d.])' + re.escape(s) + r'(?!\d|,\d|\.\d)'; assert re.search(p, text(co, d)) or re.search(p, text(co, d, 1)), (co, d, s); return float(s.replace(',', ''))
def save(co, O):
    d = pd.DataFrame(O, columns=['quarter', 'results_date', 'actual', 'note']); d['results_date'] = pd.to_datetime(d.results_date).dt.date; assert d.quarter.is_unique and (d.actual > 0).all()
    d.to_csv(H / f'revenue_{co}.csv', index=False, float_format='%.3f'); print(co, len(d), d.quarter.iloc[0], d.quarter.iloc[-1])
def halves(co, rows, u):
    O = []
    for y, (d1, h1, *r) in rows.items():
        a = num(co, d1, h1) * u; O.append([f'{y}H1', d1, a, ''])
        if r: O.append([f'{y}H2', r[0], num(co, r[0], r[1]) * u - a, 'year less first half'])
    return O
def quarters(co, rows, u):
    """year -> (date, Q1), (date, half-year on mainland rules or None), (date, Q3, nine months), (date, year)"""
    O = []
    for y, r in rows.items():
        q1 = num(co, *r[0]) * u; O.append([f'{y}Q1', r[0][0], q1, '']); q3d, q3s, m9s = r[2]; m9 = num(co, q3d, m9s) * u
        h = num(co, *r[1]) * u if r[1][1] else m9 - num(co, q3d, q3s) * u; q3 = num(co, q3d, q3s) * u
        O += [[f'{y}Q2', r[1][0], h - q1, '' if r[1][1] else 'half-year = nine months less third quarter'], [f'{y}Q3', q3d, q3, '']]
        if abs(h + q3 - m9) > 1e-5 * m9: print(' ', co, y, 'half-year + third quarter less nine months:', round(h + q3 - m9, 1), f'({(h + q3 - m9) / q3 * 100:+.2f}% of the quarter)')
        if len(r) > 3: O.append([f'{y}Q4', r[3][0], num(co, *r[3]) * u - m9, 'year less nine months'])
    return O
C = {2010: ('20110810', '41,337', '20110309', '89,524'), 2011: ('20110810', '46,791', '20120314', '98,406'), 2012: ('20120808', '48,861', '20130313', '99,376'), 2013: ('20130814', '48,584', '20140312', '100,484'),
     2014: ('20140813', '50,840', '20150318', '105,991'), 2015: ('20150819', '50,388', '20160309', '102,342'), 2016: ('20160817', '45,683', '20170315', '92,751'), 2017: ('20170816', '45,858', '20180314', '97,284'),
     2018: ('20180808', '53,078', '20190313', '111,060'), 2019: ('20190807', '53,547', '20200311', '106,973'), 2020: ('20200812', '27,669', '20210310', '46,934'), 2021: ('20210811', '15,854', '20220309', '45,587'),
     2022: ('20220810', '18,551', '20230308', '51,036'), 2023: ('20230809', '43,593', '20240313', '94,485'), 2024: ('20240807', '49,604', '20250312', '104,371'), 2025: ('20250806', '54,309', '20260311', '116,766'), 2026: ('20260805', '68,061')}
save('cathay', halves('cathay', C, 1))
G = {2009: ('20090908', '5,948,690', '20100412', '14,069,225'), 2010: ('20100825', '9,235,733', '20110323', '20,099,388'), 2011: ('20110822', '10,537,962', '20120322', '20,964,931'), 2012: ('20120822', '11,177,331', '20130320', '24,627,913'),
     2013: ('20130822', '14,854,979', '20140319', '28,707,571'), 2014: ('20140820', '10,158,351', '20150318', '21,738,358'), 2015: ('20150819', '13,806,810', '20160322', '30,138,256'), 2016: ('20160818', '18,089,274', '20170322', '53,721,576'),
     2017: ('20170816', '39,423,646', '20180321', '92,760,718'), 2018: ('20180822', '53,708,605', '20190321', '106,595,133'), 2019: ('20190821', '47,558,617', '20200330', '97,401,248'), 2020: ('20200817', '36,819,775', '20210323', '92,113,878'),
     2021: ('20210818', '45,032,091', '20220323', '101,611,056'), 2022: ('20220818', '58,183,773', '20230321', '147,964,647'), 2023: ('20230822', '73,181,745', '20240320', '179,203,592')}
O = halves('geely', G, .001); a, b = num('geely', '20090908', '67,074') * .001, num('geely', '20100412', '4,289,037') * .001
O = [['2008H1', '20090908', a, 'comparative printed a year later'], ['2008H2', '20100412', b - a, 'comparative printed a year later']] + O
n = lambda d, s: num('geely', d, s)
c1, c3, c9 = n('20240628', '33,506'), n('20241114', '50,107'), n('20241114', '123,289'); h23, y23 = O[-2][2], n('20240320', '179,203,592') * .001; cmp = 'comparative printed a year later'
O += [['2023Q1', '20240628', c1, cmp], ['2023Q2', '20240628', h23 - c1, cmp], ['2023Q3', '20241114', c3, cmp], ['2023Q4', '20241114', y23 - c9, cmp]]
S = {2024: [('20240628', '52,315'), ('20240821', '107,305,450'), ('20241114', '167,684'), ('20250320', '240,194,270')], 2025: [('20250515', '72,495'), ('20250814', '150,284,734'), ('20251117', '239,477'), ('20260318', '345,232,201')],
     2026: [('20260429', '83,776'), ('20260817', '173,600,313'), ('20261029', '272,564')]}
for y, r in S.items():
    p = 0
    for i, (d, s) in enumerate(r): v = n(d, s) * (.001 if s.count(',') == 2 else 1); O.append([f'{y}Q{i + 1}', d, v - p, '' if i == 0 else 'year to date less the part before']); p = v
save('geely', O)
A = {2014: [('20140429', '24,418,843'), ('20140826', '49,117,301'), ('20141028', '29,794,197', '78,911,498'), ('20150326', '104,825,683')], 2015: [('20150429', '25,261,513'), ('20150827', '51,115,142'), ('20151029', '31,229,751', '82,381,027'), ('20160330', '108,929,114')],
     2016: [('20160428', '26,388,811'), ('20160830', '53,524,458'), ('20161027', '31,923,192', '85,447,650'), ('20170330', '113,963,990')], 2017: [('20170427', '28,968,982'), ('20170830', '58,154,989'), ('20171027', '34,840,798', '92,995,787'), ('20180327', '121,362,899')],
     2018: [('20180426', '31,606,754'), ('20180830', '64,242,322'), ('20181030', '38,637,773', '102,880,095'), ('20190327', '136,774,403')], 2019: [('20190425', '32,554,019'), ('20190828', '65,313,087'), ('20191030', '37,764,085', '103,077,172'), ('20200331', '136,180,690')],
     2020: [('20200429', '17,255,757'), ('20200828', '29,645,766'), ('20201030', '18,808,284', '48,454,050'), ('20210330', '69,503,749')], 2021: [('20210429', '14,580,678'), ('20210827', '37,663,803'), ('20211029', '19,793,622', '57,457,425'), ('20220330', '74,531,670')],
     2022: [('20220428', '12,917,577'), ('20220830', '23,952,653'), ('20221028', '18,135,912', '42,088,565'), ('20230330', '52,897,584')], 2023: [('20230426', '25,067,711'), ('20230830', '59,613,193'), ('20231026', '45,863,652', '105,476,845'), ('20240328', '141,100,234')],
     2024: [('20240426', '40,065,742'), ('20240829', '79,520,332'), ('20241030', '48,629,587', '128,149,919'), ('20250327', '166,698,880')], 2025: [('20250429', '40,023,324'), ('20250828', '80,757,434'), ('20251030', '49,068,750', '129,826,184'), ('20260326', '171,484,646')],
     2026: [('20260429', '44,536,441'), ('20260830', '89,267,620'), ('20261029', '51,695,064', '140,962,684')]}
save('airchina', quarters('airchina', A, .001))
E = {2014: [('20140429', '21,798'), ('20140829', '42,591'), ('20141029', '26,144', '68,735'), ('20150327', '89,746')], 2015: [('20150429', '22,393'), ('20150814', '44,311'), ('20151027', '27,652', '71,963'), ('20160330', '93,844')],
     2016: [('20160428', '23,534'), ('20160830', '46,332'), ('20161027', '29,076', '75,408'), ('20170330', '98,560')], 2017: [('20170427', '24,536'), ('20170829', '48,020'), ('20171026', '29,485', '77,505'), ('20180329', '101,721')],
     2018: [('20180426', '26,753'), ('20180830', '54,422'), ('20181026', '33,456', '87,878'), ('20190329', '114,930')], 2019: [('20190429', '30,053'), ('20190830', '58,784'), ('20191029', '34,616', '93,400'), ('20200331', '120,860')],
     2020: [('20200429', '15,454'), ('20200828', '25,129'), ('20201030', '17,171', '42,300'), ('20210330', '58,639')], 2021: [('20210429', '13,395'), ('20210830', '34,710'), ('20211029', '17,791', '52,501'), ('20220330', '67,127')],
     2022: [('20220429', '12,665'), ('20220830', '19,354'), ('20221030', '16,496', '35,850'), ('20230330', '46,111')], 2023: [('20230428', '22,261'), ('20230830', '49,425'), ('20231027', '36,113', '85,538'), ('20240328', '113,741')],
     2024: [('20240429', '33,189'), ('20240830', '64,199'), ('20241030', '38,386', '102,585'), ('20250328', '132,120')], 2025: [('20250429', '33,406'), ('20250829', '66,822'), ('20251030', '39,592', '106,414'), ('20260330', '139,941')],
     2026: [('20260429', '37,060'), ('20260830', '74,234'), ('20261030', '42,832', '117,066')]}
save('eastern', quarters('eastern', E, 1))
# fares
Y = []; first = lambda s: [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*\.?\d*', s)]
def tlines(co, d): return [l.strip() for f in sorted(glob.glob(str(H / f'data/txt/{co}_results_{d}_*.txt'))) for l in open(f, encoding='utf-8')]
for y in range(2012, 2026):
    if y in C: Y.append(['cathay', y, C[y][2], *[None] * 3, next(float(m[1]) for m in [re.search(r'Cargo (?:and mail )?yield (?:\*\* )?HK\$ (\d\.\d\d)', text('cathay', C[y][2], 1))]), float(re.search(r'Passenger yield HK cents (\d+\.\d)', text('cathay', C[y][2], 1))[1])])
V = pd.read_csv(H / 'data/china_rows.csv', dtype={'date': str}); V = V[(V.company == 'airchina') & (V.block == 'rpk')]; rp = {(m[:4], r): t for m, r, t in zip(V[V.date.str[4:6] == '01'].date, V[V.date.str[4:6] == '01'].region, V[V.date.str[4:6] == '01'].ytd)}
pc = {(m[:4], r): t for m, r, t in zip(V[V.date.str[4:6] == '01'].date, V[V.date.str[4:6] == '01'].region, V[V.date.str[4:6] == '01'].ytd_yoy)}
for y in range(2015, 2026):
    d = A[y][3][0]; L = tlines('airchina', d); i = next(i for i, l in enumerate(L) if re.match('AIR PASSENGER REVENUE CONTRIBUTED', l, re.I)); B = L[i:i + 18]; g = lambda p: first(next(l[re.match(p, l).end():] for l in B if re.match(p, l)))[0] / 1000
    dom, reg, tot = g('(?:Mainland China|Chinese Mainland)'), g(r'(?:Hong Kong|(?:and )?Taiwan, China)[^\d]*(?=\d)'), g('Total'); own = lambda r: first(' '.join(L[j + ['Total', 'International', 'Domestic', 'Regional'].index(r):][:2 if r == 'Regional' else 1]))[0]
    j = next((j for j, l in enumerate(L) if re.match(r'RPK \(million\)', l)), None)      # traffic as printed in the same results (2018 on); before that, the December notice
    k = own if j is not None else lambda r: rp[str(y + 1), r] if (str(y + 1), r) in rp else rp[str(y + 2), r] / (1 + pc[str(y + 2), r] / 100)
    t = re.search(r'Yield per RPK \(RMB\) (\d\.\d+)', text('airchina', d, 1))[1]; assert abs(tot / k('Total') / float(t) - 1) < .001 and abs((k('Domestic') + k('Regional') + k('International')) / k('Total') - 1) < .001, (y, tot / k('Total'), t)
    Y.append(['airchina', y, d, dom / k('Domestic'), reg / k('Regional'), (tot - dom - reg) / k('International'), float(re.search(r'[Yy]ield per RFTK \(RMB\) (\d\.\d+)', text('airchina', d, 1))[1]), None])
for y in range(2015, 2026):
    d = E[y][3][0]; L = tlines('eastern', d); i = next(i for i, l in enumerate(L) if re.match(r'Passenger ?[-–—]? ?kilomet\w+ yield', l)); B = L[i:i + 9]; g = lambda p: first(next(l for l in B if re.match(r'\W*' + p, l)))[0]
    j = next(j for j, l in enumerate(L) if re.match(r'Freight tonne ?[-–—]? ?kilomet\w+ yield', l)); f = next(x for l in L[j:j + 4] for x in re.findall(r'(?<!\d)\d\.\d{3}(?!\d)', l))
    Y.append(['eastern', y, d, g('Domestic'), g('Regional'), g('International'), float(f), None])
U = pd.DataFrame(Y, columns='company year public dom reg intl cargo pax'.split()); U['public'] = pd.to_datetime(U.public).dt.date; U.to_csv(H / 'yields.csv', index=False, float_format='%.4f'); print(U.round(4).to_string())
# Cathay, first halves of 2012 and 2011 (interim results of 8 August 2012): passenger traffic = seats offered x share filled; cargo traffic = tonne-kilometres offered to cargo x share filled
t = '20120808'; q = lambda s: num('cathay', t, s); e = pd.DataFrame([['2012H1', q('65,351') * q('80.1') * 10, q('6,729') * q('64.3') * 10], ['2011H1', q('61,136') * q('79.3') * 10, q('7,031') * q('68.4') * 10]], columns=['half', 'rpk', 'cargo'])
e.to_csv(H / 'data/cathay_early.csv', index=False); c = pd.read_csv(H / 'data/cathay_rows.csv').set_index('half').loc['2013-06']; print(e); assert abs(e.rpk[0] / (c.rpk / (1 + c.rpk_pct / 100)) - 1) < .002 and abs(e.cargo[0] / (c.cargo / (1 + c.cargo_pct / 100)) - 1) < .002      # agrees with the June 2013 notice's year-ago
