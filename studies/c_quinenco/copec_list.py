"""Empresas Copec: the file list its own results page loads (MZ file service, no robots file). Names and dates only."""
import json
from net import fetch, DATA
print("robots", fetch("https://apicatalog.mziq.com/robots.txt")[0], fetch("https://api.mziq.com/robots.txt")[0])
CID = "2c7d0209-3b35-4923-b572-0641f3455454"
CATS = ["press-release", "analisis_razonado", "historical-data", "operational_spreadsheets"]
s, h, b = fetch(f"https://apicatalog.mziq.com/filemanager/company/{CID}/filter/categories/meta", DATA / "copec/catalogue.json",
                post=json.dumps(dict(categoryInternalNames=CATS, language="es_ES", published=True)).encode())
m = json.loads(b)["data"]["document_metas"]
print(s, len(m))
for d in sorted(m, key=lambda d: (d["category_internal_name"], d["file_date"])):
    print(d["category_internal_name"][:12], d["file_date"][:10], d.get("file_year"), d.get("file_quarter"), "|", (d.get("file_title") or "")[:60], "|", (d.get("file_published_date") or "")[:10], d["file_name_original"][:50])
