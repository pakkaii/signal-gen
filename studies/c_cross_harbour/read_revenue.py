"""Prints the lines that give motoring school revenue in each results announcement (figures now visible, after the rules were fixed)."""
import pathlib, re, sys, pypdfium2
sys.stdout.reconfigure(encoding='utf-8')
for f in sorted(pathlib.Path('data/results').glob('*.pdf')):
    t = re.sub(r'\s+', ' ', ' '.join(p.get_textpage().get_text_range() for p in pypdfium2.PdfDocument(f)))
    print('##', f.name)
    for m in re.finditer(r'(Revenue from external customers|Revenue from ?contracts with customers within the scope of HKFRS 15|Course fee from motoring school operation|(Total )?r?R?eportable segment revenue|motoring school operations? (has )?recorded an? \w+ in (turnover|revenue))(.{0,110})', t): print('  ', m[1][:60], '|', m[m.lastindex])
