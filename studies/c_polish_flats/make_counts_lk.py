"""Lokum's flats 'recognised in the result', read from its own notices. Writes data/counts_lokum.csv."""
import csv, glob, re, sys
from text import plain
sys.stdout.reconfigure(encoding="utf8")
RQ = {"I": 1, "II": 2, "III": 3, "IV": 4}
out = {}
for p in sorted(glob.glob("data/notices_lk/*.html")):
    d = p.replace("\\", "/").split("/")[-1][:10]
    t = plain(p); t = t[t.find("Treść raportu"):t.find("Data publikacji")]
    parts = re.split(r"(Dla porównania|Łącznie w)", t)
    sec = [parts[0]] + [parts[i] + parts[i + 1] for i in range(1, len(parts), 2)]
    got = []
    for s in sec:
        m = re.search(r"(?:w|W) (IV|III|II|I|pierwszym|drugim) kwartale (20\d\d)", s)
        n = re.search(r"([\d ]+) lokal\w* rozpoznan", s)
        y = re.search(r"(?:Łącznie w|Dla porównania w) (20\d\d)", s)
        if n and m:
            k = {"pierwszym": 1, "drugim": 2}.get(m.group(1)) or RQ[m.group(1)]
            got.append((f"{m.group(2)}Q{k}", int(n.group(1).replace(" ", ""))))
        elif n and y: got.append((y.group(1), int(n.group(1).replace(" ", ""))))
    print(d, got)
    e = d; first = True
    for q, n in got:
        if "Q" in q:
            out.setdefault((q, n, e, "notice" if first else "later"), p.replace("\\", "/").split("/")[-1]); first = False
with open("data/counts_lokum.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("company,quarter,flats,printed,kind,source".split(","))
    for (q, n, e, k), s in sorted(out.items()): w.writerow(["lokum", q, n, e, k, s])
