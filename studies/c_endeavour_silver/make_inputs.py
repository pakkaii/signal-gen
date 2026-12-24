"""Types the figures read into revenue.csv and ounces.csv, then checks them against the printed year totals. No prices here.
how: Q = page read in Quartr; X = search excerpt of the company's release (SEC exhibit, page not opened); D = worked out by subtraction from printed totals."""
import csv
QD = 'https://web.quartr.com/m/documents/'; SEC = 'https://www.sec.gov/Archives/edgar/data/1277866/'
# quarter, revenue, results date, basis, how, link or filing number, page or note, silver sold, gold sold
A = '''2014Q1|53.0|2014-05-13|gross|X|000110262414000770||1537665|16445
2014Q2|54.8|2014-08-12|gross|X|000119907314000318|filing number from the SEC list|1774302|14612
2014Q3|40.5|2014-11-10|gross|D|2736927|year 196.9 less the other three; the 2015Q3 release says +5% to 42.7, which fits|1227466|13631
2014Q4|48.6|2015-03-05|gross|Q|2736927|p2|2000253|13635
2015Q1|51.1|2015-05-06|gross|X|000110262415000723||1861975|15799
2015Q2|47.7|2015-08-06|gross|X|000110262415001232||1912595|13797
2015Q3|42.7|2015-11-02|gross|X|000110262415001617||1844556|14599
2015Q4|42.7|2016-03-04|gross|Q|2642593|p2, p5|1682572|15255
2016Q1|41.5|2016-05-05|gross|X|000110262416002690||1511319|15255
2016Q2|44.5|2016-08-03|gross|X|000110262416003197||1493790|15364
2016Q3|42.1|2016-11-03|gross|X|000110262416003569||1200467|14228
2016Q4|28.7|2017-03-02|gross|Q|2642469|p2|946456|11004
2017Q1|36.4|2017-05-03|gross|X|000110262417000239||1235594|11290
2017Q2|32.7|2017-08-03|gross|X|000110262417000327||988821|12294
2017Q3|39.8|2017-11-02|gross|X|000117184317006520||1275922|13759
2017Q4|41.6|2018-02-26|gross|Q|2642689|p2, p5|1392518|14117
2018Q1|40.3|2018-05-03|gross|X|000117184318003403||1406143|12674
2018Q2|38.8|2018-08-02|gross|X|000117184318005643||1258617|13800
2018Q3|37.6|2018-10-31|gross|X|000117184318007385||1532097|13025
2018Q4|33.8|2019-02-25|gross|Q|2642261|p2|1264340|11819
2019Q1|29.1|2019-05-06|gross|X|000117184319002965||1069385|9559
2019Q2|29.4|2019-08-08|gross|X|000117184319005283||1100065|9416
2019Q3|28.6|2019-11-05|gross|D|2642222|year 121.7 less the other three; the 2019Q3 release says -24% on 37.6, which fits; ounces seen in the early release|835045|9373
2019Q4|34.6|2020-02-24|gross|Q|2642222|p5|1050157|10803
2021Q3|34.6|2021-11-09|net|Q|136290|p2, as the year-ago column of 2022Q3|699539|9925
2021Q4|48.5|2022-03-10|net|Q|139045|p2, as the year-ago column of 2022Q4|1413699|8715
2022Q1|57.7|2022-05-11|net|D|201003|p2, first half of 2022 less 2022Q2|1717768|8381
2022Q2|30.8|2022-08-09|net|Q|201003|p2, as the year-ago column of 2023Q2|602894|9792
2022Q3|39.7|2022-11-08|net|Q|136290|p2|1327325|8852
2022Q4|82.0|2023-03-02|net|Q|139045|p2|2816882|11843
2023Q1|55.5|2023-05-10|net|Q|369014|p2, as the year-ago column of 2024Q1|1667408|9126
2023Q2|50.0|2023-08-08|net|Q|201003|p2|1299672|9883
2023Q3|49.5|2023-11-07|net|Q|259380|p2|1370032|8760
2023Q4|50.5|2024-03-11|net|Q|334879|p2|1332648|9417
2024Q1|63.7|2024-05-09|net|Q|369014|p2|1756094|10880
2024Q2|58.3|2024-08-01|net|Q|409258|p2|1217569|9887
2024Q3|53.4|2024-11-05|net|Q|2736854|p2|1017392|9412
2024Q4|42.2|2025-03-11|net|Q|1866264|p2|654519|8343
2025Q1|63.5|2025-05-13|net|Q|1940529|p2|1223684|8538
2025Q2|85.3|2025-08-13|net|Q|2075548|p2, from operations; 3.3 of Terronera before its start is apart|1455680|7706
2025Q3|111.4|2025-11-07|net|Q|2248913|p2, from operations; 31.5 of Terronera before its start is apart|1762484|7478
2025Q4|172.6|2026-02-27|net|Q|2946466|p2|1879936|12614
2026Q1|209.7|2026-05-06|net|Q|3293038|p2|1642220|10942
2026Q2|212.1|2026-07-29|net|Q|3668059|p2|2054108|10823
2026Q3|184.5|2026-11-09|net|Q|3923911|p2|1900368|9499'''
# quarter, early release filed, silver, gold (blank = not seen there), seen, filing number, note
B = '''2015Q1|2015-04-08||||000110262415000542|sold ounces not seen in the excerpts
2015Q2|2015-07-09|1912595|13797|excerpt|000110262415001087|
2015Q3|2015-10-08|1844556|14599|excerpt|000110262415001549|
2015Q4|2016-01-12|1682572|15255|excerpt|000110262416001933|gold seen as the year total, 59,450; quarter = year less the three quarters already printed
2016Q1|2016-04-08|1511319|15255|excerpt|000110262416002514|
2016Q2|2016-07-11|1493790|15364|excerpt|000110262416003083|
2016Q3|2016-10-11|1200466|14228|excerpt|000110262416003460|
2016Q4|2017-01-10|946456|11004|excerpt|000110262417000012|
2017Q1|2017-04-11|1235594|11290|excerpt|000110262417000206|
2017Q2|2017-07-12|988821|12294|excerpt|000110262417000315|silver from a copy of the release, gold from the SEC exhibit
2017Q3|2017-10-10|1275922||silver only|000117184317005979|gold not seen in the excerpts
2017Q4|2018-01-10|1392518|14117|excerpt|000117184318000276|
2018Q1|2018-04-09||||000117184318002586|sold ounces not seen in the excerpts
2018Q2|2018-07-10||||000117184318005115|excerpt gives them but does not say from which of two releases
2018Q3|2018-10-11|1532097|13025|excerpt|000117184318006944|
2018Q4|2019-01-10|1264340|11819|excerpt|000117184319000218|
2019Q1|2019-04-11|1069385|9559|excerpt|000117184319002353|silver from a German copy of the release, gold from the SEC exhibit
2019Q2|2019-07-10||||000117184319004494|sold ounces not seen in the excerpts
2019Q3|2019-10-09|835045|9373|excerpt|000117184319006419|
2019Q4|2020-01-10|1050157|10803|excerpt||marketscreener and goldseiten copies in search
2022Q2|2022-07-08|602894|9792|copy|134407|Quartr p1, p3
2022Q3|2022-10-11||||000117184322006535|not looked for
2022Q4|2023-01-10||||000117184323000172|not looked for
2023Q1|2023-04-10|||||not looked for
2023Q2|2023-07-11|||||not looked for
2023Q3|2023-10-11|||||not looked for
2023Q4|2024-01-09||||000117184324000146|not looked for
2024Q1|2024-04-09|1756094|10880|excerpt|000117184324001909|
2024Q2|2024-07-09|1217569|9887|excerpt|000117184324003849|
2024Q3|2024-10-08|1017392|9412|excerpt|000117184324005556|
2024Q4|2025-01-10|654519|8343|excerpt|000117184325000141|from a news summary of the January release
2025Q1|2025-04-09|1223684|8538|excerpt|000117184325002097|
2025Q2|2025-07-08|1477197|7706|excerpt|000117184325004358|21,517 oz more silver than the results release
2025Q3|2025-10-08|1762484|7478|excerpt|000117184325006340|
2025Q4|2026-01-08|1879937|12614|excerpt|000117184326000131|
2026Q1|2026-04-08|1642220|10942|excerpt|000117184326002318|
2026Q2|2026-07-08|2086717|10823|excerpt|000117184326004526|32,609 oz more silver than the results release
2026Q3|2026-10-08|1900368|9499|excerpt|000117184326006526|'''
a = [l.split('|') for l in A.split('\n')]; b = {l.split('|')[0]: l.split('|') for l in B.split('\n')}
doc = lambda s: '' if not s else QD + s if len(s) < 10 else SEC + s
with open('revenue.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow('quarter,revenue,unit,results_date,basis,how,link,page_or_note'.split(','))
    for r in a: w.writerow([r[0], r[1], 'US$ million', r[2], r[3], r[4], doc(r[5]), r[6]])
with open('ounces.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow('quarter,early_date,early_ag,early_au,early_seen,ag,au,early_link,note'.split(','))
    for r in a:
        e = b.get(r[0], [r[0], '', '', '', '', '', 'before the test']); w.writerow([r[0], e[1], e[2], e[3], e[4] or 'no', r[7], r[8], doc(e[5]), e[6]])
Y = {2014: (196.9, 6539686, 58323), 2015: (183.6, 7301698, 59450), 2016: (156.8, 5152031, 55851), 2017: (150.5, 4892855, 51460), 2018: (150.5, 5461197, 51318), 2019: (121.7, 4054652, 39151),
     2022: (210.2, 6464869, 38868), 2023: (205.5, 5669760, 37186), 2024: (217.6, 4645574, 38522), 2025: (432.8, 6321785, 36336)}
for y, t in Y.items():
    k = [r for r in a if r[0][:4] == str(y)]; s = (round(sum(float(r[1]) for r in k), 1), sum(int(r[7]) for r in k), sum(int(r[8]) for r in k)); print(y, 'quarters', s, 'printed year', t, 'gap', tuple(round(p - q, 1) for p, q in zip(s, t)))
for r in a:
    e = b.get(r[0])
    if e and e[2] and e[3]:
        d = int(e[2]) - int(r[7]), int(e[3]) - int(r[8])
        if any(d): print(r[0], 'early less final ounces', d)
