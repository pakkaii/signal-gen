"""Print the visible text of a saved page; --mask hides every digit."""
import re, sys, html, pathlib
s = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8', errors='replace')
s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', s); s = html.unescape(re.sub(r'(?s)<[^>]+>', '\n', s)); s = re.sub(r'\s*\n\s*', '\n', s)
print(re.sub(r'\d', '#', s) if '--mask' in sys.argv else s)
