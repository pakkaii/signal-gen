"""Japan's monthly exports of HS 8486 (machines and apparatus for making semiconductors, wafers, flat panels; and their parts), all
destinations, value. Source: Ministry of Finance, Trade Statistics of Japan, via e-Stat file downloads (Government of Japan Standard Terms
of Use v2.0, compatible with CC BY 4.0). No API, no key. Every request goes through net.py (10 s gaps, logged to requests_log.csv).

Steps
 1. robots.txt and the English terms page (saved under data/meta/).
 2. e-Stat listing of 'Trade Statistics Data for Japan > Values by Commodity > Export > Monthly' (toukei 00350300, tstat 000001013141,
    tclass1 000001013183, tclass2 000001013184). For 2009-2025 each year offers one 'Dec.' entry, a Jan-Dec file ('Fixed' = final, or 'Detailed') with a column per
    month; for the current year the latest month's entry is a Jan-to-that-month file. The listing page of each year/month is read, the
    file's statInfId and 'Update date' are taken from it, and the CSV is downloaded.
 3. All 9-digit statistical codes starting 8486 are summed per month. Values are in thousand yen (checked in step 4 of the output).

Writes data/hs8486_monthly.csv (one row per month: value of each 8486 code, total, statInfId, file update date) and data/files.csv.
Run:  .venv/Scripts/python -I -X utf8 studies/c_tokyo_electron/get_data.py [--latest-only | --offline]
      --latest-only: only the current year's newest file (for the forward test); --offline: re-parse saved files, no requests."""
import html, pathlib, re, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import net  # noqa: E402

BASE = 'https://www.e-stat.go.jp/en/stat-search/files?page=1&layout=datalist&data=1&metadata=1&cycle=1&toukei=00350300&tstat=000001013141' \
       '&tclass1=000001013183&tclass2=000001013184&tclass3val=0'
FIRST, LAST_FULL = 2013, 2025
D = H/'data'


def listing(year, monthcode, refresh=False):
    url = f'{BASE}&year={year}0&month={monthcode}&result_back=1'
    s, _, b = net.fetch(url, D/'listing'/f'{year}_{monthcode}.html', refresh=refresh)
    if s != 200: sys.exit(f'listing {year} {monthcode}: status {s}; stopping (no retry)')
    t = b.decode('utf-8', 'replace')
    txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S))))
    m = re.search(r'Values by Commodity \(Export (Jan-\w+):(\w+)\) Survey date (\d{4}\w+)\.? Update date (\d{4}-\d{2}-\d{2})', txt)
    ids = sorted(set(re.findall(r'file-download\?statInfId=(\d+)&(?:amp;)?fileKind=1', t)))
    if not m or len(ids) != 1: sys.exit(f'listing {year} {monthcode}: could not read the file entry ({m}, {ids}); stopping')
    return dict(year=year, months=m.group(1), status=m.group(2), survey=m.group(3), updated=m.group(4), statInfId=ids[0], listing_url=url)


def latest_monthcode(year):
    """Month code of the newest entry for `year` on the main listing (e.g. 24101210 = Oct)."""
    s, _, b = net.fetch(BASE, D/'listing'/'main.html', refresh=True)
    if s != 200: sys.exit(f'main listing: status {s}; stopping')
    codes = re.findall(rf'year={year}0&(?:amp;)?month=(\d+)', b.decode('utf-8', 'replace'))
    if not codes: sys.exit(f'no entry for {year} on the main listing')
    return max(codes, key=lambda c: int(c[-2:]))


def download(f, refresh=False):
    url = f"https://www.e-stat.go.jp/en/stat-search/file-download?statInfId={f['statInfId']}&fileKind=1"
    dest = D/'raw'/f"exp_commodity_{f['year']}_{f['survey']}_{f['statInfId']}.csv"
    s, _, b = net.fetch(url, dest, refresh=refresh)
    if s != 200 or not b.startswith(b'Exp or Imp'): sys.exit(f'download {url}: status {s}, starts {b[:40]!r}; stopping')
    return dest, url


MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def parse(path, f, url):
    x = pd.read_csv(path, dtype=str)
    x['HS'] = x.HS.str.strip("'")
    assert (x['Exp or Imp'] == '1').all() and (x.Year == str(f['year'])).all(), path
    vc = [c for c in x.columns if c.startswith('Value-') and c != 'Value-Year']    # month columns in order (2013 spells April 'Apl')
    assert len(vc) == 12, vc
    x = x.rename(columns=dict(zip(vc, [f'Value-{m}' for m in MON])))
    allv = {m: pd.to_numeric(x[f'Value-{m}']).sum() for m in MON}
    k = x[x.HS.str.startswith('8486')]
    rows = []
    nmon = MON.index(f['months'].split('-')[1][:3]) + 1
    for i, m in enumerate(MON[:nmon]):
        r = dict(month=f"{f['year']}-{i+1:02d}")
        for c in k.to_dict('records'): r['hs' + c['HS']] = int(c[f'Value-{m}'])
        r['hs8486_total'] = int(pd.to_numeric(k[f'Value-{m}']).sum())
        r['all_exports'] = int(allv[m]); r['codes'] = ' '.join(k.HS); r['n_codes'] = len(k)
        r['statInfId'] = f['statInfId']; r['file_updated'] = f['updated']; r['source'] = url
        rows.append(r)
    # the year column must equal the sum of the months for a full-year file
    if nmon == 12:
        yr = pd.to_numeric(k['Value-Year']).sum()
        assert yr == sum(r['hs8486_total'] for r in rows), (f['year'], yr)
    return rows


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    latest_only = '--latest-only' in sys.argv
    # 1. robots and terms (read before any data request; saved once)
    for u, n in (('https://www.e-stat.go.jp/robots.txt', 'robots.txt'), ('https://www.e-stat.go.jp/en/terms-of-use', 'terms_en.html')):
        s, _, b = net.fetch(u, D/'meta'/n)
        if s != 200: sys.exit(f'{u}: {s}')
    rob = (D/'meta'/'robots.txt').read_text(encoding='utf-8', errors='replace')
    assert not re.search(r'(?im)^Disallow:\s*/(en/)?stat-search', rob), 'robots.txt now disallows stat-search; stop'
    if '--offline' in sys.argv:            # re-parse the files already downloaded (data/files.csv); no requests
        rows = []
        for f in pd.read_csv(D/'files.csv', dtype={'statInfId': str}).to_dict('records'):
            rows += parse(H/f['file'], f, f"https://www.e-stat.go.jp/en/stat-search/file-download?statInfId={f['statInfId']}&fileKind=1")
        return write(pd.DataFrame(rows), None, False, None)
    files = []
    if not latest_only:
        for y in range(FIRST, LAST_FULL + 1): files.append(listing(y, '24101212'))
    y = LAST_FULL + 1
    files.append(listing(y, latest_monthcode(y), refresh=True))
    rows = []
    for f in files:
        p, url = download(f, refresh=(f['year'] == y))
        f['file'] = p.relative_to(H).as_posix(); rows += parse(p, f, url)
    write(pd.DataFrame(rows), files, latest_only, y)


def write(out, files, latest_only, y):
    if latest_only and (D/'hs8486_monthly.csv').exists():
        old = pd.read_csv(D/'hs8486_monthly.csv', dtype={'statInfId': str})
        out = pd.concat([old[~old.month.str.startswith(str(y))], out])
    cols = ['month'] + sorted(c for c in out if c.startswith('hs848') and c != 'hs8486_total') + ['hs8486_total', 'all_exports', 'n_codes', 'codes', 'statInfId', 'file_updated', 'source']
    out = out[cols].sort_values('month'); out.to_csv(D/'hs8486_monthly.csv', index=False)
    if files is None: return print(out[['month', 'hs8486_total', 'all_exports', 'n_codes']].to_string(index=False))
    fl = pd.DataFrame(files)
    if latest_only and (D/'files.csv').exists():
        fl = pd.concat([pd.read_csv(D/'files.csv', dtype={'statInfId': str}).query('year != @y'), fl])
    fl.to_csv(D/'files.csv', index=False)
    print(fl.to_string(index=False))
    print(out[['month', 'hs8486_total', 'all_exports', 'n_codes', 'codes']].to_string(index=False))


if __name__ == '__main__':
    main()
