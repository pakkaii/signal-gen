"""Download everything for the Okuma test into data/.

1. JMTBA (jmtba.or.jp, robots.txt allows all but wp-admin):
   - the statistics page, which links every monthly final report (受注確報, kakuhouYYMM.pdf) from Jan 2009,
     the latest preliminary report (受注速報) and the main-statistics sheet (主要統計);
   - every kakuhou PDF from Jan 2014 on.
2. JPX listed-company search (www2.jpx.co.jp, no robots.txt): Okuma's (6103) disclosure list, and every
   Japanese earnings release (決算短信), reference sheet (決算発表 参考資料) and forecast-revision notice in it.
   (Okuma's own IR library loads its list from xj-storage.jp, whose robots.txt disallows all, so it is not used.)

Rerunnable: files already on disk are skipped.
"""
import os, re, sys, time, json, urllib.request, urllib.parse, http.cookiejar

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
JM = os.path.join(DATA, "jmtba")
OK = os.path.join(DATA, "okuma")
for d in (JM, OK):
    os.makedirs(d, exist_ok=True)
UA = "research-script/0.1 (one-off study)"


def fetch(url, path, opener=None, data=None, force=False):
    if os.path.exists(path) and not force:
        return open(path, "rb").read()
    op = opener or urllib.request.build_opener()
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
    b = op.open(req, timeout=90).read()
    open(path, "wb").write(b)
    time.sleep(1.0)
    return b


# ---------- JMTBA ----------
stats = fetch("https://www.jmtba.or.jp/statistics/", os.path.join(JM, "statistics.html"), force=True).decode("utf-8", "replace")
links = sorted(set(re.findall(r'href="(https://www\.jmtba\.or\.jp/wjmtbap/wp-content/uploads/[^"]+\.pdf)"', stats)))
n = 0
for u in links:
    name = u.rsplit("/", 1)[1]
    m = re.match(r"kakuhou(\d\d)(\d\d)\.pdf", name)
    if m:
        yy = int(m.group(1))
        if yy < 14:
            continue
    elif not (name.startswith("sokuhou") or name.startswith("syuyoutoukei")):
        continue
    fetch(u, os.path.join(JM, name), force=not name.startswith("kakuhou"))
    n += 1
print("JMTBA files:", n)

# ---------- JPX disclosure list for Okuma ----------
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", UA)]
BASE = "https://www2.jpx.co.jp"
r = op.open(BASE + "/tseHpFront/JJK020010Action.do?Show=Show", timeout=60).read().decode("utf-8", "replace")
act = re.search(r'action="([^"]+)"', r).group(1)
q = {"ListShow": "ListShow", "sniMtGmnId": "", "dspSsuPd": "10", "eqMgrCd": "6103", "mgrMiTxtBx": "",
     "dspSsuPdMapOut": "10>10<50>50<100>100<200>200<"}
op.open(BASE + act, data=urllib.parse.urlencode(q).encode(), timeout=60).read()
time.sleep(1)
q = {"BaseJh": "BaseJh", "lstDspPg": "1", "dspGs": "10", "souKnsu": "1", "sniMtGmnId": "JJK020010",
     "dspJnKbn": "0", "dspJnKmkNo": "0", "mgrCd": "61030", "jjHisiFlg": "1"}
det = op.open(BASE + "/tseHpFront/JJK020030Action.do", data=urllib.parse.urlencode(q).encode(), timeout=60).read().decode("utf-8", "replace")
open(os.path.join(OK, "jpx_disclosures.html"), "w", encoding="utf-8").write(det)

rows = []
seen = set()
for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", det, re.S):
    u = re.findall(r"/disc/61030/\d+\.pdf", tr)
    if not u or u[0] in seen:
        continue
    txt = re.sub(r"&\w+;", " ", re.sub(r"<[^>]+>", " ", tr))
    txt = re.sub(r"\s+", " ", txt).strip()
    dm = re.match(r"(\d{4}/\d\d/\d\d) (.*)", txt)
    if not dm:
        continue
    seen.add(u[0])
    rows.append({"date": dm.group(1).replace("/", "-"), "title": dm.group(2).strip(), "url": BASE + u[0]})
keep = [x for x in rows if re.search(r"決算短信|参考資料|修正|差異", x["title"]) and not re.match(r"[A-Za-z(（]", x["title"])]
json.dump(rows, open(os.path.join(OK, "jpx_disclosures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in keep:
    fetch(x["url"], os.path.join(OK, x["url"].rsplit("/", 1)[1]))
print("JPX disclosures listed:", len(rows), "downloaded:", len(keep))

# ---------- Wayback Machine copies of old JMTBA preliminary reports (outside source) ----------
# JMTBA keeps only the latest preliminary report (受注速報) online. The Internet Archive (web.archive.org,
# no robots.txt) holds copies of many earlier ones; they are used only to measure how much the preliminary
# figure differs from the final one, and when each preliminary was posted.
WB = os.path.join(DATA, "wayback_sokuhou")
os.makedirs(WB, exist_ok=True)
cdx_url = ("https://web.archive.org/cdx/search/cdx?url=jmtba.or.jp/*&filter=original:.*sokuhou.*\\.pdf"
           "&filter=statuscode:200&collapse=urlkey&fl=timestamp,original")
cdx = fetch(cdx_url, os.path.join(WB, "cdx.txt"), force=True).decode("utf-8", "replace")
got = 0
for line in cdx.splitlines():
    parts = line.split()
    if len(parts) != 2:
        continue
    ts, orig = parts
    name = re.sub(r"[^A-Za-z0-9_.-]", "_", orig.split("jmtba.or.jp", 1)[1].strip("/"))
    path = os.path.join(WB, name)
    try:
        fetch(f"https://web.archive.org/web/{ts}id_/{orig}", path)
        got += 1
    except Exception as e:
        print("wayback fail", orig, e)
print("Wayback preliminary reports:", got)
