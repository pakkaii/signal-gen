"""text.py FILE [regex]: plain text of a saved page."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = open(sys.argv[1], encoding="utf-8", errors="replace").read()
s = re.sub(r"(?s)<(script|style).*?</\1>", " ", t)
s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))
if len(sys.argv) < 3:
    print(s)
else:
    for m in re.finditer(sys.argv[2], s):
        print("...", s[max(0, m.start() - 300): m.end() + 700], "\n")
