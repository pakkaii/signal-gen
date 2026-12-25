"""Kuehne+Nagel's own dated results releases and the interim accounts attached to them (newsroom.kuehne-nagel.com; its robots file
allows these pages; the site shows no terms of use). Signal only. The file server a.storyblok.com refused its robots file (403): not used."""
import csv, re, html, net
B = 'https://newsroom.kuehne-nagel.com'
S = {'2014Q3': 'kuehne--nagel-improves-results-further', '2014Q4': 'ambitious-targets-met--new-record-result',
'2015Q1': 'earnings-for-the-period-improved-despite-changes-in-currency-relations', '2015Q2': 'strong-profitability-confirmed', '2015Q3': 'growing-profits', '2015Q4': 'continued-success',
'2016Q1': 'positive-momentum-carried-into-2016', '2016Q2': 'leveraging-volume-for-profit', '2016Q3': 'success-continues', '2016Q4': 'kuehne--nagel-group-in-good-shape',
'2017Q1': 'strong-start-into-the-2017-business-year', '2017Q2': 'strong-growth-with-solid-results', '2017Q3': 'increased-dynamics-in-volumes-and-results', '2017Q4': 'integrated-business-model-leads-to-good-results',
'2018Q1': 'a-good-start-into-2018', '2018Q2': 'successful-first-half-of-the-year--strong-increase-in-net-turnover-ebit-and-earnings-for-the-period', '2018Q3': 'success-continues-in-2018', '2018Q4': 'kuehne--nagel-increases-annual-results',
'2019Q1': 'kuehne--nagel-continues-to-grow', '2019Q2': 'high-level-result-in-a-tough-environment', '2019Q3': 'kuehne--nagel-results-greatly-improvedn', '2019Q4': 'once-again-kuehne--nagel-improves-result-in-2019',
'2020Q1': 'first-quarter-of-2020-kuehne--nagel-resilient-in-the-face-of-crisis', '2020Q2': 'first-half-of-2020-kuehnenagel-manages-the-crisis-successfully', '2020Q3': 'kuehnenagel-with-higher-profit-in-the-third-quarter-of-2020', '2020Q4': 'kuehnenagel-successfully-navigates-crisis-in-2020',
'2021Q1': 'kuehnenagel-marks-a-strong-start-to-2021', '2021Q2': 'kuehnenagel-more-than-doubles-earnings-in-the--first-half-of-2021', '2021Q3': 'excellent-business-performance--continues-in-q3-2021', '2021Q4': 'kuehnenagel-with-remarkably-strong-performance-in-2021',
'2022Q1': 'strong-first-quarter-2022-for-kuehnenagel', '2022Q2': 'strong-first-half-of-2022-achieved-in-all-business-units', '2022Q3': 'strong-earnings-growth-continues-in-2022', '2022Q4': 'kuehnenagel-reports-very-strong-2022-result',
'2023Q1': 'efficiency-increase-alongside-volume-reduction-in-the-first-quarter-of-2023', '2023Q2': 'very-good-result-in-the-first-half-of-2023', '2023Q3': 'kuehnenagel-delivers-a-good-performance-in-third-quarter-2023', '2023Q4': 'kuehnenagel-with-a-good-2023-result',
'2024Q1': 'first-quarter-of-2024-earnings-down-with-cost-measures-intensified', '2024Q2': 'efficiency-gains-at-kuehnenagel-in-the-first-half-of-2024', '2024Q3': 'kuehnenagels-earnings-grow-in-the-third-quarter-2024', '2024Q4': 'kuehnenagel-profitability-normalised-at-a-high-level-in-2024',
'2025Q1': 'kuehnenagel-positive-start-to-2025', '2025Q2': 'kuehnenagel-gains-market-share-in-first-half-of-2025-in-sea-and-air-logistics', '2025Q3': 'cost-reduction-measures-at-kuehnenagel-to-mitigate-challenging-market-environment', '2025Q4': 'kuehnenagel-reports-solid-earnings-in-2025',
'2026Q1': 'kuehnenagel-q1-2026-results-beat-expectations', '2026Q2': 'kuehnenagel-reports-strong-second-quarter-2026', '2026Q3': 'kuehnenagel-significantly-improves-profitability--in-third-quarter-of-2026'}
if __name__ == '__main__':
    rows = []
    for q, s in S.items():
        if not s: print(q, 'no address yet'); continue
        p = net.DATA / f'kn/{q}.html'
        st, h, b = net.fetch(f'{B}/{s}/', p); t = b.decode('utf-8', 'replace')
        L = {}
        for u, n in re.findall(r'<a[^>]+href="([^"]*/download/[^"]+)"[^>]*>(.*?)</a>', t, re.S): L.setdefault(html.unescape(u), re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', html.unescape(n))).strip())
        pick = [u for u, n in L.items() if re.search(r'condensed|financial.?statement|interim|consolidated', u + n, re.I) and not re.search(r'german|konsolid|verk', u + n, re.I) and u.lower().endswith('pdf')]
        d = re.search(r'(\d{1,2})\s*(January|February|March|April|May|June|July|August|September|October|November|December)\s*(20\d\d)\s*\|', re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', t)))
        r2 = None
        if pick: u = pick[0]; r2 = net.fetch(u if u.startswith('http') else B + u, net.DATA / f'kn/{q}.pdf')[0]
        print(q, st, d and d.group(0), r2, pick[:1] or list(L.items()), flush=True)
