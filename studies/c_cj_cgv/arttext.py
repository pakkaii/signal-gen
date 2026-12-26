"""text.py FILE: the article text of a saved web page."""
import html, re, sys
sys.stdout.reconfigure(encoding="utf-8")
t = open(sys.argv[1], "rb").read(); t = t.decode("utf-8", "replace")
t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S); t = html.unescape(re.sub(r"<[^>]*>", "\n", t)); L = [re.sub(r"\s+", " ", x).strip() for x in t.split("\n")]
print("\n".join(x for x in L if len(x) > 25 or re.search(r"20\d\d[-.]\d\d[-.]\d\d", x)))
