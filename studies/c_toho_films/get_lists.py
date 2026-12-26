"""get_lists.py YYYYMM ... : saves the site's own month list for each month, then every weekly comment (t8) page it links to
(with --first: only the first such page). Files already saved are not asked for again. Stops at the first refusal."""
import re, sys
from net import fetch, DATA
first = "--first" in sys.argv
def get(url, dest):
    s, h, b = fetch(url, dest)
    if s != 200:
        print("STOP", s, url, flush=True); sys.exit(1)
    return b.decode("utf-8", "replace")
def links(t, ym):
    out = []
    for u in re.findall(r'href="(http://www\.kogyotsushin\.com/archives/topics/t8/\d{6}/\d+\.php)"', t):
        if u not in out and f"/{ym}/" in u: out.append(u)
    return out
def main():
  for ym in [a for a in sys.argv[1:] if a.isdigit()]:
      t = get(f"http://www.kogyotsushin.com/archives/topics/{ym}/", DATA / "lists" / f"{ym}.html")
      more = sorted(set(re.findall(rf'href="(http://www\.kogyotsushin\.com/archives/topics/{ym}/index_\d+\.php)"', t)))
      L = links(t, ym)
      if not first:
          for u in more:
              for x in links(get(u, DATA / "lists" / f"{ym}_{u.split('/')[-1][:-4]}.html"), ym):
                  if x not in L: L.append(x)
      print(ym, "pages of list", 1 + len(more), "weekly comments", len(L), flush=True)
      for u in (L[:1] if first else L):
          get(u, DATA / "t8" / ym / (u.split("/")[-1][:-4] + ".html"))
  print("DONE")
if __name__ == "__main__": main()
