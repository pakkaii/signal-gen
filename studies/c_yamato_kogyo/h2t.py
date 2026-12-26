"""h2t.py FILE: prints the text of a saved web page (tags removed)."""
import html, re, sys
s = open(sys.argv[1], encoding="utf8", errors="replace").read()
s = re.sub(r"(?s)<(script|style).*?</\1>", "", s)
s = re.sub(r"<(br|/p|/tr|/li|/h\d|/div)[^>]*>", "\n", s)
print(re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", " ", s))))
