"""get_pages.py: further pages of the announcement lists, as linked from the first page of each year. Stops at the first refusal."""
import html, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
for y in [2026, 2025, 2024, 2023] + list(range(2020, 2013, -1)):
    f = DATA / f"ann_{y}.html"
    if not f.exists(): continue
    for h in sorted(set(re.findall(r'href="([^"]*set-announcements\?year=\d+&amp;page=\d+)"', f.read_text(encoding="utf-8")))):
        h = html.unescape(h); d = f"ann_{y}_{h.split('page=')[1]}.html"
        s, _, b = fetch(h, DATA / d); print(s, len(b), d, flush=True)
        if s != 200: sys.exit("stopped: " + str(s))
