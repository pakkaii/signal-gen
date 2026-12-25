"""text.py file.html : prints the page as plain text"""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t); t = re.sub(r"<[^>]+>", "\n", t)
print(re.sub(r"\s*\n\s*", "\n", html.unescape(t)))
