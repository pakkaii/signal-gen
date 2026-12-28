"""PRIO: the file lists behind its notices and results pages (category names stand in those pages). Robots of each file host first.
The list goes to data/ (local). A 404 for robots means there is none."""
import json, sys
from net import fetch, DATA, CID, FILES
for h in FILES:
    if (DATA / "robots_checked.txt").exists() and h in (DATA / "robots_checked.txt").read_text(): continue
    s, _, b = fetch(f"https://{h}/robots.txt"); print(h, "robots", s, len(b))
    if s == 200: print(b.decode("utf8", "replace")[:1500])
    if s not in (200, 404): sys.exit("stopped")
    if s == 200: sys.exit("read it first")
    open(DATA / "robots_checked.txt", "a").write(f"{h} {s}\n")
CATS = ["comunicado-ao-mercado-e-fatos-relevantes", "central-release-resultados-trimestrais", "central-demonstracoes-financeiras", "central-demonstracoes-financeiras-dolar"]
s, h, b = fetch(f"https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta", DATA / "catalogue.json",
                post=json.dumps(dict(categoryInternalNames=CATS, language="pt_BR", published=True)).encode())
print("list", s, len(b))
