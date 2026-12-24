import re,html,sys,pathlib
for f in sorted(pathlib.Path('data/news').glob('*.html')):
    t=f.read_text(encoding='utf-8',errors='replace'); t=re.sub(r'(?s)<(script|style).*?</\1>','',t); t=re.sub(r'</t[dh]>',' | ',t); t=re.sub(r'</(p|tr|li|h\d|div)>','\n',t); t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'[ \t\xa0]+',' ',t)
    L=[l.strip() for l in t.split('\n') if l.strip(' |')]
    (pathlib.Path('data/news')/(f.stem+'.txt')).write_text('\n'.join(L),encoding='utf-8')
