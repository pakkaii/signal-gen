"""Downloads. Usage: get_files.py official | flows
official: Northwest River Forecast Center, table of spring-flow and season forecasts as issued on the 2nd of January, April, July and October
flows:    river archive of the University of Washington (DART), daily flow of five gauges, two years per request (only the years the idea search did not already save)
Stops for good at the first answer that is not 200. Prints counts only, never a flow."""
import pathlib, sys
import net
D = net.DATA
def get(u, dest):
    s, h, b = net.fetch(u, dest)
    if s != 200:
        print('STOP', s, u); sys.exit(1)
    return b.decode('utf-8', 'replace')
if sys.argv[1] == 'official':
    for y in range(2017, 2027):
        for m in (1, 4, 7, 10):
            if (y, m) == (2026, 10): continue
            w = y + (m == 10)
            for d in ('02', '03', '04', '05'):
                t = get(f'https://www.nwrfc.noaa.gov/water_supply/ws_report_csv.cgi?Type=ALL&Wyr={w}&WyrDate={y}-{m:02d}-{d}', D / f'nwrfc/csv_{y}-{m:02d}-{d}.csv')
                n = t.count('BRNI1')
                if n: break
            print(y, m, d, 'rows for Brownlee', n, flush=True)
else:
    for ys in ((2020, 2021), (2022, 2023)):
        u = ('https://www.cbr.washington.edu/dart/cs/php/rpt/mg.php?mgconfig=streamflow&outputFormat=csvSingle' + ''.join(f'&year%5B%5D={y}' for y in ys)
             + ''.join('&loc%5B%5D=' + l for l in ('13290450', '13334300', '13317000', '13333000', '13269000')) + '&data%5B%5D=Stream+Flow&startdate=1%2F1&enddate=12%2F31')
        t = get(u, D / f'dart/dart_{ys[0]}-{ys[1]}.csv'); print(ys, 'lines', t.count('\n'), flush=True)
