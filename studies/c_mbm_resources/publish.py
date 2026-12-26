"""publish.py FULL OUT: copy of a score output without the columns that hold the company's figures (its site allows private use only)."""
import sys
L = open(sys.argv[1], encoding='utf8').read().splitlines(); i = next(k for k, l in enumerate(L) if l.startswith('quarter  lead')); h = L[i]
a, b = h.index('lead') + 4, h.index('form %') - 2
pct = [l[:a] + l[b:] for l in L[i:]]
open(sys.argv[2], 'w', encoding='utf8', newline='\n').write('\n'.join(L[:i] + ['(columns with ringgit amounts removed; percentages are forecast against reported)'] + pct) + '\n')
