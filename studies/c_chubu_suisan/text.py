"""Print a saved page as text (tags removed). text.py FILE [--links] [--mask]"""
import html, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8')
s = pathlib.Path(sys.argv[1]).read_bytes()
m = re.search(rb'charset=["\']?([\w-]+)', s[:3000]); s = s.decode(m.group(1).decode() if m else 'utf-8', 'replace')
s = re.sub(r'(?s)<(script|style).*?</\1>', '', s)
if '--links' in sys.argv: s = re.sub(r'(?s)<a[^>]+href="([^"]+)"[^>]*>', r' [\1] ', s)
s = html.unescape(re.sub(r'<[^>]+>', '\n', s)); s = re.sub(r'\s*\n\s*', '\n', s)
if '--mask' in sys.argv: s = re.sub(r'[0-9０-９]', '#', s)
print(s)
