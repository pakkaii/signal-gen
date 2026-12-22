"""Writes registry.csv once (23 December 2026). Kept to show where each line came from; do not run again after results are in."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent; q4 = 'quarter=2026Q4'; std = 'live_forecasts.csv'; D = 'Quartr calendar'; L = 'last year\'s date'
C = ['id', 'role', 'company', 'figure', 'unit', 'period', 'verdict_now', 'review_after', 'file', 'match', 'form_col', 'bench_col', 'bench_name', 'guidance', 'due', 'due_basis', 'definition']
Y, G, S = 'same quarter a year ago', 'a year ago x latest growth', 'same as last quarter'
R = []
def a(*x): R.append(dict(zip(C, x)))
E = 'f_eurocontrol/live/'; late = f'{E}forecasts_202612[23]*.csv|{E}forecasts_2027*.csv'; first = f'{E}forecasts_20261216*.csv'
air = [('ryanair-guests', 'Ryanair', 'guests', 'm', '2026-12', 'Ryanair guests', 'same_growth', 'same growth as last month', '2027-01-05', 'worth building', 'main', 'monthly traffic release'),
       ('wizz-seats', 'Wizz Air', 'seats', 'thousand', '2026-12', 'Wizz seats', 'same_growth', 'same growth as last month', '2027-01-05', 'worth building', 'main', 'monthly traffic release: capacity (seats)'),
       ('wizz-passengers', 'Wizz Air', 'passengers', 'thousand', '2026-12', 'Wizz passengers', 'same_growth', 'same growth as last month', '2027-01-05', 'caution', 'second', 'monthly traffic release'),
       ('easyjet-seats', 'easyJet', 'seats flown', 'thousand', '2026Q4', 'easyJet seats', 'same_growth3', 'average growth of the last 3 quarters', '2027-01-28', 'too few quarters', 'main', 'quarterly trading statement; easyJet is being taken over and may stop reporting'),
       ('easyjet-passengers', 'easyJet', 'passengers', 'thousand', '2026Q4', 'easyJet passengers', 'same_growth3', 'average growth of the last 3 quarters', '2027-01-28', 'too few quarters', 'second', 'quarterly trading statement; easyJet is being taken over and may stop reporting'),
       ('lufthansa-flights', 'Lufthansa group', 'flights', 'flights', '2026Q4', 'Lufthansa flights', 'same_growth', G, '2027-03-05', 'too few quarters', 'main', 'October to December flights in the annual results material (year less nine months if needed)')]
for i, co, fig, un, p, nm, b, bn, due, v, role, d in air:
    a(i, role, co, fig + ' (saved late December)', un, p, v, 4, late, f'figure={nm}', 'forecast', b, bn, '', due, L if co != 'Lufthansa group' else 'guess', d)
    a(i + '-early', 'second', co, fig + ' (saved 16 December)', un, p, v, 4, first, f'figure={nm}', 'forecast', b, bn, '', due, L if co != 'Lufthansa group' else 'guess', d)
a('eneva', 'main', 'Eneva', 'thermal generation, net', 'GWh', '2026Q4', 'caution, close', 4, 'c_eneva/' + std, q4, 'forecast_scaled_to_full_quarter', 'simple_avg4', 'average of the last 4 quarters', '', '2027-01-18', L, 'net thermal total in the quarterly operational release')
a('adani-power', 'main', 'Adani Power', 'units sold', 'billion units', '2026Q4', 'caution, close', 3, 'c_adani_power/' + std, q4, 'forecast_bu', 'simple_last', S, '', '2027-01-22', D, 'consolidated units sold in the Q3 FY27 presentation (million units / 1,000)')
a('cpkc', 'main', 'Canadian Pacific Kansas City', 'total revenue', 'C$ m', '2026Q4', 'caution', 4, 'c_cpkc/' + std, q4, 'form', 'S_last', S, '', '2027-01-27', D, 'total revenues in the Q4 release')
a('cpkc-second-fuel-term', 'second', 'Canadian Pacific Kansas City', 'total revenue (second fuel term)', 'C$ m', '2026Q4', 'no verdict', 4, 'c_cpkc/' + std, q4, 'form_add', 'S_last', S, '', '2027-01-27', D, 'total revenues in the Q4 release')
a('atlas-honda', 'main', 'Atlas Honda', 'net sales', 'PKR m', '2026Q4', 'caution, close', 4, 'c_atlas_honda/' + std, q4, 'form', 'benchmark', G, '', '2027-01-29', L, 'October to December net sales in the nine-month accounts')
a('tokyo-electron', 'second', 'Tokyo Electron', 'net sales', 'yen m', '2026Q4', 'skip', 4, 'c_tokyo_electron/' + std, q4, 'form', 'S_avg2y', 'average of the same quarter 1 and 2 years ago', '', '2027-02-05', D, 'consolidated net sales, October to December')
a('orsted-uk', 'second', 'Orsted', 'UK offshore generation (accounting share)', 'GWh', '2026Q4', 'skip (fixed method)', 4, 'c_orsted_farms/' + std, q4, 'accounting', 'simple_avg2y', 'average of the same quarter 1 and 2 years ago', '', '2027-02-05', D, 'annual report, Q4 table, row The UK')
a('orsted-uk-fixed-method', 'second', 'Orsted', 'UK offshore generation (fixed method)', 'GWh', '2026Q4', 'skip', 4, 'c_orsted_farms/' + std, q4, 'ownership', 'simple_avg2y', 'average of the same quarter 1 and 2 years ago', '', '2027-02-05', D, 'annual report, Q4 table, row The UK')
a('uss', 'main', 'USS', 'auction segment sales', 'yen m', '2026Q4', 'caution, close', 4, 'c_uss/' + std, q4, 'form', 'benchmark', G, '', '2027-02-09', D, 'October to December sales on the definition in c_uss/results.md')
a('genmab', 'main', 'Genmab', 'Darzalex royalties', 'US$ m', '2026Q4', 'caution, close', 3, 'c_genmab/' + std, q4, 'form', 'benchmark', 'guidance less nine months', '', '2027-02-10', D, 'full-year Darzalex royalties less nine months, as in c_genmab/results.md')
a('draftkings', 'main', 'DraftKings', 'revenue', 'US$ m', '2026Q4', 'too few quarters', 4, 'c_draftkings/' + std, q4, 'form', 'S_growth', G, '2031.6', '2027-02-12', D, 'year less nine months (4,418.374). Guidance: US$6.35 to 6.55 billion for 2026, given 5 November 2026; middle less nine months')
a('antofagasta', 'main', 'Antofagasta', 'realised copper price (year-end adjustment)', 'US cents/lb', 'FY 2026', 'caution', 4, 'c_antofagasta/forecast_fy2026.csv', 'period=FY 2026', 'side_provisional_pricing', 'plain_copper', 'plain average copper price', '', '2027-02-16', D, 'full-year realised copper price')
a('antofagasta-fixed-method', 'second', 'Antofagasta', 'realised copper price (fixed method)', 'US cents/lb', 'FY 2026', 'caution', 4, 'c_antofagasta/forecast_fy2026.csv', 'period=FY 2026', 'fixed_ratio', 'plain_copper', 'plain average copper price', '', '2027-02-16', D, 'full-year realised copper price')
a('millat', 'main', 'Millat Tractors', 'net sales', 'PKR m', '2026Q4', 'caution, close', 4, 'c_millat/' + std, q4, 'form', 'S_avg2y', 'average of the same quarter 1 and 2 years ago', '', '2027-02-17', L, 'October to December net sales in the half-year report')
a('indus', 'main', 'Indus Motor', 'net sales', 'PKR m', '2026Q4', 'caution', 4, 'c_indus/' + std, q4, 'form', 'S_last', S, '', '2027-02-19', L, 'October to December net sales in the half-year report')
a('mara', 'main', 'MARA', 'bitcoin produced', 'BTC', '2026Q4', 'caution, close', 4, 'c_mara/' + std, q4, 'form', 'S_last', S, '', '2027-02-26', D, 'BTC produced in the Q4 shareholder letter')
a('malta-airport', 'second', 'Malta International Airport', 'July to December revenue (passengers only)', 'EUR m', '2026H2', 'skip', 4, 'c_malta_airport/' + std, 'half=2026H2', 'form_d1', 'S_growth', 'a year ago x last half\'s growth', '@guidance', '2027-02-26', 'guess', 'full-year revenue less the first half')
a('labrador', 'main', 'Labrador Iron Ore Royalty', 'revenue (Vale prices)', 'C$ m', '2026Q4', 'caution', 4, 'c_labrador/' + std, q4, 'form', 'benchmark', S, '', '2027-03-10', D, 'quarterly revenue, on the definition in c_labrador/results.md')
a('labrador-world-bank-price', 'second', 'Labrador Iron Ore Royalty', 'revenue (World Bank price)', 'C$ m', '2026Q4', 'no verdict', 4, 'c_labrador/' + std, q4, 'form_wb', 'benchmark', S, '', '2027-03-10', D, 'quarterly revenue, on the definition in c_labrador/results.md')
a('embraer-commercial', 'main', 'Embraer', 'commercial jet revenue', 'US$ m', '2026Q4', 'caution, close', 4, 'c_embraer/' + std, q4, 'form', 'S_yearago', Y, '', '2027-03-11', D, 'Commercial Aviation revenue, October to December')
a('embraer-executive', 'main', 'Embraer', 'business jet revenue', 'US$ m', '2026Q4', 'caution', 4, 'c_embraer_exec/' + std, q4, 'form', 'benchmark', 'average of the same quarter 1 and 2 years ago', '', '2027-03-11', D, 'Executive Aviation revenue, October to December')
for i, co, fig, due in (('cd-projekt', 'cdprojekt', 'sales of products', '2026-11-24'), ('11-bit', '11bit', 'revenue', '2026-11-25')):
    a(i, 'second', {'cdprojekt': 'CD Projekt', '11bit': '11 bit studios'}[co], fig, 'PLN thousand', '2026Q3', 'caution', 4, 'f_steam_players/' + std, f'company={co}', 'forecast', 'simple_avg_last_4', 'average of the last 4 quarters', '', due, 'reported', 'as first printed in the Q3 2026 report')
R.sort(key=lambda r: (r['due'], r['role'], r['id']))
p = H / 'registry.csv'
if (H / 'actuals.csv').exists(): raise SystemExit('results are already being recorded; the registry is fixed')
with open(p, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, C); w.writeheader(); w.writerows(R)
print(len(R), 'lines,', sum(r['role'] == 'main' for r in R), 'main')
