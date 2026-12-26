"""Lists the releases in Saga Furs' own newsroom on Cision (dates, titles, links). Titles are printed with
amounts masked. Stops at the first answer that is not 200 or at a page with nothing new."""
import csv, html, pathlib, re, sys
import net
sys.stdout.reconfigure(encoding="utf-8")
D = net.DATA / "cis"
def items(t):
    return [(d[:16], html.unescape(h).strip(), u) for u, h, d in re.findall(
        r'<a href="(https://news\.cision\.com/[^"]+/r/[^"]+)" class="bodytext content">\s*<h2>(.*?)</h2>\s*<time pubdate="([^"]+)"', t, re.S)]
def mask(s):
    return re.sub(r"(?<!\d)(?!(?:19|20)\d\d(?!\d))\d+(?:[.,]\d+)?(?=\s*(?:%|pros|milj|mil|eur|per))", "#", s)
def walk(lang, base):
    seen = {}
    for k in range(1, 40):
        u = base if k == 1 else f"{base}?pageIx={k}&firstPageHasOneLessItem=true"
        s, h, b = net.fetch(u, D / f"{lang}{k}.html")
        if s != 200:
            print("STOP", s, u); break
        new = [x for x in items(b.decode("utf-8", "replace")) if x[2] not in seen]
        if not new: break
        for x in new: seen[x[2]] = x
    return sorted(seen.values())
if __name__ == "__main__":
    lang, base = sys.argv[1], sys.argv[2]
    L = walk(lang, base)
    csv.writer(open(D / f"list_{lang}.csv", "w", newline="", encoding="utf-8")).writerows(L)
    print(len(L), "releases")
    for d, t, u in L: print(d, "|", mask(t)[:130])
