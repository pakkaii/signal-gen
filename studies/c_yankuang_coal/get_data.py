"""Lists and fetches the papers. HKEXnews by script: written permission reported by the owner on 21 December 2026.
One request at a time, at least 10 s apart (net.py). Stops for good at the first answer other than 200. Can be restarted.
get_data.py list  -> documents.csv (kind, quarter, date, time, link);  get_data.py get -> data/docs/"""
import csv, datetime as dt, html, json, pathlib, re, shutil, sys
import net
H = pathlib.Path(__file__).resolve().parent
R = H.parent / "idea_scout/notes/round11/files"
B = "https://www1.hkexnews.hk/listedco/listconews/sehk/"


def rows():
    d = json.loads((R / "14_work/list_yan.json").read_text(encoding="utf-8"))
    L = json.loads(d["result"]) if isinstance(d["result"], str) else d["result"]
    for e in L:
        t = " ".join(html.unescape(re.sub("<.*?>", " ", e["TITLE"])).split())
        yield dt.datetime.strptime(e["DATE_TIME"], "%d/%m/%Y %H:%M"), t, e["FILE_LINK"].split("/sehk/")[-1]


def make_list():
    W = {"FIRST": 1, "SECOND": 2, "THIRD": 3, "FOURTH": 4}
    out = {}
    for D, t, u in sorted(rows()):
        if D.year < 2015 or not u.endswith(".pdf"):
            continue
        k = re.search(r"OPERATIONAL DATA.*?(FIRST|SECOND|THIRD|FOURTH)\s*QUARTER OF (20\d\d)", t, re.I)
        if k and not re.search("SUBSIDIARY", t, re.I):
            out.setdefault(("notice", int(k[2]), W[k[1].upper()]), (D, u))
        k = re.search(r"^PUBLICATION.*?(FIRST|SECOND|THIRD|FOURTH) QUARTER OF (20\d\d) OF AN? OVERSEAS SUBSIDIARY", t, re.I)
        if k:
            out.setdefault(("yancoal", int(k[2]), W[k[1].upper()]), (D, u))
        k = re.search(r"^(?:RESULTS REPORT|REPORT FOR THE RESULTS) (?:FOR|OF) THE (FIRST|THIRD) QUARTER OF (20\d\d)", t, re.I)
        if k:
            out.setdefault(("report", int(k[2]), W[k[1].upper()]), (D, u))
        k = re.search(r"INTERIM\s?RESULTS.*?30 JUNE (20\d\d)", t, re.I)
        if k and "FINANCIAL DATA" not in t:
            out.setdefault(("report", int(k[1]), 2), (D, u))
        k = re.search(r"ANNUAL RESULTS ANNOUNCEMENT.*31 DECEMBER (20\d\d)", t, re.I)
        if k and int(k[1]) >= 2015:
            out.setdefault(("report", int(k[1]), 4), (D, u))
    # the yearly results notices for 2019 and 2021 are short; the table is read in the annual report (date of first print stays)
    sub = {("report", 2019, 4): "2020/0422/2020042201328.pdf", ("report", 2021, 4): "2022/0422/2022042201322.pdf"}
    with open(H / "documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow("kind year quarter date time link read_in".split())
        for (k, y, q), (D, u) in sorted(out.items()):
            w.writerow([k, y, q, D.date(), D.strftime("%H:%M"), B + u, B + sub.get((k, y, q), u)])
    import collections
    print(collections.Counter(k[0] for k in out))
    want = [(y, q) for y in range(2015, 2027) for q in (1, 2, 3, 4) if (y, q) <= (2026, 3)]
    print("no report:", [x for x in want if ("report", *x) not in out], "no notice:", [x for x in want if ("notice", *x) not in out and x >= (2015, 3)],
          "no yancoal:", [x for x in want if ("yancoal", *x) not in out])


def get():
    log = {}
    for p in (H.parent / "idea_scout/requests_log.csv",):
        for r in csv.reader(open(p, encoding="utf-8")):
            if len(r) > 7 and "hkexnews" in r[1] and r[7].endswith(".pdf"):
                log[r[3]] = H.parent / "idea_scout" / r[7]
    docs = list(csv.DictReader(open(H / "documents.csv", encoding="utf-8")))
    docs.sort(key=lambda r: (["report", "notice", "yancoal"].index(r["kind"]), -int(r["year"]), -int(r["quarter"])))
    n = 0
    for r in docs:
        y, q = int(r["year"]), int(r["quarter"])
        if r["kind"] == "yancoal" and not (2023, 4) <= (y, q) <= (2026, 3):
            continue
        dest = H / f"data/docs/{r['kind']}_{y}Q{q}.pdf"
        if dest.exists():
            continue
        if r["read_in"] in log and log[r["read_in"]].exists():
            shutil.copy(log[r["read_in"]], dest); print("copied", dest.name); continue
        s, h, b = net.fetch(r["read_in"], dest)
        n += 1
        print(n, dest.name, s, len(b), flush=True)
        if s != 200 or b[:4] != b"%PDF":
            sys.exit("refused or not a file: stop")
    print("done", n)


if __name__ == "__main__":
    make_list() if sys.argv[1] == "list" else get()
