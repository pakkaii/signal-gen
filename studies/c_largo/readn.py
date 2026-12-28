"""Prints the sentences of the saved early notices that carry tonnes, prices or guidance (for reading by eye). readn.py FROM TO MAX"""
import sys, re, glob
from get_notices import text
sys.stdout.reconfigure(encoding='utf8')
for f in sorted(glob.glob('data/notices/*.html')):
    d = f[-17:-5]
    if not sys.argv[1] <= d <= sys.argv[2]: continue
    t = text(f); i = t.find('Issued by'); j = t.find('About Largo', i); t = t[i:j if j > 0 else i + 9000]
    t = t.replace('V 2 O 5', 'V2O5').replace('V₂O₅', 'V2O5')
    out = [s[:520] for s in re.split(r'(?<=[.;])\s+(?=[A-Z])', t) if re.search(r'sold|sales|guidance|benchmark|price per lb|/lb|produced|production (of|total|from)', s, re.I) and re.search(r'\d', s)]
    print('=====', d); print('\n'.join('- ' + s for s in out[:int(sys.argv[3])]))
