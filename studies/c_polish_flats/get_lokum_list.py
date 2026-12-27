"""Lokum's own list of current and periodic reports, asked the way its own page asks (search box, 'show more')."""
import json, re, sys, html
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf8")
U = "https://inwestor.lokum-deweloper.pl/wp-json/mda-rest-api-frontend/reports/get"
ptype, search, tag = sys.argv[1], sys.argv[2], sys.argv[3]
p, more = 1, True
while more:
    form = {"paged": p, "post_type": ptype}
    if search: form["search"] = search
    s, h, b = fetch(U, DATA / f"lists/lk_{tag}_{p}.json", form=form)
    if s != 200: print("STOP", s, b[:300]); break
    j = json.loads(b); n = j["posts"]["pagination"]["max_num_pages"]; more = n > 1   # each page repeats the earlier ones
    if p == 1: print("pages", n, "found", j["posts"]["query"].get("found_posts"), "links on page", len(set(re.findall(r'href="([^"]+)"', j["view"]))), flush=True)
    p += 1
