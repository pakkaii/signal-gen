"""Downloads Indus Motor's quarterly, half-year and annual reports listed on toyota-indus.com/financial-results/
(saved as data/probe/financial-results.html), one at a time, 7 s apart. robots.txt blocks only one theme folder; no terms page found.
Stops at the first refusal (401/403/429) and never retries it."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
sys.stdout.reconfigure(encoding='utf-8')
t = (net.DATA/'probe'/'financial-results.html').read_text(encoding='utf-8', errors='replace')
L = sorted(set(re.findall(r'href="(https://(?:www\.)?toyota-indus\.com/wp-content/uploads/[^"]+\.pdf)"', t, re.I)))
for u in L:
    name = u.rsplit('/', 1)[-1]
    s, h, b = net.fetch(u, net.DATA/'reports'/name)
    print(s, len(b), name, flush=True)
    if s in (401, 403, 429):
        sys.exit('refused')
print('done', len(L))
