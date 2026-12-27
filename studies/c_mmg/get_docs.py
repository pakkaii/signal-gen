"""Downloads the listed documents of documents.csv from hkexnews.hk (permission reported by the project owner,
21 December 2026), 10 seconds apart through net.py. Stops for good at the first answer other than 200.
Can be stopped and started again: a file already in data/docs is not asked for again."""
import csv, subprocess, sys
import net
rows = list(csv.DictReader(open(net.HERE / "documents.csv", encoding="utf-8")))
order = {"p": 0, "o": 1, "r": 2}
rows.sort(key=lambda r: (order[r["kind"]], r["filed_hk_time"][6:10], r["name"]))
want = sys.argv[1:]            # optional: kinds to fetch, e.g. p o
for r in rows:
    if want and r["kind"] not in want:
        continue
    d = net.DATA / "docs" / (r["name"] + ".pdf")
    s, h, b = net.fetch(r["url"], d)
    print(r["name"], s, len(b), flush=True)
    if s != 200 or b[:4] != b"%PDF":
        sys.exit("refused, failed or not a PDF: stop")
    subprocess.run(["pdftotext", "-layout", str(d), str(d.with_suffix(".txt"))])
print("DONE")
