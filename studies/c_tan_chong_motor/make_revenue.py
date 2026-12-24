"""Group revenue by quarter (RM m) as read from MIDF's results reviews (tables.py prints the rows). Writes revenue.csv and checks the sums.
how: own = the quarter's own review; next = a later review's comparison column; derived = from printed growth and the year's total."""
import pathlib, re, pandas as pd
H = pathlib.Path(__file__).resolve().parent
T = '''2013Q1 1436.3 derived 2013-05-31 Tan-Chong_1QFY14 1260.2 is 12.26% lower than a year ago
2013Q2 1140.2 derived 2013-08-31 TCM_3QFY14 year 5198.5 less the other three quarters; the 2Q14 review's -4.7% gives 1141.2
2013Q3 1268 next 2013-11-30 TCM_3QFY14
2013Q4 1354 next 2014-02-28 Tan-Chong_4QFY14
2014Q1 1260.2 own - Tan-Chong_1QFY14
2014Q2 1087.6 own - TCM_2QFY14
2014Q3 1149 own - TCM_3QFY14
2014Q4 1264 own - Tan-Chong_4QFY14
2015Q1 1569 own - Tan-Chong_1QFY15
2015Q2 1263.7 own - Tan-Chong_2QFY15
2015Q3 1373.6 own - Tan-Chong_3QFY15
2015Q4 1510.3 own - Tan-Chong_4Q15
2016Q1 1465.1 next 2016-05-31 Tan-Chong-2Q16
2016Q2 1374.0 own - Tan-Chong-2Q16
2016Q3 1398.6 own - Tan-Chong-3Q16
2016Q4 1273.0 next 2017-02-28 Tan-Chong-1Q17
2017Q1 995.7 own - Tan-Chong-1Q17
2017Q2 1196.4 own - TCM_280817
2017Q3 1073.3 next 2017-11-30 TCM-4Q17
2017Q4 1076.0 own - TCM-4Q17
2018Q1 1034.6 own - TCM-1Q18
2018Q2 1088.3 own - TCM-2Q18
2018Q3 1568.4 own - TCM-3Q18
2018Q4 1166.8 own - TCM-4Q18
2019Q1 1080.6 own - TCM-1Q19
2019Q2 1066.7 own - TCM-2Q19
2019Q3 1050.6 own - TCM-3Q19
2019Q4 974.6 own - TCM-4Q19
2020Q1 734.3 own - TCM-Weak-Start-MIDF-220620
2020Q2 512.9 own 2020-08-25 TCM-2Q20
2020Q3 964.5 own - TCM-3Q20
2020Q4 747.9 own - TCM-4Q20
2021Q1 593.1 own - TCM-1Q21
2021Q2 638.0 next 2021-08-31 TCM-2Q22
2021Q3 439.3 next 2021-11-30 03_01_22_Equity-Automotive-TCM-4Q21
2021Q4 866.9 own - 03_01_22_Equity-Automotive-TCM-4Q21
2022Q1 769.3 own - TCM-1Q22
2022Q2 814.3 own 2022-08-29 TCM-2Q22
2022Q3 729.9 own - TCM-3Q22
2022Q4 738.8 own - TCM-4Q22
2023Q1 619.9 own - Tan_Chong_Motor-1Q23
2023Q2 619.2 own - TCM-2Q23
2023Q3 649.8 own - tcm-3q23
2023Q4 643.8 own - tan_chong_motor-4q23
2024Q1 563.7 own - tan_chong-1q24
2024Q2 545.1 own - tan_chong-2q24
2024Q3 462.7 own - tan_chong-3q24
2024Q4 511.2 own - tan_chong-4q24
2025Q1 553.0 own - tan_chong-1q25
2025Q2 538.8 own - tan_chong-2q25
2025Q3 530.5 own - tan_chong-3q25
2025Q4 487.3 own - tan_chong-4q25
2026Q1 457.8 own - tan_chong-1q26
2026Q2 471.9 own - tan_chong-2q26
2026Q3 457.3 own - tan_chong-3q26'''
R = []; TX = {f.stem: f.read_text(encoding='utf-8') for f in (H / 'data/text').glob('*.txt')}
for l in T.splitlines():
    q, v, how, d, src, *note = l.split(' ', 5); hit = [k for k in TX if k.startswith(src)]; assert len(hit) == 1, (src, hit); k = hit[0]
    if how != 'derived':      # the printed figure must stand on a revenue line of that review
        v_ = float(v); forms = {f'{v_:,.1f}', f'{v_:.1f}', f'{v_:,.0f}'}; assert any(any(re.search(r'(?<![\d,.])' + re.escape(x) + r'(?![\d])', ln) for x in forms) for ln in TX[k].split('\n') if re.match(r'\s*(Total )?[Rr]evenue', ln)), l
    if d == '-':
        m = re.search(r'(\d\d)(\d\d)(\d\d)(?:_\d)?$', k); pub = pd.Timestamp(2000 + int(m[3]), int(m[2]), int(m[1])); d = (pub - pd.offsets.BDay(1)).date().isoformat()
    R.append(dict(quarter=q, actual=float(v), results_date=d, how=how, source=k))
R = pd.DataFrame(R); assert list(R.quarter) == [str(p) for p in pd.period_range('2013Q1', '2026Q3', freq='Q')]
R.to_csv(H / 'revenue.csv', index=False)
Y = {2013: 5198.5, 2014: 4760.6, 2015: 5716.7, 2016: 5510.7, 2017: 4341.2, 2018: 4858.2, 2019: 4172.4, 2020: 2959.6, 2021: 2537.3, 2022: 3052.2, 2023: 2532.7, 2024: 2082.7, 2025: 2109.5}
for y, t in Y.items(): s = R[R.quarter.str[:4] == str(y)].actual.sum(); print(y, round(s, 1), 'printed', t, 'difference', round(s - t, 1)); assert abs(s - t) < 1.5
e = pd.PeriodIndex(R.quarter, freq='Q').end_time.normalize(); g = (pd.to_datetime(R.results_date) - e).days if False else (pd.to_datetime(R.results_date).values - e.values).astype('timedelta64[D]').astype(int); print('days from quarter end to results:', sorted(g)); print(R.how.value_counts().to_dict())
