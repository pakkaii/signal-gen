"""Reads the ONS hourly generation files (data/ons/*.parquet; ONS open data, CC-BY) and writes daily output (MWh) of Eneva's thermal plants,
matched by the plant's official registration code (CEG), to plants_daily.csv. Names are not used: ONS renamed every plant in May 2026
(e.g. 'Maranhao III' became 'UT.MARANHAO 3'). Every name seen under each code is printed, with first and last day of output.

WINDOWS and CAPACITY were fixed on 19 Dec 2026 before any Eneva generation figure was read, from Eneva's own release text, by an
agent told to report only dates and capacities (see frozen_choices.json 'plants_rule'). Where two Eneva documents give different
days, the date in the first-published document is used. The 2026 changes (Pecem II, Itaqui, Azulao I) were added after the
figures were extracted, from the 2Q26 and 3Q26 operational releases, applying the same rule."""
import glob, pathlib, pandas as pd
H = pathlib.Path(__file__).resolve().parent
CEG = {'UTE.CM.MA.029700-3.01': 'Itaqui', 'UTE.CM.CE.030098-5.01': 'Pecem II', 'UTE.CM.CE.029720-8.01': 'Pecem I',
       'UTE.GN.MA.030202-3.01': 'Maranhao IV', 'UTE.GN.MA.030203-1.01': 'Maranhao V', 'UTE.GN.MA.030800-5.01': 'Maranhao III',
       'UTE.GN.MA.030196-5.01': 'Nova Venecia 2', 'UTE.GN.MA.031193-6.01': 'Parnaiba IV', 'UTE.GN.MA.040562-0.01': 'Parnaiba V',
       'UTE.GN.RR.044619-0.01': 'Jaguatirica II', 'UTE.GN.SE.032228-8.01': 'Porto de Sergipe I', 'UTE.GN.CE.028357-6.01': 'Fortaleza',
       'UTE.GN.ES.030054-3.01': 'LORM', 'UTE.PE.ES.029664-3.01': 'Viana', 'UTE.GN.ES.056350-1.01': 'Viana I', 'UTE.GN.ES.056045-6.01': 'Povoacao I',
       'UTE.PE.MA.029705-4.01': 'Geramar I', 'UTE.PE.MA.029668-6.01': 'Geramar II', 'UTE.GN.AM.035071-0.01': 'Azulao I'}
OPEN = ('2013-01-01', None)          # built by Eneva (or MPX): from the first day ONS shows output
WINDOWS = {
    'Itaqui': [('2013-01-01', '2026-08-31')],   # COD 5 Feb 2013, 100%; held for sale and deconsolidated from Sep 2026 (3Q26 op release: 'considera apenas jul/26 e ago/26')
    'Pecem II': [('2013-01-01', '2026-03-31')],   # deconsolidated from 2Q26 (sale closed 31 Aug 2026), as the 2Q26 op release says; COD 18 Oct 2013; 50% sold to E.ON 14 Jul 2014, bought back 13 Apr 2018; only half sold, and the 1Q17 total says it includes Pecem II, so counted throughout
    'Maranhao IV': [OPEN], 'Maranhao V': [OPEN],         # Parnaiba I, consolidated throughout
    'Maranhao III': [OPEN],           # Parnaiba II: tests from 2014, COD 1 Jul 2016
    'Nova Venecia 2': [OPEN],         # Parnaiba III (with Parnaiba VI's steam turbine from March 2025)
    'Parnaiba IV': [OPEN], 'Parnaiba V': [OPEN],         # Parnaiba V: tests from Jul 2022, COD 16 Nov 2022
    'Jaguatirica II': [OPEN],         # Roraima; first unit COD 15 Feb 2022
    'Azulao I': [OPEN],               # Amazonas; COD Aug 2026; first ONS output 12 Aug 2026 (its June commissioning test is not in ONS)
    'Porto de Sergipe I': [('2022-10-03', None)],        # acquisition of CELSE closed 3 Oct 2022
    'Fortaleza': [('2022-08-23', None)],                 # UTE Fortaleza (CGTF) acquisition closed 23 Aug 2022; hibernating since Dec 2023, not sold
    'LORM': [('2024-10-25', None)], 'Viana': [('2024-10-25', None)], 'Viana I': [('2024-10-25', None)], 'Povoacao I': [('2024-10-25', None)],   # from BTG, closed 25 Oct 2024
    'Geramar I': [('2024-12-14', None)], 'Geramar II': [('2024-12-14', None)],   # 100% on 14 Dec 2024 per the 4Q24 operational release (results release: 11 Dec)
    # Pecem I: excluded (equity-accounted 50%, left out of the totals of the time, sold 15 May 2015, before generation totals began in 3Q16)
}
CAPACITY = [('Itaqui', 360, '2013-02-05'), ('Pecem II', 365, '2013-10-18'), ('Maranhao IV', 338, '2013-04-12'), ('Maranhao V', 338, '2013-04-12'),
            ('Maranhao III', 519, '2016-07-01'), ('Nova Venecia 2', 176, '2013-10-22'), ('Nova Venecia 2', 90, '2025-03-01'), ('Parnaiba IV', 56, '2013-12-12'),
            ('Parnaiba V', 386, '2022-11-16'), ('Jaguatirica II', 141, '2022-05-24'), ('Porto de Sergipe I', 1593, '2022-10-03'), ('Fortaleza', 327, '2022-08-23'),
            ('LORM', 240, '2024-10-25'), ('Viana', 175, '2024-10-25'), ('Viana I', 37.5, '2024-10-25'), ('Povoacao I', 75, '2024-10-25'),
            ('Geramar I', 166, '2024-12-14'), ('Geramar II', 166, '2024-12-14'), ('Azulao I', 295, '2026-08-05')]     # MW (Maranhao IV and V split Parnaiba I's 676 MW evenly; LORM includes LORM 1)


if __name__ == '__main__':
    parts, seen = [], []
    for p in sorted(glob.glob(str(H/'data/ons/*.parquet'))):
        d = pd.read_parquet(p, columns=['din_instante', 'nom_usina', 'ceg', 'val_geracao'])
        d = d[d.ceg.isin(CEG)].copy()
        d['val'] = pd.to_numeric(d.val_geracao, errors='coerce'); d['day'] = d.din_instante.dt.normalize()
        seen.append(d.groupby(['ceg', 'nom_usina']).agg(first=('day', 'min'), last=('day', 'max'), hours=('val', 'size'), mwh=('val', 'sum')).reset_index())
        parts.append(d.groupby(['day', 'ceg']).agg(mwh=('val', 'sum'), hours=('val', 'size')).reset_index())
        print(pathlib.Path(p).name, len(d), flush=True)
    s = pd.concat(seen).groupby(['ceg', 'nom_usina']).agg(first=('first', 'min'), last=('last', 'max'), mwh=('mwh', 'sum')).reset_index()
    s['label'] = s.ceg.map(CEG); print(s.sort_values(['label', 'first']).to_string(index=False)); s.to_csv(H/'ons_names_seen.csv', index=False)
    a = pd.concat(parts); a['label'] = a.ceg.map(CEG)
    hrs = a.groupby('day').hours.sum()
    a = a.groupby(['day', 'label']).mwh.sum().unstack().fillna(0)
    a.round(1).to_csv(H/'plants_daily.csv')
    full = pd.date_range(a.index.min(), a.index.max(), freq='D'); gaps = full.difference(a.index)
    print('days with no rows at all:', len(gaps), list(gaps[:10].date))
    print(a.resample('QE').sum().div(1000).round(0).tail(12).to_string())
