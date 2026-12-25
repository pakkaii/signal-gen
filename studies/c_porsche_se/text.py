"""text.py file: prints a saved web page as plain text"""
import html, re, sys
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
t = re.sub(r"(?is)<(script|style|svg).*?</\1>", " ", t); t = re.sub(r"(?s)<[^>]+>", "\n", t)
print(re.sub(r"\n\s*\n+", "\n", html.unescape(t)))
