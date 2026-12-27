"""Company site: the list of news releases (pages 2 to 12), one at a time, 10 seconds apart; stops at the first answer that is not 200."""
from net import fetch, DATA
for i in range(2, 13):
    s, h, b = fetch(f"https://maximpowercorp.com/news-releases/page/{i}/", DATA / f"site/news_{i:02d}.html")
    print(i, s, len(b), flush=True)
    if s != 200: break
