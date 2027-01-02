"""Prints titles and dates from the saved list, filtered by a pattern."""
import html, json, re, sys
import net
d = json.loads((net.DATA / 'list.json').read_text(encoding='utf-8')); L = json.loads(d['result'])
rx = sys.argv[1] if len(sys.argv) > 1 else '.'; n = 0
for e in sorted(L, key=lambda e: (e['DATE_TIME'][6:10], e['DATE_TIME'][3:5], e['DATE_TIME'][:2])):
    t = ' '.join(html.unescape(re.sub('<.*?>', ' ', e['TITLE'])).split())
    if re.search(rx, t, re.I): n += 1; print(e['DATE_TIME'], t[:150], e['FILE_LINK'].split('/sehk/')[-1], e.get('FILE_INFO', ''))
print(n, 'of', len(L))
