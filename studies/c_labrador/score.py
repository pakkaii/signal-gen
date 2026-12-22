"""Labrador Iron Ore Royalty's revenue from Rio Tinto's IOC tonnes, Vale's prices and USD/CAD: frozen_choices.json. Run once; output kept in score_first_run.txt."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
import numpy as np, pandas as pd
from trio_score import report, simple, load, getter
X = H / 'extraction'; R = load(X / 'lif_reported.csv'); T = load(X / 'rio_ioc.csv', 'rio_date'); V = load(X / 'vale_prices.csv', 'price_date')
f = pd.read_csv(X / 'fx_wb.csv'); f.index = pd.PeriodIndex(f.quarter, freq='Q'); FX, WB = f.usd_cad, f.wb_iron_ore; nan = np.nan
at = lambda D, k, c: float(D.loc[k, c]) if k in D.index and pd.notna(D.loc[k, c]) else nan


def prev(D, q, c):
    """last quarter's number: as printed beside this quarter's, else its own first print"""
    a = at(D, q, c + '_prev'); return a if a == a else at(D, q - 1, c)


def build(world_bank=False):
    rows = []
    for q in pd.period_range('2017Q2', '2026Q3', freq='Q'):
        if q not in R.index or q not in T.index or str(R.scoreable[q]) != 'yes': continue
        if not world_bank and q not in V.index: continue
        fd = T.rio_date[q] if world_bank else max(T.rio_date[q], V.price_date[q]); v = lambda k: getter(R, fd)('revenue_m', k)
        p, c, p1, c1 = at(T, q, 'pellets_kt'), at(T, q, 'concentrate_kt'), prev(T, q, 'pellets_kt'), prev(T, q, 'concentrate_kt')
        a, b, a1, b1 = (WB[q], WB[q], WB[q - 1], WB[q - 1]) if world_bank else (at(V, q, 'pellet_usd'), at(V, q, 'fines_usd'), prev(V, q, 'pellet_usd'), prev(V, q, 'fines_usd'))
        fx = FX[q] / FX[q - 1]
        r = dict(quarter=str(q), results_date=R.results_date[q], forecast_date=fd, actual=R.revenue_m[q], form=v(q - 1) * (p * a + c * b) / (p1 * a1 + c1 * b1) * fx)
        r['tonnes only'] = v(q - 1) * (p + c) / (p1 + c1); r['price and FX only'] = v(q - 1) * (p1 * a + c1 * b) / (p1 * a1 + c1 * b1) * fx
        r.update(simple(v, q)); r['S_guid'] = nan; rows.append(r)
    return pd.DataFrame(rows)


def half(P):
    """side form (c): Rio's printed half-year IOC gross sales"""
    p = X / 'rio_half.csv'
    if not p.exists(): return print('\nRio half-year sales not collected')
    G = pd.read_csv(p); G['date'] = pd.to_datetime(G.date); G = G.set_index('half'); rows = []
    k = lambda q: f'{q.year}H{(q.quarter + 1) // 2}'; fx = lambda q: (FX[q] + FX[q - 1]) / 2; rev = R.revenue_m
    for _, r in P.iterrows():
        q = pd.Period(r.quarter, 'Q')
        if q.quarter % 2 or k(q) not in G.index or k(q - 2) not in G.index: continue
        y = G.ioc_sales_usd_m[k(q)] * fx(q) * (rev[q - 2] + rev[q - 3]) / (G.ioc_sales_usd_m[k(q - 2)] * fx(q - 2)) - rev[q - 1]
        rows.append(dict(quarter=r.quarter, lead=(pd.Timestamp(r.results_date) - G.date[k(q)]).days, actual=r.actual, half_year=y, form=r.form, bar=r.bar))
    d = pd.DataFrame(rows)
    if len(d):
        for c in ['half_year', 'form', 'bar']: d[c + ' %'] = (d[c] / d.actual - 1) * 100
        o = ~d.quarter.str[:4].astype(int).between(2020, 2023); print('\n== side form (c): Rio half-year sales\n' + d.round(1).to_string(index=False))
        print('outside 2020-23, mean miss %:', d[o][[c + ' %' for c in ['half_year', 'form', 'bar']]].abs().mean().round(2).to_dict(), 'quarters', int(o.sum()))


SEEN = ['2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3']
EXTRA = {'2017-2019': lambda P: P.quarter < '2020', '2024 on': lambda P: P.quarter >= '2024'}
if __name__ == '__main__':
    side = ['tonnes only', 'price and FX only']; P, _ = report(build(), side, SEEN, EXTRA, H); half(P)
    print('\n\n######## SECOND LINE: World Bank iron ore price instead of Vale\'s ########'); (H / 'second_line').mkdir(exist_ok=True); report(build(True), side, SEEN, EXTRA, H / 'second_line')
