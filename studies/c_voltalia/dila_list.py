"""Folder listings of the French open archive of company notices (DILA, open licence 2.0). Prints name, time and size of files in a window of days. Usage: dila_list.py 2019/07 20 31"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
ym, a, z = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
prov = sys.argv[4] if len(sys.argv) > 4 else 'EQS'
s, h, b = net.fetch(f'https://echanges.dila.gouv.fr/OPENDATA/AMF/{prov}/{ym}/', net.DATA/f'dila_{prov}_{ym.replace("/", "_")}.html')
print(ym, s, len(b)); t = b.decode('latin-1')
for n, d, k in re.findall(r'href="([^"?/]+)">.*?</a>\s+(\S+ \S+)\s+(\S+)', t):
    m = re.search(r'_(\d{8})', n)
    if m and a <= int(m[1][6:]) <= z: print(n, d, k)
