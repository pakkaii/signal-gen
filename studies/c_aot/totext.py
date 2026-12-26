"""totext.py FILE: visible text of a saved page."""
import re, sys, html
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
t = re.sub(r"(?is)<(script|style).*?</\1>|<!--.*?-->", " ", t); t = html.unescape(re.sub("<[^>]+>", "\n", t))
print(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t)))
