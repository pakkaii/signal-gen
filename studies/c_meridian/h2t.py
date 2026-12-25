"""HTML file -> plain text on stdout. Usage: h2t.py file"""
import re,html,sys
t=open(sys.argv[1],encoding='utf-8').read()
t=re.sub(r'(?s)<(script|style).*?</\1>','',t); t=html.unescape(re.sub(r'<[^>]+>','\n',t)); print(re.sub(r'\s*\n\s*','\n',t))
