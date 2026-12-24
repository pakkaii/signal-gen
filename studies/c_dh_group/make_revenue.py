"""Segment revenue of every quarter as first printed, from the workbook published with each report -> revenue.csv (HUF m).
Also saves data/all_columns.csv: every quarter column of every workbook, to see later restatements. Report dates: dates.csv (date printed inside the report)."""
import io, re, pathlib
import numpy as np, openpyxl, pandas as pd
H = pathlib.Path(__file__).resolve().parent
SEG = {'FRANCHISE': 'franchise', 'PÉNZÜGYI': 'fin', 'SAJÁT IRODA': 'own', 'KAPCSOLÓDÓ': 'related', 'INGATLAN BEF': 'invest', 'EGYÉB': 'other', 'INGATLANSZOLG': 'prop', 'DH TOTAL': 'total', 'DH GROUP TOTAL': 'total', 'KONSZOLIDÁLT': 'total'}
def quarter(t):
    m = re.search(r'(20\d\d)\D{0,3}?\s*0?(\d{1,2})\W+0?(\d{1,2})\b', re.sub(r'\s+', ' ', str(t)))
    if not m or 'ltoz' in str(t): return None
    y, a, b = map(int, m.groups()); return f'{y}Q{b // 3}' if b % 3 == 0 and b - a in (2, 3) else None      # '2016 3.-6. hó' is a slip of theirs for 4 to 6
num = lambda v: float(v) if isinstance(v, (int, float)) else float(v.replace(' ', '')) if isinstance(v, str) and re.fullmatch(r'-?[\d ]+(\.\d+)?', v) else np.nan
def read(f):
    w = openpyxl.load_workbook(io.BytesIO(f.read_bytes()), data_only=True); sh = [s for s in w if 'szegmens' in s.title.lower() and 'PL' in s.title and '-2024' not in s.title]; assert len(sh) == 1, (f.stem, [s.title for s in w])
    seg = cols = None; out = []; thousand = False
    for r in sh[0].iter_rows(values_only=True):
        t = [str(c).strip() for c in r if c is not None]; j = ' '.join(t); thousand |= 'e Ft' in j; name = next((v for k, v in SEG.items() for c in t if c.upper().startswith(k) and len(c) < 45 and sum(isinstance(x, (int, float)) for x in r) == 0), None)
        if name: seg, done = name, False
        q = {i: quarter(c) for i, c in enumerate(r) if isinstance(c, str) and quarter(c)}
        if q: cols = q
        lab = next((c for c in r if isinstance(c, str)), '')
        if seg and cols and not done and re.match(r'(Értékesítés nettó árbevétele|Árbevétel összesen)', lab.strip()):
            seen = set()
            for i, k in cols.items():
                if k in seen: continue
                seen.add(k); out.append((seg, k, num(r[i])))
            done = True
    d = pd.DataFrame(out, columns=['seg', 'q', 'v']); d['v'] /= 1000 if thousand else 1; return d.pivot(index='q', columns='seg', values='v')
if __name__ == '__main__':
    A = []
    for f in sorted((H / 'data/annex').glob('*.bin')):
        if f.read_bytes()[:2] != b'PK': continue      # 2021Q3: a second PDF, not a workbook; typed from the report into hand_revenue.csv
        d = read(f); d.insert(0, 'report', f.stem); A.append(d.reset_index())
    A = pd.concat(A + [pd.read_csv(H / 'hand_revenue.csv').drop(columns='source')]); A['report'] = A.report.astype(str)
    for c in ['franchise', 'own', 'related', 'invest', 'prop']:
        if c not in A: A[c] = np.nan
    A['prop_all'] = A.prop.fillna(A.franchise + A.own + A.related); A['gap'] = A.total - A.fin - A.prop_all - A.invest.fillna(0) - A.other; A.round(3).to_csv(H / 'data/all_columns.csv', index=False)
    first = A[A.report == A.q].copy(); print(len(first), 'quarters; largest gap between printed total and sum of segments:', first.gap.abs().max()); print(first[first.gap.abs().gt(1) | first.gap.isna()].to_string())
    old = A[(A.q < '2017Q1')].sort_values('report').drop_duplicates('q'); F = pd.concat([old, first]).sort_values('q')
    D = pd.read_csv(H / 'dates.csv').query("kind=='report'").set_index('quarter').date; F['public'] = F.report.map(D)
    I = pd.read_csv(H / 'italy_revenue.csv').set_index('quarter').italy if (H / 'italy_revenue.csv').exists() else pd.Series(dtype=float); F['italy'] = F.q.map(I); F.loc[F.q < '2022', 'italy'] = 0
    F = F.rename(columns={'q': 'quarter'}).drop(columns='prop').rename(columns={'prop_all': 'prop'}); F[['quarter', 'public', 'report', 'fin', 'prop', 'total', 'italy', 'franchise', 'own', 'related', 'invest', 'other']].round(2).to_csv(H / 'revenue.csv', index=False)
