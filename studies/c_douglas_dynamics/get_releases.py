"""Company site, 10 s apart. `list` saves the 25 list pages; `get` saves the November and February
results releases named in releases_wanted.csv. Stops at the first answer that is not 200."""
import csv, pathlib, sys
import net
D = net.DATA / "ir"
B = "https://ir.douglasdynamics.com/news-events/press-releases"
if sys.argv[1] == "list":
    for p in range(1, 26):
        s, h, b = net.fetch(f"{B}?page={p}", D / f"list_{p:02d}.html")
        if s != 200:
            sys.exit(f"stopped at page {p}: {s}")
else:
    for r in csv.DictReader(open(net.HERE / "releases_wanted.csv", encoding="utf-8")):
        s, h, b = net.fetch(r["url"], D / f"r{r['id']}.html")
        if s != 200:
            sys.exit(f"stopped at {r['url']}: {s}")
print("done")
