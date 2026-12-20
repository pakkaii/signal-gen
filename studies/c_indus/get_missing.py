"""The six reports missing from toyota-indus.com/financial-results/ today (Q1, 9M and FY of FY2019 and FY2020) are linked from the
Wayback Machine's 2020 copy of that page (data/probe/wb_fin_2020.html). Each is tried first on the live company site, then (only on
404) from the Wayback Machine's original-bytes copy (id_). One request at a time through net.py; stops at any refusal (401/403/429).
dps.psx.com.pk is not used: its terms forbid robots and software navigation without written permission."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8')
PATHS = ['/wp-content/uploads/financial_reports/1Q%20Financial%20Statements%2030-Sep-2018.pdf',
         '/wp-content/uploads/2018/10/IMC-March-2019-final-for-IMC-Website.pdf',
         '/wp-content/uploads/financial_reports/Final-Annual-Report-2019.pdf',
         '/wp-content/uploads/2018/10/IMC-September-2019-F.pdf',
         '/wp-content/uploads/2020/04/FINAL-IMC-9month-March-2020.pdf',
         '/wp-content/uploads/2020/09/Final-Toyota-AR-2020.pdf']
for p in PATHS:
    name = p.rsplit('/', 1)[-1].replace('%20', '_')
    dest = net.DATA/'reports_missing'/name
    s, h, b = net.fetch('https://www.toyota-indus.com' + p, dest)
    print('live', s, len(b), name, flush=True)
    if s in (401, 403, 429): sys.exit('refused')
    if s == 200 and b[:4] == b'%PDF': continue
    s, h, b = net.fetch('https://web.archive.org/web/2020id_/https://www.toyota-indus.com' + p, dest, refresh=True)
    print('wayback', s, len(b), name, 'PDF' if b[:4] == b'%PDF' else 'not a PDF', flush=True)
    if s in (401, 403, 429): sys.exit('refused')
