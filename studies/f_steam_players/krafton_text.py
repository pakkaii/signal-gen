"""Print the readable text of a saved HTML page (argument: path)."""
import re, html, sys
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
t = re.sub(r'<(br|/p|/div|/li|/tr|/h\d)[^>]*>', '\n', t, flags=re.I)
t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
t = re.sub(r'[ \t\r]+', ' ', t); t = re.sub(r'\n\s*\n+', '\n', t)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
print(t)
