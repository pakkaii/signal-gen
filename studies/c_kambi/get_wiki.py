"""Three 2026-27 season pages of Wikipedia (links stand on the page the scout saved). Stops at the first refusal."""
import pathlib, sys
import net
H = pathlib.Path(__file__).resolve().parent
for lg, t in (("de", "Bundesliga"), ("it", "Serie_A"), ("fr", "Ligue_1")):
    st, h, b = net.fetch("https://en.wikipedia.org/wiki/2026%E2%80%9327_" + t, H / "data" / "wiki" / f"{lg}.html")
    print(lg, st, len(b), flush=True)
    if st != 200:
        sys.exit("STOP")
