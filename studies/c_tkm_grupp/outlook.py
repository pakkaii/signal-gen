import re, pathlib
for f in sorted(pathlib.Path("data/txt").glob("*.txt")):
    t = " ".join(f.read_text(encoding="utf8", errors="replace").split())
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t):
        if len(s) < 700 and re.search(r"(?i)\b(car|vehicle|kia|škoda|skoda)", s) and re.search(r"(?i)expect|forecast|will (increase|grow|be|continue)|next quarter|coming (months|quarter)|(first|second|third|fourth|[1-4](st|nd|rd|th)) quarter.*should|pre-?order|ordered", s) and not re.search(r"(?i)car expenses|risk|goodwill|value in use|IFRS|lease", s):
            print(f.stem, "|", s[:420])
