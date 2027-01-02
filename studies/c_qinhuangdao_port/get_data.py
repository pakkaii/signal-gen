"""Papers of Qinhuangdao Port from the exchange's site. Permission reported by the owner on 21 December 2026.
One request at a time, at least 10 s apart (net.py); stops for good at the first answer other than 200; can be restarted.
get_data.py list -> documents.csv (kind, year, quarter, date, time, link); get_data.py get [KIND_YEARQn ...] -> data/docs/"""
import csv, datetime as dt, html, json, pathlib, re, sys
import net
H = pathlib.Path(__file__).resolve().parent
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"


def make_list():
    L = json.loads(json.loads((H / "data/list.json").read_text(encoding="utf-8"))["result"]); out = {}
    for D, t, u in sorted((dt.datetime.strptime(e["DATE_TIME"], "%d/%m/%Y %H:%M"), " ".join(html.unescape(re.sub("<.*?>", " ", e["TITLE"])).split()), e["FILE_LINK"].split("/sehk/")[-1]) for e in L):
        k = re.search(r"THROUGHPUT VOLUME OF THE (?:GROUP|COMPANY) FOR THE (YEAR|FIRST|THREE|NINE).*?(20\d\d)$", t)
        if k: out.setdefault(("notice", int(k[2]), {"THREE": 1, "FIRST": 2, "NINE": 3, "YEAR": 4}[k[1]]), (D, u))
        k = re.search(r"^(20\d\d) (FIRST|THIRD) QUARTERLY REPORT$", t)
        if k: out.setdefault(("report", int(k[1]), 1 if k[2] == "FIRST" else 3), (D, u))
        k = re.search(r"INTERIM RESULTS ANNOUNCEMENT.*?(20\d\d)$|^(20\d\d) INTERIM RESULTS ANN", t)
        if k: out.setdefault(("report", int(k[1] or k[2]), 2), (D, u))
        k = re.search(r"^ANNUAL RESULTS ANNOUNCEMENT.*(20\d\d)$", t)
        if k: out.setdefault(("report", int(k[1]), 4), (D, u))
    with open(H / "documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("kind year quarter date time link".split())
        for (k, y, q), (D, u) in sorted(out.items()):
            if y >= 2016: w.writerow([k, y, q, D.date(), D.strftime("%H:%M"), B + u])
    for k in ("notice", "report"):
        print(k, sum(x[0] == k and x[1] >= 2016 for x in out), "missing", [(y, q) for y in range(2016, 2027) for q in (1, 2, 3, 4) if (y, q) <= (2026, 3) and (k, y, q) not in out])
    lead = {(y, q): (out["report", y, q][0].date() - D.date()).days for (k, y, q), (D, u) in out.items() if k == "notice" and ("report", y, q) in out}
    ok = [x for x in lead if (2017, 3) <= x and not 2020 <= x[0] <= 2023 and lead[x] >= 5]
    print("quarters with notice and report at least 5 days later, from July-September 2017, outside 2020 to 2023:", len(ok), "lead", min(lead[x] for x in ok), "to", max(lead[x] for x in ok))


def get(only):
    for r in csv.DictReader(open(H / "documents.csv", encoding="utf-8")):
        n = f"{r['kind']}_{r['year']}Q{r['quarter']}"; d = H / f"data/docs/{n}.pdf"
        if d.exists() or (only and n not in only): continue
        s, h, b = net.fetch(r["link"], d); print(n, s, len(b), flush=True)
        if s != 200 or b[:4] != b"%PDF": sys.exit("refused or not a file: stop")


if __name__ == "__main__":
    make_list() if sys.argv[1] == "list" else get(sys.argv[2:])
