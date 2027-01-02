"""Midland Holdings' notices from Hong Kong's exchange (written permission reported by the owner on 21 December 2026).
One request at a time, at least 10 s apart (net.py). Stops for good at the first answer other than 200. Can be restarted.
get_papers.py list -> documents.csv (kind, period, date, time, link); get_papers.py get -> data/pdf and data/txt"""
import csv, datetime as dt, html, json, pathlib, re, sys
import net
H = pathlib.Path(__file__).resolve().parent
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"


def rows():
    d = json.loads((H / "data/hk/list1200.json").read_text(encoding="utf-8"))
    L = json.loads(d["result"]) if isinstance(d["result"], str) else d["result"]
    c = lambda s: " ".join(html.unescape(re.sub("<.*?>", " ", s)).split())
    for e in L:
        yield dt.datetime.strptime(e["DATE_TIME"], "%d/%m/%Y %H:%M"), c(e["TITLE"]), c(e["LONG_TEXT"]), e["FILE_LINK"].split("/sehk/")[-1]


def make_list():
    out = []
    for D, t, k, u in sorted(rows()):
        if not u.endswith(".pdf") or D.year < 2008: continue
        if re.search(r"\bInterim Results\b", k) and re.search("interim results", t, re.I): out.append(("results", f"{D.year}H1", D, u))
        elif re.search(r"\bFinal Results\b", k) and re.search("annual results", t, re.I): out.append(("results", f"{D.year - 1}FY", D, u))
        elif re.search(r"Revision of Information in Published Preliminary", k): out.append(("correction", "", D, u))
        elif re.search(r"Profit Warning|Business Update|Inside Information", k) and "Cancelled" not in k and not re.search("IC&I|OFFER", t): out.append(("alert", "", D, u))
    with open(H / "documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("kind period date time link".split())
        for k, p, D, u in out: w.writerow([k, p, D.date(), D.strftime("%H:%M"), B + u])
    print(len(out), [(k, p or str(D.date())) for k, p, D, u in out])


def get():
    import pdfplumber
    for r in csv.DictReader(open(H / "documents.csv", encoding="utf-8")):
        n = f"{r['kind']}_{r['period'] or r['date']}"
        s, h, b = net.fetch(r["link"], H / f"data/pdf/{n}.pdf")
        print(n, s, len(b), flush=True)
        if s != 200 or b[:4] != b"%PDF": sys.exit("refused or not a file: stop")
        t = H / f"data/txt/{n}.txt"; t.parent.mkdir(parents=True, exist_ok=True)
        if not t.exists():
            with pdfplumber.open(H / f"data/pdf/{n}.pdf") as d:
                t.write_text("\n".join(f"#### page {i + 1}\n" + (p.extract_text() or "") for i, p in enumerate(d.pages)), encoding="utf8")


if __name__ == "__main__":
    make_list() if sys.argv[1] == "list" else get()
