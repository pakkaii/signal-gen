"""Rest of the bureau's list (January 2022 to February 2023), needed for halves that serve as a base. Stops at the first answer other than 200."""
import sys, net
for n in range(52, 67):
    s, h, b = net.fetch(f"https://www.stats.gov.cn/sj/zxfb/index_{n}.html", net.DATA / "lists" / f"cn_{n:02d}.html")
    print(n, s, len(b), flush=True)
    if s != 200:
        sys.exit("refused or failed: stop")
