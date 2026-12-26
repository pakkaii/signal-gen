"""Station rows in each quarter-end file that could be JSW Energy's: names and capacity only (no output figures)."""
import glob, warnings, re, pandas as pd, sys, collections
warnings.simplefilter('ignore')
rx = re.compile(r'JSW|TORANGALL|VIJAYANAG|RATNAGIRI|JALIPA|KAPURDI|KARCHAM|BASPA|IND.?BARATH|UTKAL|MAHANADI|AKALTARA|KUTEHR|KUTHER|NANDYAL|RAJ WEST|BARMER|SALBONI', re.I)
seen = collections.OrderedDict()
for p in sorted(glob.glob('data/dgr/*.xls')):
    d = pd.read_excel(p, header=None).fillna('').astype(str); q = p[-29:-19] if 0 else re.search(r'dgr2_(\S+?)_from', p)[1]
    for i, r in d.iterrows():
        n = next((v.strip() for v in r if v.strip()), '')
        if rx.search(' '.join(r)): 
            txt=[v.strip()[:45] for v in r if v.strip()]
            k=(' | '.join(txt[:2])); seen.setdefault(k, []).append(q)
for k, v in seen.items(): print(k, '::', v[0], v[-1], len(v))
