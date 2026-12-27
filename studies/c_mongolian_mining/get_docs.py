"""Downloads company notices and results announcements named in documents.csv from www1.hkexnews.hk (permission reported by the owner,
21 December 2026). 10 seconds apart, stops for good at the first refusal; can be re-run."""
import csv, sys, net
for r in sorted(csv.DictReader(open(net.HERE / "documents.csv", encoding="utf-8")), key=lambda r: int(r["order"])):
    s, h, b = net.fetch(r["address"], net.DATA / "docs" / (r["file"] + ".pdf"))
    print(r["file"], s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF":
        sys.exit("refused or not a PDF: stop")
print("finished")
