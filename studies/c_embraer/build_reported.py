"""Builds reported.csv from the two independent Quartr extractions (extraction/emb_{A,B}-{early,late}.csv agree on every revenue and delivery
figure; A is used). Commercial Aviation revenue as first printed in each quarter's own earnings release (US$m), dated to the date printed in
that release; 2022Q2 is dated to the original release (Quartr's eventDate 2022-08-04; Quartr holds only the November reissue).
Deliveries: model rows the release does not print are 0 (the printed rows always add up to the printed commercial total). From 2024Q4 the
releases give only E1 / E2 counts: E1 (now only the E175) goes to e175 and E2 to e195_e2 (both E2 models carry the same weight, 1.4).
2026Q1: the release text says 6 E1s and 4 E2s, its own chart the reverse; later releases confirm the text, which is used (flagged).
Note: from 2018Q1 Commercial Aviation excludes services (new Services & Support segment); figures are kept as first printed (flagged)."""
import pathlib, re, sys
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf-8')
A = pd.concat([pd.read_csv(H/'extraction'/f'emb_A-{p}.csv') for p in ('early', 'late')]).reset_index(drop=True)
M = ['e170', 'e175', 'e190', 'e195', 'e190_e2', 'e195_e2']
rows = []
for r in A.itertuples():
    d = {m: getattr(r, m) for m in M}
    note = ''
    if all(pd.isna(v) for v in d.values()):
        m1 = re.search(r'(\d+) E1s?\b', r.note or ''); m2 = re.search(r'(\d+) E2s?\b', r.note or '')
        if r.quarter == '2026Q1': e1, e2 = 6, 4; note = 'E1/E2 from the release text (its chart shows the reverse; later releases confirm the text)'
        elif m1 and m2: e1, e2 = int(m1.group(1)), int(m2.group(1)); note = 'E1/E2 family split only'
        else: e1 = e2 = None
        if e1 is not None:
            d = dict.fromkeys(M, 0); d['e175'], d['e195_e2'] = e1, e2
    else:
        d = {m: (0 if pd.isna(v) else v) for m, v in d.items()}
        if sum(d.values()) != r.commercial_total: note = 'model rows do not add up to the total'
    date = '2022-08-04' if r.quarter == '2022Q2' else (r.printed_date if isinstance(r.printed_date, str) and r.printed_date else r.results_date)
    if r.quarter >= '2018Q1' and r.quarter <= '2018Q4': note = (note + '; ' if note else '') + 'new segment basis without services (2017 printed with services)'
    rows.append(dict(quarter=r.quarter, results_date=date, comm_revenue=r.comm_revenue_usd_m, **d, commercial_total=r.commercial_total,
                     source=r.url, note=note))
d = pd.DataFrame(rows).sort_values('quarter'); d.to_csv(H/'reported.csv', index=False)
print(d.drop(columns=['source']).to_string(index=False))
