"""SK hynix quarterly revenue from its own newsroom (keyless WordPress JSON feed, no robots.txt: 404 on 25 December 2026).
Saves data/skhynix_posts.json and writes skhynix_reported.csv (one row per results release).
Run: .venv/Scripts/python -I studies/f_korea_exporters/get_skhynix.py"""
import csv, html, json, pathlib, re, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"; DATA.mkdir(exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
API = "https://news.skhynix.com/en/wp-json/wp/v2/posts?per_page=100&_fields=id,date,link,title,content&search="
WORDQ = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def fetch():
    f = DATA / "skhynix_posts.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    posts = {}
    for q in ["financial results", "quarter results", "reports third quarter", "business results"]:
        for page in (1, 2):
            u = API + urllib.parse.quote(q) + f"&page={page}"
            try:
                rows = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
            except Exception as e:
                break
            for r in rows:
                posts[r["id"]] = r
            time.sleep(1)
            if len(rows) < 100:
                break
    out = list(posts.values())
    f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def quarter_of(title):
    t = title.lower()
    m = re.search(r"\b([1-4])q\s?'?(\d{2,4})", t)
    if m:
        y = int(m.group(2)); return (2000 + y if y < 100 else y), int(m.group(1))
    m = re.search(r"fy\s?(\d{2,4})", t)
    if m:
        y = int(m.group(1)); return (2000 + y if y < 100 else y), 4
    m = re.search(r"(first|second|third) quarter (\d{4})", t)
    if m:
        return int(m.group(2)), WORDQ[m.group(1)]
    m = re.search(r"(?:fiscal year |for |reports )(\d{4})[, ]+(?:and )?(?:4q\d\d|fourth quarter)", t)
    if m:
        return int(m.group(1)), 4
    m = re.search(r"(\d{4}) financial results", t)
    if m and "quarter" not in t:
        return int(m.group(1)), 4
    return None


def won(num, unit):
    return float(num.replace(",", "")) * (1000.0 if unit.lower().startswith("trillion") else 1.0)   # billion won


def main():
    rows = {}
    for p in fetch():
        title = html.unescape(p["title"]["rendered"])
        if not re.search(r"(financial|quarter) results|reports .*results|announces .*results", title, re.I) or "interview" in title.lower():
            continue
        yq = quarter_of(title)
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p["content"]["rendered"])))
        if yq is None:
            print("no quarter:", p["date"][:10], title); continue
        y, q = yq
        # quarterly revenue: first "revenue(s) ... X trillion/billion won" phrase that is about the quarter
        cands = [(m.start(), won(m.group(1), m.group(2))) for m in
                 re.finditer(r"revenues?[^.]{0,80}?(?:was|were|of|at|totaled|reached|amounted to|came (?:in )?(?:at|to)|recorded|stood at)\s+(?:KRW\s*)?([\d.,]+)\s+(trillion|billion)\s+won", text, re.I)]
        snippet = text[:420]
        key = (y, q)
        rec = {"year": y, "q": q, "release_date": p["date"][:10], "title": title, "link": p["link"],
               "cands": [round(c[1], 1) for c in cands][:4], "snippet": snippet}
        if key not in rows or p["date"] < rows[key]["release_date"] or (not rows[key]["cands"] and cands):
            rows[key] = rec
    out = sorted(rows.values(), key=lambda r: (r["year"], r["q"]))
    for r in out:
        print(r["year"], r["q"], r["release_date"], r["cands"], "|", r["title"][:60])
    json.dump(out, open(DATA / "skhynix_parsed_review.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
