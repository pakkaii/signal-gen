"""Forward test: saves the second-half revenue forecast for year Y once MIA's December traffic notice is out, before the
full-year results (late February). Appends to live_forecasts.csv; never overwrites a saved row.

    python forecast_live.py 2026            # download new MIA notices, find December 2026, save the forecast
    python forecast_live.py 2026 --dec 812345 --notice MIA515 --date 2027-01-14
                                            # if the December figure cannot be read automatically, give it by hand
    python forecast_live.py 2025 --dry      # dry run on December 2025 (local files only; prints, saves nothing)

Forecasts (as in frozen_choices.json; all inputs published before the forecast date):
  form_d1   passengers-only side form, the one under forward test: Rev(Y H2 last year) x Pax(Y H2) / Pax(last year's H2)
  form      the fixed form: form_d1 x d, d = last half's year-on-year change in revenue per passenger
  S_growth  hardest simple forecast: Rev(last year's H2) x Rev(Y H1) / Rev(last year's H1)
  S_yearago, S_last, guidance (full-year guidance in force less H1)
Passengers for the half: July to November from months.csv (first prints) plus December from its notice; also shown,
the full-year total in the notice less the first half."""
import argparse, csv, datetime as dt, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import net

H = pathlib.Path(__file__).resolve().parent
OUT = H/'live_forecasts.csv'
MON = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'


def text_of(pdf):
    exe = shutil.which('pdftotext') or next((p for p in ['C:/Program Files/Git/mingw64/bin/pdftotext.exe'] if pathlib.Path(p).exists()), None)
    if not exe:
        return None
    txt = pdf.with_suffix('.txt').parent.parent/'txt'/(pdf.stem + '.txt'); txt.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, '-layout', str(pdf), str(txt)], capture_output=True)
    return txt.read_text(encoding='utf-8', errors='replace') if txt.exists() else None


def new_notices():
    have = sorted(int(p.stem[3:]) for p in (net.DATA/'ann').glob('MIA*.pdf'))
    n, miss = have[-1] + 1, 0
    while miss < 5:
        p = net.DATA/'ann'/f'MIA{n:03d}.pdf'
        s, h, b = net.fetch(f'https://cdn.borzamalta.com.mt/download/announcements/MIA{n}.pdf', p)
        print('MIA', n, s, len(b))
        if s in (401, 403, 429):
            sys.exit('refused by the server: stop, do not retry')
        miss = miss + 1 if s != 200 else 0
        n += 1


def find_december(year):
    """Returns (notice, date, december_pax, fy_pax) from the first notice that gives December's passengers."""
    for p in sorted((net.DATA/'ann').glob('MIA*.pdf'), key=lambda p: int(p.stem[3:])):
        if int(p.stem[3:]) < 455:
            continue
        t = text_of(p)
        if not t or not re.search(rf'December|{year}', t):
            continue
        t1 = ' '.join(t.split())
        m = (re.search(r'([\d,]{7,})\*? (?:passenger )?(?:movements|passengers) in December', t1) or
             re.search(r'December[^.]{0,60}?([\d,]{7,})\*? (?:passenger )?(?:movements|passengers)', t1))
        if not m or not re.search(rf'(December {year}|{year} up to|for {year}|of {year})', t1):
            continue
        d = re.search(rf'Date of Announcement\s+(\d{{1,2}})\w*\s+({MON})\s+(\d{{4}})', t1)
        date = dt.datetime.strptime(f'{d.group(1)} {d.group(2)} {d.group(3)}', '%d %B %Y').date() if d else None
        fy = re.search(rf'(?:traffic for {year}|{year} up to|for {year}[^.]{{0,40}}?)\D{{0,20}}([\d,]{{8,}})', t1)
        return p.stem, date, int(m.group(1).replace(',', '')), (int(fy.group(1).replace(',', '')) if fy else None)
    return None


def forecast(year, dec, notice, date):
    R = pd.read_csv(H/'halves.csv', parse_dates=['published']); M = pd.read_csv(H/'months.csv'); HP = pd.read_csv(H/'halfpax.csv')
    fdate = pd.Timestamp(date) + pd.Timedelta(days=1)
    K = {r.half: r.revenue_eur_m for r in R.itertuples() if r.published < fdate}
    jn = [f'{year}-{m:02d}' for m in range(7, 12)]
    if not all(x in set(M.month) for x in jn):
        sys.exit(f'months.csv lacks some of {jn}: add them from their notices first')
    pax = int(M.set_index('month').loc[jn].pax.sum()) + dec
    P = dict(zip(HP.half, HP.pax))
    y1, y0 = f'{year}', f'{year-1}'
    d = (K[y1+'H1']/K[y0+'H1'])/(P[y1+'H1']/P[y0+'H1'])
    G = pd.read_csv(H/'guidance.csv', parse_dates=['published'])
    g = G[(G.published < fdate) & (G.year == year)].dropna(subset=['fy_revenue_eur_m']).sort_values('published')
    row = dict(saved_at=dt.datetime.now().isoformat(timespec='seconds'), half=f'{year}H2', notice=notice, notice_date=date,
               forecast_date=fdate.date(), pax_h2=pax, dec_pax=dec,
               form_d1=K[y0+'H2']*pax/P[y0+'H2'], form=K[y0+'H2']*pax/P[y0+'H2']*d,
               S_growth=K[y0+'H2']*K[y1+'H1']/K[y0+'H1'], S_yearago=K[y0+'H2'], S_last=K[y1+'H1'],
               guidance=float(g.fy_revenue_eur_m.iloc[-1]-K[y1+'H1']) if len(g) else None)
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('year', type=int); a.add_argument('--dec', type=int); a.add_argument('--notice')
    a.add_argument('--date'); a.add_argument('--dry', action='store_true'); o = a.parse_args()
    if o.dec:
        notice, date, dec, fy = o.notice, dt.date.fromisoformat(o.date), o.dec, None
    else:
        if not o.dry:
            new_notices()
        f = find_december(o.year)
        if not f:
            sys.exit(f'No December {o.year} traffic notice found or read. Read the newest MIA notice by hand and rerun with --dec, --notice, --date.')
        notice, date, dec, fy = f
        if date is None:
            sys.exit(f'{notice}: December = {dec:,} but no date read; rerun with --dec {dec} --notice {notice} --date YYYY-MM-DD')
    row = forecast(o.year, dec, notice, date)
    if fy:
        h1 = dict(zip(pd.read_csv(H/'halfpax.csv').half, pd.read_csv(H/'halfpax.csv').pax))[f'{o.year}H1']
        print(f'check: full-year passengers {fy:,} less H1 {h1:,.0f} = {fy-h1:,.0f} (months: {row["pax_h2"]:,})')
    print(row)
    if o.dry:
        print('dry run: nothing saved'); sys.exit()
    if OUT.exists() and row['half'] in set(pd.read_csv(OUT).half):
        sys.exit(f'{row["half"]} already saved in live_forecasts.csv; not overwritten')
    new = not OUT.exists()
    with open(OUT, 'a', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
    print('saved to', OUT.name)
