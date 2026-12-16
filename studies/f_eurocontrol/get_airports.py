"""New airport figures: Eurostat refresh, Athens November 2026 and recent months, Fraport's monthly files."""
import sys,pathlib,calendar
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'f_airlines')); import net; net.LOG=H/'requests_log.csv'; net.HERE=H
sys.path.insert(0,str(H.parent/'f_airports')); import operators as op, re
D=H/'data/airports'
src=(H.parent/'f_airports/get_data.py').read_text(encoding='utf-8')
for u,n in [('https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&lang=EN&unit=PAS&tra_meas=PAS_CRD&schedule=TOTAL&tra_cov=TOTAL&freq=M&sinceTimePeriod=2025-01'+''.join('&rep_airp='+a for a in ['EL_LGAV','DE_EDDF','AT_LOWW','CH_LSZH','DK_EKCH','FR_LFPG','FR_LFPO','ES_LEMD','ES_LEBL','ES_LEMG','ES_LEPA']),'eurostat_2026b.json')]:
    s,h,b=net.fetch(u,D/n); print(n,s,len(b),h.get('Last-Modified'))
