"""Step 0: the statistics bureau's own list of releases (its pager runs index.html, index_1.html ... index_66.html).
Pages 0 to 50 cover mid 2023 to December 2026. Stops for good at the first answer other than 200. Can be re-run."""
import sys, net
B = "https://www.stats.gov.cn/sj/zxfb/"
for n in range(0, 52):
    s, h, b = net.fetch(B + ("index.html" if n == 0 else f"index_{n}.html"), net.DATA / "lists" / f"cn_{n:02d}.html")
    print(n, s, len(b), flush=True)
    if s != 200:
        sys.exit("refused or failed: stop")
