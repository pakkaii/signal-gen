"""Mowi: harvest volume (tonnes gutted weight) per quarter, read from the quarterly report PDFs listed on
mowi.com/investors/reports/, with release dates from the company's own news posts (WordPress feed) where found.

Run:  .venv/Scripts/python -I studies/f_europe_exporters/get_mowi.py
Writes mowi_reported.csv. Nothing is typed by hand.
"""
import csv
import datetime as dt
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402
import pdftext  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PAGE = "https://mowi.com/investors/reports/"
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def report_links():
    b = C.get(PAGE, cache="mowi/reports.html").decode("utf-8", "replace")
    out = []
    for u, t in re.findall(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', b, flags=re.S):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
        if t.lower().startswith("report") and u not in out:
            out.append(u)
    return out


def post_dates():
    """Release dates: the company's results news posts (title mentions a quarter or a record year)."""
    out = []
    for f in sorted((C.DATA / "mowi").glob("posts_*.json")):
        for p in json.loads(f.read_bytes()):
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p["content"]["rendered"])))
            if re.search(r"(?i)operational (EBIT|profit)", t) and re.search(r"(?i)quarter", t):
                out.append(p["date"][:10])
    return sorted(set(out))


def main():
    for q in ("harvest+volume", "operational+EBIT", "quarter"):
        for page in (1, 2, 3):
            try:
                b = C.get(f"https://mowi.com/wp-json/wp/v2/posts?search={q}&per_page=100&page={page}&_fields=date,title,link,content", cache=f"mowi/posts_{q}_{page}.json", tries=1)
            except Exception:  # noqa: BLE001
                break
            if len(json.loads(b)) < 100:
                break
    posts = post_dates()
    # 1. anchors: the company's own results news posts that print the quarter's harvest with the year-ago figure in brackets
    val, src = {}, {}
    for f in sorted((C.DATA / "mowi").glob("posts_*.json")):
        for p in json.loads(f.read_bytes()):
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p["content"]["rendered"])))
            m = re.search(r"(?i)harvest volumes?[^.]{0,80}?([\d][\d ,]{4,9}) ?(?:tonnes|tons|GWT)[^.(]{0,40}\(([\d ,]{5,9})", t)
            if m and "quarter" in t[max(0, m.start() - 200):m.end()].lower():
                d = dt.date.fromisoformat(p["date"][:10])
                qe = dt.date(d.year, ((d.month - 1) // 3) * 3 + 1, 1) - dt.timedelta(days=1)
                cur, ya = (int(re.sub(r"\D", "", x)) for x in m.groups())
                val[qe.isoformat()] = cur
                src[qe.isoformat()] = (p["link"], "news post")
                val.setdefault(qe.replace(year=qe.year - 1).isoformat(), ya)
                src.setdefault(qe.replace(year=qe.year - 1).isoformat(), (p["link"], "year-ago figure in a news post"))
    # 2. every quarterly report PDF: the key-figures row "Harvest volume (GWT)  current  year-ago ..."
    #    (some PDFs come out with letters substituted, but the digits survive, so the label is matched loosely)
    pairs = []
    for u in report_links():
        name = "mowi/" + C.key(u) + ".pdf"
        try:
            C.get(u, cache=name, timeout=300)
            t = pdftext.extract(str(C.DATA / name))
        except Exception as e:  # noqa: BLE001
            print("FAIL", u[-50:], repr(e)[:80])
            continue
        flat = re.sub(r"\s+", " ", t if isinstance(t, str) else "\n".join(t))
        for h in re.finditer(r"(?i)[a-z]ar.est .olume[^|0-9]{0,30}((?:[| ]*\d{2,3}[s ]\d{3}){2,6})", flat):
            v = [int(re.sub(r"\D", "", x)) for x in re.findall(r"\d{2,3}[s ]\d{3}", h.group(1))]
            if len(v) >= 2 and 40000 < v[0] < 260000 and 40000 < v[1] < 260000:
                pairs.append((v[0], v[1], u))
                break
    print("anchors from news posts:", len(val), "| reports with a harvest row:", len(pairs))
    # 3. chain: a report belongs to quarter q when its year-ago figure matches the known figure for q minus one year
    def shift(pe, years):
        d = dt.date.fromisoformat(pe)
        return d.replace(year=d.year + years).isoformat()
    changed = False     # the chain is switched off: it produced two false matches (see deep_results.md), so only the news posts are used
    while changed:
        changed = False
        for cur, ya, u in pairs:
            for pe, v in list(val.items()):
                if abs(v - ya) <= 0.003 * v and shift(pe, 1) not in val:
                    val[shift(pe, 1)], src[shift(pe, 1)], changed = cur, (u, "quarterly report, matched by its year-ago figure"), True
                if abs(v - cur) <= 0.003 * v and shift(pe, -1) not in val:
                    val[shift(pe, -1)], src[shift(pe, -1)], changed = ya, (u, "year-ago column of the next year's quarterly report"), True
    rows = []
    for pe in sorted(val):
        end = dt.date.fromisoformat(pe)
        cand = [d for d in posts if 20 <= (dt.date.fromisoformat(d) - end).days <= 60]
        ya = val.get(shift(pe, -1), "")
        rows.append({"period_end": pe, "value": val[pe], "yearago_same_filing": ya, "release_date": cand[0] if cand else "",
                     "source_url": src[pe][0], "note": "harvest volume, tonnes gutted weight; " + src[pe][1] + ("" if cand else "; release date not found in the news feed")})
    with open(C.HERE / "mowi_reported.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("mowi", len(rows), "quarters", rows[0]["period_end"], "to", rows[-1]["period_end"], ";", sum(1 for r in rows if r["release_date"]), "with a release date")
    print(" ".join(f"{r['period_end'][2:7]}:{r['value']}{'' if r['release_date'] else '*'}" for r in rows))


if __name__ == "__main__":
    main()
