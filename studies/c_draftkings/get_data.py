"""Downloads, one request at a time (10 s apart per host, research-script/1.0); stops at any refusal (401/403/429), never retries.
1 New York: DraftKings and Rush Street Interactive weekly mobile sports wagering Excel files (gaming.ny.gov; disclaimer has no rule against scripts).
2 New Jersey: Division of Gaming Enforcement monthly press releases Jan 2022 - Nov 2026 (nj.gov; legal statement has no rule against scripts).
3 Massachusetts: Gaming Commission monthly revenue reports listed on its revenue and archive pages (massgaming.com; no terms page found).
4 Ohio: Casino Control Commission sports gaming reports found by web search (dam.assets.ohio.gov; no terms page found).
5 SEC: companyconcept revenue and submissions (data.sec.gov) for DraftKings (new and old CIK) and Rush Street Interactive."""
import calendar, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8')
D = net.DATA
log = []


def get(url, dest):
    s, h, b = net.fetch(url, dest)
    lm = next((v for k, v in h.items() if k.lower() == 'last-modified'), '')
    print(s, len(b), dest.name, lm, flush=True)
    if s in (401, 403, 429):
        sys.exit(f'refused by {url}: stop, not retried')
    return s


for op in ('draftkings-sport-book', 'rush-street-interactive'):
    get(f'https://gaming.ny.gov/{op}-weekly-report-excel', D/'ny'/f'{op}-weekly.xlsx')

for y in range(2022, 2027):
    for m in range(1, 13):
        if (y, m) > (2026, 11): break
        mon = calendar.month_name[m]
        get(f'https://www.nj.gov/oag/ge/docs/Financials/PressRelease{y}/{mon}{y}.pdf', D/'nj'/f'{y}-{m:02d}_{mon}{y}.pdf')

pages = [D/'probe'/'ma_revenue.html', D/'probe'/'ma_archives.html']
ma = sorted({u for p in pages for u in re.findall(r'href="(https://massgaming\.com/wp-content/uploads/[^"]*Revenue-Report[^"]*\.pdf)"', p.read_text(encoding='utf-8', errors='replace'))
             if re.search(r'MGC|June-2023', u)})
print('MA reports:', len(ma))
for u in ma:
    get(u, D/'ma'/u.rsplit('/', 1)[1])

OH = ['https://dam.assets.ohio.gov/image/upload/casinocontrol.ohio.gov/revenue-reports/Full%20Year%20Revenue%20Reports/December_2023_Sports_Gaming_Revenue_Report.pdf',
      'https://dam.assets.ohio.gov/image/upload/v1732715535/casinocontrol.ohio.gov/revenue-reports/2024/2024_Sports_Gaming_Revenue_Report.pdf.pdf',
      'https://dam.assets.ohio.gov/image/upload/v1769793329/casinocontrol.ohio.gov/revenue-reports/2025/Sports/2025_Sports_Gaming_Revenue_Report12.pdf',
      'https://dam.assets.ohio.gov/image/upload/casinocontrol.ohio.gov/revenue-reports/2026/Sports/2026_Sports_Gaming_Revenue_Report10.pdf',
      'https://dam.assets.ohio.gov/image/upload/casinocontrol.ohio.gov/revenue-reports/2026/Sports/2026_Sports_Gaming_Revenue_Report09.pdf']
for u in OH:
    get(u, D/'oh'/re.sub(r'%20', '_', u.rsplit('/', 1)[1]))

for name, cik in (('dkng_new', '0001883685'), ('dkng_old', '0001772757'), ('rsi', '0001793659')):
    for c in ('RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues'):
        get(f'https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/us-gaap/{c}.json', D/'sec'/f'{name}_{c}.json')
    get(f'https://data.sec.gov/submissions/CIK{cik}.json', D/'sec'/f'{name}_submissions.json')
print('done')
