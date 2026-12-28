"""What saver.py saves. Each source: every (days between saves), urls (a function giving (item name, address) pairs), check (is the answer
the right thing?), ext, and sometimes keep (cut the answer down before saving) and only_if (which days to look).
Only sources that passed the two checks of 17 December 2026 are here; see daily_sources.csv for terms and reasons."""
import csv, datetime as dt, gzip, html, io, json, pathlib, re, warnings, zipfile
import net
H = pathlib.Path(__file__).resolve().parent; D = H/'data'
today = lambda: dt.datetime.now(dt.timezone.utc).date()
ago = lambda n: (today()-dt.timedelta(days=n)).isoformat()


def rows(path):
    return list(csv.DictReader(open(path, encoding='utf-8-sig')))


def steam_apps():
    return list(dict.fromkeys(r['appid'].strip() for r in rows(H.parent/'f_steam_players/apps.csv') if r['appid'].strip()))


def text(*words):
    return lambda b: '' if all(w.encode() in b for w in words) else 'expected text is missing'


def js(test):
    return lambda b: '' if test(json.loads(b)) else 'unexpected JSON'


def workbook(b):
    return '' if b[:2] == b'PK' and zipfile.ZipFile(io.BytesIO(b)).testzip() is None else 'not a workbook'


def airports(b):
    if workbook(b):
        return workbook(b)
    import openpyxl
    warnings.simplefilter('ignore'); wb = openpyxl.load_workbook(io.BytesIO(b), read_only=True)
    if 'Data' not in wb.sheetnames:
        return 'no Data sheet'
    ws = wb['Data']; ws.reset_dimensions(); it = ws.iter_rows(values_only=True); h = next(it)
    if not {'Entity', 'Day', 'Flights'} <= set(h):
        return 'columns have changed'
    return '' if sum(1 for _, r in zip(range(30), it) if r[0]) == 30 else 'almost no rows'


def saved(folder, name):
    return any(not p.name.endswith('.part') for p in (D/folder).glob(name+'_*'))


NOTICE = '''(c) European Organisation for the Safety of Air Navigation (EUROCONTROL)
This data is published by the EUROCONTROL Aviation Intelligence Unit in the interest of the exchange of information. It may be copied in whole or in part providing that this copyright notice and disclaimer are included. The information may not be modified without prior written permission from the EUROCONTROL Aviation Intelligence Unit. The information does not necessarily reflect the official views or policy of EUROCONTROL, which makes no warranty, either implied or express, for the information contained in this document, including its accuracy, completeness or usefulness.

The tables in this folder are a copy in part: the airline group, day and flights columns for the last 62 days, values unchanged.
'''


# ---- Eurocontrol airlines: the last 60 days as a small table every day, the whole workbook every Monday (and the first time)
def airline_rows(b):
    warnings.simplefilter('ignore')
    p = D/'eurocontrol_airlines_full'; p.mkdir(parents=True, exist_ok=True)
    full = p/f'Aircraft_Operators_{today()}.xlsx'; (D/'eurocontrol_airlines').mkdir(exist_ok=True); (D/'eurocontrol_airlines/NOTICE.txt').write_text(NOTICE, encoding='utf-8')
    if today().weekday() == 0 or not any(p.iterdir()):
        full.write_bytes(b)
    try:
        return airline_table(b)
    except Exception:
        full.write_bytes(b); raise                      # layout changed: keep the whole workbook so that the day is not lost


def airline_table(b):
    import openpyxl
    ws = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)['Data']; ws.reset_dimensions()
    it = ws.iter_rows(values_only=True); h = [str(x) for x in next(it)]; e, d, n = h.index('Entity'), h.index('Day'), h.index('Flights')
    R = [(r[e], str(r[d])[:10], r[n]) for r in it if r and r[e]]; R = [r for r in R if r[1] >= ago(62)]
    days = {r[1] for r in R}
    if not days or len(R) < 15*len(days) or max(days) < ago(10):
        raise ValueError(f'only {len(R)} airline rows over {len(days)} days')
    s = io.StringIO(); w = csv.writer(s, lineterminator='\n'); w.writerow(['airline_group', 'day', 'flights']); w.writerows(sorted(R)); return s.getvalue().encode()


def airport_file():
    y = today().year
    for k in ([y-1, y] if today().month <= 6 else [y]):
        u = f'https://www.eurocontrol.int/performance/data/download/csv/airport_traffic_{k}.csv'; s, h, _ = net.fetch(u, head=True)
        if s == 404 and k == y and today().month <= 3:
            continue                                    # the new year's file appears some weeks into the year
        if s != 200:
            raise RuntimeError(f'status {s}')
        lm = next((v for a, v in h.items() if a.lower() == 'last-modified'), ''); stamp = dt.datetime.strptime(lm, '%a, %d %b %Y %H:%M:%S GMT').strftime('%Y%m%d'); name = f'airport_traffic_{k}_written{stamp}'
        if not saved('eurocontrol_airport_file', name):
            yield name, u


# ---- NASA hot spots: only rows within about 3 km of a refinery in studies/f_refiners/refineries.csv
def near_refinery(b):
    P = [(float(r['lat']), float(r['lon'])) for r in rows(H.parent/'f_refiners/refineries.csv') if r['lat'] and r['lon']]
    R = list(csv.reader(io.StringIO(b.decode()))); i, j = R[0].index('latitude'), R[0].index('longitude'); s = io.StringIO(); w = csv.writer(s, lineterminator='\n'); w.writerow(R[0])
    for r in R[1:]:
        y, x = float(r[i]), float(r[j])
        if any(abs(y-a) < 0.03 and abs(x-c) < 0.04 for a, c in P):
            w.writerow(r)
    return s.getvalue().encode()


SITES = set('''carvana.com hims.com forhers.com eventim.de eventim.com booking.com airbnb.com expedia.com ticketmaster.com livenation.com duolingo.com spotify.com draftkings.com
planetfitness.com lyft.com uber.com etsy.com wayfair.com chewy.com zalando.de zalando.com asos.com boohoo.com hellofresh.com roblox.com robinhood.com coinbase.com shopify.com wix.com
squarespace.com bumble.com tinder.com peloton.com onepeloton.com rightmove.co.uk autotrader.co.uk trivago.com elfcosmetics.com on.com premierinn.com jet2.com ryanair.com wizzair.com easyjet.com'''.split())


def chosen_sites(b):
    z = zipfile.ZipFile(io.BytesIO(b)); L = z.read(z.namelist()[0]).decode().split(); out = [x for x in L if x.split(',', 1)[1] in SITES]
    if len(L) < 900000:
        raise ValueError('list is short')
    return ('rank,site\n'+'\n'.join(out)+f'\n{len(L)},(rows in the full list)\n').encode()


def lng_workbook():
    for y in (today().year, today().year-1):
        s, _, b = net.fetch(f'https://www.energy.gov/hgeo/articles/natural-gas-imports-and-exports-monthly-{y}')
        if s == 404 and y == today().year:
            continue
        if s != 200:
            raise RuntimeError(f'page status {s}')
        L = [html.unescape(x) for x in re.findall(r'href="([^"]+\.xlsx)"', b.decode('utf-8', 'replace')) if re.search(r'LNG.*Re-?Exports.*Details', x.replace('%20', ' '))]
        if not L and y == today().year:
            continue                                    # the new year's page is up but empty: last year's page still has the newest file
        if not L:
            raise RuntimeError('no cargo workbook link on the page')
        u = L[0] if L[0].startswith('http') else 'https://www.energy.gov'+L[0]; name = re.sub(r'[^A-Za-z0-9]+', '-', u.split('/files/', 1)[-1].replace('%20', ' '))[:110]
        s, h, _ = net.fetch(u, head=True); lm = next((v for a, v in h.items() if a.lower() == 'last-modified'), '')      # a corrected file can appear at the same address
        if s == 200 and lm:
            name += '_written'+dt.datetime.strptime(lm, '%a, %d %b %Y %H:%M:%S GMT').strftime('%Y%m%d')
        if not saved('us_lng_cargoes', name):
            yield name, u
        return


def hk_check(name, b):
    d = [x for x in json.loads(b) if x.get('date') == name[-10:]]
    return '' if d and len(d[0].get('list', [])) >= 10 else 'no flights for that day'


def hk_days():
    """Every finished day still online (about 90) that is not saved yet, oldest first, so a missed week is filled in by itself."""
    for n in range(89, 0, -1):
        for kind, c in (('passenger', 'false'), ('cargo', 'true')):
            name = f'{kind}_departures_{ago(n)}'
            if not saved('hong_kong_flights', name):
                yield name, f'https://www.hongkongairport.com/flightinfo-rest/rest/flights/past?date={ago(n)}&lang=en&cargo={c}&arrival=false'


NYC = ("https://data.cityofnewyork.us/resource/43nn-pn8j.csv?$select=camis,dba,building,street,boro,min(inspection_date),max(inspection_date),max(record_date)&$where="
       + "%20OR%20".join(f"upper(dba)%20like%20%27{p}%25%27" for p in ('%25SHAKE%20SHACK', '%25SWEETGREEN', 'CAVA', '%25WINGSTOP', '%25CHIPOTLE')) + "&$group=camis,dba,building,street,boro&$order=camis&$limit=1000")


def month_back(n):
    m = today().year*12+today().month-1-n; return f'{m//12}-{m%12+1:02d}'


CPKC_FEED = 'https://investor.cpkcr.com/feed/ContentAsset.svc/GetContentAssetList?assetType={}&year=-1&excludeSelection=1&pageSize=-1&languageId=1'


def cpkc_items(b):
    j = json.loads(b)
    return j.get('GetContentAssetListResult', j) if isinstance(j, dict) else j


def cpkc_volumes():
    """CPKC test (studies/c_cpkc): each new weekly volumes workbook, once (it is rewritten every Monday, so old weeks' first prints are lost).
    The owner allowed s21.q4cdn.com for CPKC's files on 19 Dec 2026 (its robots.txt answered 403); investor.cpkcr.com asks for 10 s between requests."""
    s, _, b = net.fetch(CPKC_FEED.format('Weekly%20Metrics%20-%20Download'))
    if s != 200:
        raise ValueError(f'download list answered {s}')
    for a in cpkc_items(b):
        u = a.get('FilePath', '')
        if 'Weekly-Volumes' in u and u.startswith('https://s21.q4cdn.com/736796105/'):
            s, h, _ = net.fetch(u, head=True); lm = next((v for k, v in h.items() if k.lower() == 'last-modified'), '')      # the address can stay the same for a whole month
            if s != 200 or not lm:
                raise ValueError(f'weekly volumes file: status {s}, no date given' if s == 200 else f'weekly volumes file: status {s}')
            name = 'weekly_volumes_posted_' + dt.datetime.strptime(lm, '%a, %d %b %Y %H:%M:%S GMT').strftime('%Y-%m-%d')
            if not saved('cpkc_volumes', name):
                yield name, u
            return
    raise ValueError('no weekly volumes file in the download list')


def alberta_list(b):
    """Western Energy test (studies/c_western_energy): Alberta's drilling list for one day of the week."""
    return '' if re.search(rb'Run Date:\s*\d\d \w{3} \d{4}', b) and b'DRILLING' in b.upper() else 'not a drilling list'


SOURCES = {
    # --- every day: the old values disappear
    'norway_cars': dict(every=1, check=js(lambda x: len(x['data']['personbiler']['brands']) > 5), urls=lambda: [('ofv_export', 'https://ofv.no/api/statistikk/export.json')]),
    # Apple: the owner decided on 17 Dec 2026 to save this one chart once a day (the feed is made for programs; Apple's general website terms forbid robots). Nothing else from Apple.
    'apple_app_chart': dict(every=1, check=js(lambda x: len(x['feed']['results']) >= 50 and x['feed'].get('updated') and all(a.get('id') and a.get('name') for a in x['feed']['results'])), urls=lambda: [('us_top_free_100', 'https://rss.marketingtools.apple.com/api/v2/us/apps/top-free/100/apps.json')]),
    'eurocontrol_airlines': dict(every=1, check=workbook, keep=airline_rows, ext='csv', urls=lambda: [('last60days', 'https://www.eurocontrol.int/Economics/Download/Aircraft_Operators.xlsx')]),
    'hong_kong_flights': dict(every=1, many=True, check=js(lambda x: isinstance(x, list) and len(x) > 0), check_item=hk_check, urls=hk_days),
    'steam_prices': dict(every=1, many=True, check=js(lambda x: 'price' in x and x.get('name')), urls=lambda: [(a, f'https://steamspy.com/api.php?request=appdetails&appid={a}') for a in steam_apps()]),
    # CPKC test: the weekly revenue ton-miles as posted (the site's own feed keeps every week) and each new weekly workbook
    'cpkc_miles': dict(every=1, check=lambda b: '' if len(cpkc_items(b)) > 400 and all(a.get('Type') == 'Weekly Metrics - Miles' for a in cpkc_items(b)) else 'unexpected feed',
                       urls=lambda: [('weekly_miles_feed', CPKC_FEED.format('Weekly%20Metrics%20-%20Miles'))]),
    'cpkc_volumes': dict(every=1, check=workbook, ext='xlsx', urls=cpkc_volumes),
    # --- every two days: the regulator keeps seven files, one per weekday, and writes over them a week later (its terms allow personal and non-commercial use if it is named)
    'alberta_drilling': dict(every=2, check=alberta_list, ext='txt', urls=lambda: [(f, f'https://www.aer.ca/data/wells/{f}.txt') for f in ('SPUDMon', 'SPUDTue', 'SPUDWed', 'SPUDThu', 'SPUDFri', 'SPUDSAT', 'SPUDSun')]),
    # --- every three days
    'us_refinery_heat': dict(every=3, check=text('latitude,longitude', 'acq_date'), keep=near_refinery, ext='csv', urls=lambda: [(n, f'https://firms.modaps.eosdis.nasa.gov/data/active_fire/{f}') for n, f in (
        ('noaa20', 'noaa-20-viirs-c2/csv/J1_VIIRS_C2_USA_contiguous_and_Hawaii_7d.csv'), ('noaa21', 'noaa-21-viirs-c2/csv/J2_VIIRS_C2_USA_contiguous_and_Hawaii_7d.csv'))]),
    # --- once a week
    'eurocontrol_airports': dict(every=7, check=airports, ext='xlsx', urls=lambda: [('Airports', 'https://www.eurocontrol.int/Economics/Download/Airports.xlsx')]),
    'eurocontrol_airport_file': dict(every=7, check=text('APT_ICAO'), ext='csv', urls=airport_file),
    'steam_players': dict(every=7, many=True, check=js(lambda x: len(x) > 10), urls=lambda: [(a, f'https://steamcharts.com/app/{a}/chart-data.json') for a in steam_apps()]),
    # Verbund test (studies/c_verbund): Austria's power output by type, last 35 days, so later revisions of Energy-Charts' history can be seen
    'austria_power': dict(every=7, check=js(lambda x: any(p['name'] == 'Hydro Run-of-River' for p in x['production_types']) and len(x['unix_seconds']) > 2000), urls=lambda: [('last35days', f'https://api.energy-charts.info/public_power?country=at&start={ago(35)}&end={ago(0)}')]),
    'netherlands_cars': dict(every=7, check=js(lambda x: len(x) > 200), urls=lambda: [('new_cars_60days', 'https://opendata.rdw.nl/resource/m9d7-ebf2.json?%24select=datum_eerste_toelating_dt%2Cmerk%2Ccount(kenteken)'
        f'&%24where=voertuigsoort%3D%27Personenauto%27%20AND%20datum_eerste_toelating_dt%3E%3D%27{ago(60)}%27%20AND%20datum_eerste_toelating%3Ddatum_eerste_tenaamstelling_in_nederland&%24group=datum_eerste_toelating_dt%2Cmerk&%24limit=50000')]),
    'spotify_artists': dict(every=7, check=text('<table', 'Streams'), ext='html', urls=lambda: [('kworb_artists', 'https://kworb.net/spotify/artists.html')]),
    'ai_data_centres': dict(every=7, check=text('H100 equivalents', 'ower (MW)'), ext='csv', urls=lambda: [(n, f'https://epoch.ai/data/data_centers/{n}.csv') for n in ('data_centers', 'data_center_timelines')]),
    'new_york_restaurants': dict(every=7, check=text('camis', 'SHAKE SHACK'), ext='csv', urls=lambda: [('chains', NYC)]),
    'website_ranks': dict(every=7, check=workbook, keep=chosen_sites, ext='csv', urls=lambda: [('chosen_sites', 'https://tranco-list.eu/top-1m.csv.zip')]),
    'norway_salmon': dict(every=7, check=text('VareGrupper2', 'Kilopris 20'), ext='csv', urls=lambda: [('weekly_exports', 'https://data.ssb.no/api/pxwebapi/v2/tables/03024/data?lang=en&valueCodes[Tid]=top(6)&valueCodes[VareGrupper2]=*&valueCodes[ContentsCode]=*&outputFormat=csv')]),
    'france_cognac': dict(every=7, check=text('TIME_PERIOD', 'OBS_VALUE'), ext='csv', urls=lambda: [('monthly_exports', f'https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.FR..22082012+22082062.2.VALUE_IN_EUROS+QUANTITY_IN_100KG?startPeriod={month_back(7)}&format=SDMX-CSV')]),
    'taiwan_monthly_revenue': dict(every=7, check=js(lambda x: len(x) > 500), urls=lambda: [('listed_companies', 'https://openapi.twse.com.tw/v1/opendata/t187ap05_L')]),
    # --- looked at on weekdays from the 15th to the 28th, saved when a new workbook appears
    'us_lng_cargoes': dict(every=1, only_if=lambda t: 15 <= t.day <= 28 and t.weekday() < 5, check=workbook, ext='xlsx', urls=lng_workbook),
}
