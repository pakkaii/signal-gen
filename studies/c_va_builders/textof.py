"""Prints the visible text of a saved page: textof.py FILE [start] [length]"""
import re,html,sys
sys.stdout.reconfigure(encoding='utf8')
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'<(script|style|svg).*?</\1>','',t,flags=re.S);t=html.unescape(re.sub(r'<[^>]+>',' ',t));t=re.sub(r'\s+',' ',t)
a=int(sys.argv[2]) if len(sys.argv)>2 else 0;n=int(sys.argv[3]) if len(sys.argv)>3 else 4000
print(len(t));print(t[a:a+n])
