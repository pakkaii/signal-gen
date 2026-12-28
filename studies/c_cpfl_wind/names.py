"""First check, names only: which plants of ONS's table of plants per cluster (usina_conjunto) could be CPFL's. No output is read or printed."""
import pandas as pd, unicodedata, sys
from net import DATA
sys.stdout.reconfigure(encoding='utf-8')
n = lambda s: unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().upper()
P = 'SANTA CLARA|MORRO DOS VENTOS|RENASCEN|EURUS|BLOCO|MACACOS|GAMELEIRA|BONS VENTOS|CANOA Q|ENACEL|ICARAIZINHO|FORMOSA|CHEIROSA|ATLANTICA|CAMPO DOS VENTOS|ARACATI|PARACURU|FOZ DO|ROSA DOS|TAIBA|LAGOA DO MATO|URSULA|SAO BENEDITO|SAO DOMINGOS|SAO MARTINHO|COSTA BRANCA|JUREMAS|PEDRA PRETA|COSTA DAS DUNAS|FAROL|FIGUEIRA'
d = pd.read_csv(DATA/'usina_conjunto.csv', sep=None, engine='python').fillna('').astype(str)
d = d[d.id_tipousina.str.contains('EO') | d.ceg.str.startswith('EOL')]
m = (d.nom_conjunto+' '+d.nom_usina).map(n).str.contains(P); k = set(d[m].id_ons_conjunto)-{''}
x = d[m | d.id_ons_conjunto.isin(k)][['estad_id', 'id_ons_conjunto', 'nom_conjunto', 'id_ons_usina', 'nom_usina', 'ceg', 'dat_iniciorelacionamento', 'dat_fimrelacionamento']].sort_values(['estad_id', 'id_ons_conjunto', 'nom_usina'])
print(x.to_csv(index=False, sep='|'))
