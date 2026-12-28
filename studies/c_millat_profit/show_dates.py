"""For each saved news page: the printed date, and whether it gives the association's figures for tractors / Millat. Numbers masked."""
import pathlib, re, sys, html
H = pathlib.Path(__file__).resolve().parent
for p in sorted((H / 'data/news').glob('*.html')):
    b = p.read_text('utf8', 'replace')
    pub = re.findall(r'(?i)(?:datePublished|article:published_time)[\\"\s:]*(?:content=)?[\\"\s:]*([0-9T:+.\-Z]{10,30})', b)[:2]
    t = html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', '', b))))
    out = []
    for x in re.split(r'(?<=[.!?]) ', t):
        if re.search(r'(?i)tractor|massey|millat', x) and re.search(r'\d', x) and not re.search('(?i)profit|earning|eps', x):
            y = re.sub(r'\d[\d,.]*', '#', x); out.append(y[:230])
    print('##', p.stem, pub, 'PAMA' if re.search(r'PAMA|Automotive Manufacturers', t) else 'no PAMA')
    for y in out[:3]: print('   -', y)
