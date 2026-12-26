"""titles.py: which ranked titles are Japanese films distributed by Toho's own department -> data/titles.csv.
1. a distributor printed in any weekly comment that names Toho itself (not only Toho-Towa, Towa Pictures or the Toho video division);
2. or the title stands in the film list of any of Toho's own monthly notices;
3. rows typed by hand (data/hand.csv, kept local: title start, 1/0, reason) win over both. No amounts are read here."""
import csv, pathlib, re, sys, unicodedata
from collections import defaultdict
from masked import text, plumb
from parse_weeks import key
H = pathlib.Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding="utf-8")
dist, n = defaultdict(set), defaultdict(int)
for r in csv.DictReader(open(H / "data" / "weeks.csv", encoding="utf-8")):
    n[r["title"]] += 1
    if r["dist"]: dist[r["title"]].add(r["dist"])
own = set()
for p in sorted((H / "data" / "distribution").glob("*.pdf")):
    if open(p, "rb").read(4) != b"%PDF": continue
    for get in (text, plumb):
        t = unicodedata.normalize("NFKC", get(p)).replace("\n", "")
        if "映画興行部門" in t[:300]: break                    # a link that leads to the cinemas' notice
        got = 0
        for a in re.findall(r"(?:稼動作品|稼働作品|上映作品)】?:?(.*?)(?:累計興行収入|※|洋画配給部門|映画営業部門\s*月間|Monthly|$)", t)[:1]:
            rx = r"『([^『』]+)』" if a.lstrip().startswith("『") else r"「(.+?)」(?=「|\s|他|、|・|$)"
            for x in re.findall(rx, a): own.add(key(x)); got += 1
        if got: break
    else: print("no film list read:", p.stem)
own = {k for k in own if len(k) >= 2}
def toho(d):
    tok = [x.strip() for x in re.split(r"[/・=&、,+]", d)]
    return "東宝" in tok and not any("東和" in x for x in tok)
def inown(t, named):                       # same title; or, when no other distributor is named, one contains the other
    k = key(t)
    if k in own: return True
    return not named and any(min(len(o), len(k)) >= 4 and (o in k or k in o) for o in own)
hand = list(csv.reader(open(H / "data" / "hand.csv", encoding="utf-8")))[1:] if (H / "data" / "hand.csv").exists() else []
out, unknown, clash = [], [], []
for t in n:
    d, w = any(toho(x) for x in dist[t]), inown(t, bool(dist[t]))
    h = [x for x in hand if (t == x[0] if len(x[0]) < 4 else t.startswith(x[0]))]
    v = int(h[0][1]) if h else int(d or w)
    out.append([t, v, "hand" if h else "comment" if d else "notice" if w else "other distributor" if dist[t] else "unknown", " | ".join(sorted(dist[t])), n[t]])
    if not h and not dist[t] and not w: unknown.append((n[t], t))
    if not h and w and dist[t] and not d: clash.append((t, dist[t]))
csv.writer(open(H / "data" / "titles.csv", "w", newline="", encoding="utf-8")).writerows([["title", "toho", "why", "dist", "weeks"]] + out)
from collections import Counter
print(Counter((x[2], x[1]) for x in out), "weeks by reason", Counter({k: sum(x[4] for x in out if x[2] == k) for k in {x[2] for x in out}}))
if "--list" in sys.argv:
    print("UNKNOWN"); [print(a, b) for a, b in sorted(unknown, reverse=True)]
    print("BY NOTICE, NOT THE SAME WORDING"); [print(x[0], "<-", [o for o in own if len(o) >= 4 and (o in key(x[0]) or key(x[0]) in o)]) for x in out if x[2] == "notice" and key(x[0]) not in own]
    print("CLASH"); [print(*c) for c in clash]
