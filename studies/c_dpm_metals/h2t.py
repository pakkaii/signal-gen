import html,re,sys
s=open(sys.argv[1],encoding='utf8',errors='replace').read()
s=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S)
s=re.sub(r'</t[dh]>',' | ',s); s=re.sub(r'\s+',' ',s); s=re.sub(r'</(tr|p|div|li|h\d)>|<br[^>]*>','\n',s)
t=html.unescape(re.sub(r'<[^>]+>','',s))
sys.stdout.reconfigure(encoding='utf-8'); print('\n'.join(re.sub(r'(\| *)+','| ',l).strip() for l in t.splitlines() if l.strip(' |')))
