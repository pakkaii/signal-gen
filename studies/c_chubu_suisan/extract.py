"""Prints the summary-page lines of every saved results document that carry sales figures or forecasts, for typing into printed.csv."""
import pathlib, re, sys, pdfplumber
sys.stdout.reconfigure(encoding='utf-8'); H = pathlib.Path(__file__).resolve().parent
for f in sorted((H / 'data/co').glob('20*.pdf')):
    if len(sys.argv) > 1 and not re.search(sys.argv[1], f.name): continue
    with pdfplumber.open(f) as d: t = '\n'.join((p.extract_text() or '') for p in d.pages[:2])
    print('\n#####', f.name)
    keep = [l for l in t.split('\n') if re.search(r'決算短信|売上高|百万円|年.?月期|通期|累計|訂正|従来の方法|高は|％増|％減|予想', l) and not re.search('配当|純資産|自己資本|株式数|キャッシュ|ページ|資料|将来', l)]
    print('\n'.join(re.sub(r'\s+', ' ', l)[:170] for l in keep[:26]))
