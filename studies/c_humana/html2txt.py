import re,sys,html,pathlib
sys.stdout.reconfigure(encoding='utf-8')
t=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8',errors='replace')
m=re.search(r'<main.*?</main>',t,re.S); t=m.group(0) if m else t
t=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S); t=re.sub(r'<a [^>]*href="([^"]*)"[^>]*>',r'[\1] ',t)
t=html.unescape(re.sub(r'<[^>]+>','\n',t)); print(re.sub(r'\s*\n\s*','\n',t).strip())
