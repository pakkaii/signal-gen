"""Download the PDF attached to each Paradox report page and convert it to text.

The PDF links (host mb.cision.com, the company's regulatory news distributor) are read from
the report pages saved by paradox_get_reports.py. mb.cision.com has no robots.txt (the request
for it returns an S3 "AccessDenied" page), news.cision.com/robots.txt has no Disallow lines.
Waits 6 seconds between requests; one process only. Already-saved files are skipped.

Usage:  python -I paradox_get_pdfs.py
Writes: data/paradox/pdf/<slug>.pdf and .txt (pdftotext -layout, ships with Git for Windows)
"""
import json, os, re, shutil, subprocess, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "data", "paradox")
PDF = os.path.join(P, "pdf")
os.makedirs(PDF, exist_ok=True)
UA = {"User-Agent": "research-script/1.0"}
pdftotext = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"

for f in sorted(os.listdir(os.path.join(P, "pages"))):
    slug = f[:-5]
    h = open(os.path.join(P, "pages", f), encoding="utf8").read()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
    files = json.loads(m.group(1))["props"]["pageProps"].get("files") or []
    urls = [x["Url"] for x in files if x.get("Url", "").lower().endswith(".pdf")]
    if not urls:
        print("no pdf", slug); continue
    dest = os.path.join(PDF, slug + ".pdf")
    if not (os.path.exists(dest) and os.path.getsize(dest) > 20000):
        try:
            req = urllib.request.Request(urls[0], headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                open(dest, "wb").write(r.read())
            print("ok", slug, os.path.getsize(dest), flush=True)
        except Exception as e:
            print("FAIL", slug, e, flush=True)
        time.sleep(6)
    if os.path.exists(dest):
        subprocess.run([pdftotext, "-layout", dest, dest[:-4] + ".txt"], check=False)
        subprocess.run([pdftotext, "-raw", dest, dest[:-4] + ".raw.txt"], check=False)
