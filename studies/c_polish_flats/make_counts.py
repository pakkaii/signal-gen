"""data/counts.csv from data/counts_lokum.csv (read by machine) and data/counts_hand.csv (Atal, Develia: read by eye from saved
pages; this script checks that each figure stands in the page it is said to come from). A running total is turned into a quarter by
taking off the earlier quarters of the year as printed by that day. `ref` is a saved page or the number of a biznesradar article."""
import csv, glob, re, sys
from text import plain
from showlist import items
sys.stdout.reconfigure(encoding="utf8")
dates = {}
for t in ("ATAL", "DVL"):
    for it in items(t):
        m = re.search(r"/a/(\d+)", " ".join(map(str, it)))
        if m: dates[m.group(1)] = str(it[0])[:10]
art = {re.search(r"a_(\d+)_", p).group(1): p for f in ("notices_br", "results_br") for p in glob.glob(f"data/{f}/*.html") if re.search(r"a_(\d+)_", p)}
def where(ref):
    if ref.isdigit(): return art[ref], dates[ref]
    m = re.search(r'published_time" content="([0-9-]{10})', open(ref, encoding="utf8", errors="replace").read())
    return ref, m.group(1)
qn = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
have, out, bad = {}, [], 0
def put(c, q, n, d, k, src):
    have.setdefault((c, q), []).append((d, n)); out.append([c, qs(q), n, d, k, src])
R = []
for f in ("data/counts_hand.csv", "data/counts_results.csv"):          # the second: counts printed with results, read after the freeze
    try: R += list(csv.DictReader(open(f, encoding="utf8")))
    except FileNotFoundError: pass
for r in R:
    p, d = where(r["ref"]) if not r.get("printed") else (r["ref"] if "/" in r["ref"] else art.get(r["ref"], r["ref"]), r["printed"])
    r["p"], r["d"] = p, d
    if "/" in p.replace("\\", "/"):
        t = re.sub(r"(?<=\d)[ \u00a0.](?=\d{3}\b)", "", plain(p))
        n = r["flats"]
        ok = re.search(rf"(?<!\d){n}(?!\d)", t) or (n == "3700" and "3,7 tys" in t)
        if not ok: bad += 1; print("NOT FOUND", r["company"], r["last"], n, p)
for r in sorted(R, key=lambda r: (r["d"], r["first"] != r["last"], r["last"])):
    a, b, c, n = qn(r["first"]), qn(r["last"]), r["company"], int(r["flats"])
    src = r["p"].replace("\\", "/").split("/")[-1]
    if a == b: put(c, a, n, r["d"], r["kind"], src); continue
    miss = [q for q in range(a, b) if not have.get((c, q))]
    if miss:                                                          # one gap can be filled later, never guessed
        print("cannot split", c, r["first"], r["last"], r["d"], "no count yet for", [qs(q) for q in miss]); continue
    put(c, b, n - sum(max(have[(c, q)])[1] for q in range(a, b)), r["d"], r["kind"], src)
for r in csv.DictReader(open("data/counts_lokum.csv", encoding="utf8")):
    out.append([r["company"], r["quarter"], int(r["flats"]), r["printed"], r["kind"], r["source"]])
out.sort(key=lambda r: (r[0], r[1], r[3]))
with open("data/counts.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("company,quarter,flats,printed,kind,source".split(",")); w.writerows(out)
print(len(out), "counts,", bad, "not found in their page")
