"""Shows the text of a saved company page with every digit hidden (used before the freeze)."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
t = open(sys.argv[1], encoding="utf8").read()
t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
t = re.sub(r"\d", "#", t)
pat = sys.argv[2] if len(sys.argv) > 2 else None
w = int(sys.argv[3]) if len(sys.argv) > 3 else 400
if pat:
    last = -9999
    for m in re.finditer(pat, t, flags=re.I):
        if m.start() - last > w:
            print("...", t[max(0, m.start() - w):m.end() + w], "\n")
            last = m.start()
else:
    print(t)
