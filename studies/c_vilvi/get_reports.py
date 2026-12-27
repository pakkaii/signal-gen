"""Downloads the quarterly reports from the Nasdaq Baltic exchange, 10 seconds apart, through net.py.
Files already here are kept. Stops for good at the first answer that is not a normal PDF. Nothing is shown of the contents.
Usage: get_reports.py [max number of downloads]"""
import json, re, sys, pathlib, shutil
import net
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
STOP = D / "STOPPED.txt"
if STOP.exists(): sys.exit("stopped earlier: " + STOP.read_text())
OLD = H.parent / "idea_scout/notes/round11/files"
def choose(co, page, first):
    s = (D / page).read_text(encoding="utf8", errors="replace")
    links = list(dict.fromkeys(re.findall(r'href="([^"]*upload/reports/[^"]*_en[^"]*\.pdf)"', s)))
    out = {}
    for y in range(2007, 2027):
        for q in range(1, 5):
            c = [l for l in links if re.search(rf"/{y}_q{q}_en", l) and "solo" not in l] if co == "vlp" else [l for l in links if re.search(rf"/{y}_q{q}_en", l)]
            if not c or not first(y, q): continue
            c.sort(key=lambda l: (0 if "con_ias" in l else 1 if "con" in l else 2, l))
            out[f"{co}_{y}Q{q}"] = c
    return out
want = choose("vlp", "vlp_reports.html", lambda y, q: True)
want.update(choose("pzv", "pzv_rep.html", lambda y, q: y < 2020 or (y, q) >= (2022, 3)))
json.dump(want, open(D / "links.json", "w"), indent=1)
if "--list" in sys.argv: sys.exit(f"{len(want)} reports")
have = {}                                              # copies saved by earlier agents, same address
for f in OLD.glob("*_work/*.pdf"):
    m = re.match(r"(vlp|pzv)_(\d{4})_q(\d)", f.name)
    if m: have.setdefault(f"{m[1]}_{m[2]}Q{m[3]}", f)
n, limit = 0, int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
for k, c in want.items():
    dest = D / "rep" / f"{k}.pdf"
    if dest.exists(): continue
    if k in have:
        dest.parent.mkdir(exist_ok=True); shutil.copy2(have[k], dest); continue
    if n >= limit: break
    url = c[0] if c[0].startswith("http") else "https://nasdaqbaltic.com" + c[0]
    st, hd, body = net.fetch(url); n += 1
    if st != 200 or not body.startswith(b"%PDF"):
        STOP.write_text(f"{k} {url} {st}"); sys.exit(f"STOP {k} {st} {len(body)}")
    dest.parent.mkdir(exist_ok=True); dest.write_bytes(body)
    print(k, st, len(body), flush=True)
print("done", n)
