"""get_weeks.py: all weekly comments needed: March 2015 to December 2019, and January 2023 to December 2026.
The newest 165 come from the comment section's own list pages (index_2 to index_11), the rest from the month lists."""
import re, sys
from net import fetch, DATA
from get_lists import get, links
def main():
    seen = []
    base = "http://www.kogyotsushin.com/archives/topics/t8/"
    for n in range(1, 12):
        t = get(base + (f"index_{n}.php" if n > 1 else ""), DATA / "t8" / ("index.html" if n == 1 else f"index_{n}.html"))
        for u in re.findall(r'href="(http://www\.kogyotsushin\.com/archives/topics/t8/\d{6}/\d+\.php)"', t):
            if u not in seen: seen.append(u)
    print("in the section's list", len(seen), min(u.split("/")[-2] for u in seen), flush=True)
    first = min(u.split("/")[-2] for u in seen)
    for u in seen: get(u, DATA / "t8" / u.split("/")[-2] / (u.split("/")[-1][:-4] + ".html"))
    print("newest done", flush=True)
    months = [f"{y}{m:02d}" for y in (2015, 2016, 2017, 2018, 2019, 2023) for m in range(1, 13)] + ["202001"]
    for ym in months:
        if ym < "201503" or (ym > first): continue
        t = get(f"http://www.kogyotsushin.com/archives/topics/{ym}/", DATA / "lists" / f"{ym}.html")
        L = links(t, ym)
        for u in sorted(set(re.findall(rf'href="(http://www\.kogyotsushin\.com/archives/topics/{ym}/index_\d+\.php)"', t))):
            for x in links(get(u, DATA / "lists" / f"{ym}_{u.split('/')[-1][:-4]}.html"), ym):
                if x not in L: L.append(x)
        for u in L: get(u, DATA / "t8" / ym / (u.split("/")[-1][:-4] + ".html"))
        print(ym, len(L), flush=True)
    print("ALL DONE")
if __name__ == "__main__": main()
