"""Three more news pages: stops of Millat's plant (for the rivals only)."""
import sys, net
for u in ["https://mettisglobal.news/(headline left out)",
          "https://mettisglobal.news/(headline left out)"]:
    s, h, b = net.fetch(u, net.DATA / ("stops/" + u.rsplit("/", 1)[1][:40] + ".html")); print(s, len(b))
    if s != 200: sys.exit("stopped")
