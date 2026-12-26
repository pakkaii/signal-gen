"""Reads the list of Jet2 / Dart Group notices on Investegate (list), then the chosen notices (read). One page at a time,
10 s apart, stops at the first answer that is not 200. Permission from the operator (IMC) reported by the owner, 26 December 2026.
Pages stay in data/ (git-ignored)."""
import csv, datetime as dt, html, re, sys
from net import fetch, DATA, HERE
sys.stdout.reconfigure(encoding="utf-8")
B = "https://www.investegate.co.uk/company/JET2"; D = DATA / "inv"
def listing():
    out = []
    for n in range(1, 19):
        s, _, b = fetch(B + (f"?page={n}" if n > 1 else ""), D / f"list_{n}.html")
        if s != 200: sys.exit(f"stopped: {s} on list page {n}")
        t = re.sub(r"(?s)<(script|style).*?</\1>", "", b.decode("utf8"))
        for r in re.findall(r"(?s)<tr.*?</tr>", t):
            u = re.search(r'href="([^"]*/announcement/[^"]*)"', r)
            if not u: continue
            x = html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", r))).strip()
            m = re.match(r"(\d\d \w{3} \d{4}) (\d\d:\d\d [AP]M) (\S+) (.*)", x)
            out.append((dt.datetime.strptime(m[1], "%d %b %Y").date().isoformat(), m[2], m[4].strip(), u[1]))
    with open(HERE / "notices.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow("date time title link".split()); w.writerows(sorted(set(out)))
    return sorted(set(out))
def read(rows):
    for d, _, t, u in rows:
        s, _, b = fetch(u, D / f"n_{d}_{u.rsplit('/', 1)[1]}.html")
        if s != 200: sys.exit(f"stopped: {s} on {u}")
        print(d, t, len(b), flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "list":
        L = listing(); print(len(L), L[0][:3], L[-1][:3])
    else:
        L = list(csv.reader(open(HERE / "notices.csv", encoding="utf-8")))[1:]
        want = set(sys.argv[2:]); read([r for r in L if r[3].rsplit("/", 1)[1] in want])
