"""Downloads the club's season pages from Wikipedia (CC BY-SA), one at a time, 10 s apart. Stops at the first refusal."""
import net
W = net.DATA / "wiki"
s, h, b = net.fetch("https://en.wikipedia.org/robots.txt", W / "robots.txt")
print("robots", s, len(b), flush=True)
if s == 200:
    for y in list(range(2012, 2027)):
        n = f"{y}%E2%80%93{(y + 1) % 100:02d}_Olympique_Lyonnais_season"
        s, h, b = net.fetch("https://en.wikipedia.org/wiki/" + n, W / f"season_{y}.html")
        print(y, s, len(b), flush=True)
        if s in (401, 403, 418, 429, 503):
            break
