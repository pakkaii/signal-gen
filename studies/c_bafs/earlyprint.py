"""earlyprint.py: does the company print volume for months after the quarter it is reporting? Lists every mention of a part-year of
1, 2, 4, 5, 7, 8, 10 or 11 months in its reports, decks and newsletters, digits of amounts masked."""
import glob, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from masked import text
P = r"(?<![\d.,])(1|2|4|5|7|8|10|11) ?M[/ ’'\d]|(first|last|past) (one|two|four|five|seven|eight|ten|eleven|2|4|5|7|8|10|11) months|(January|Jan)[- –]{1,3}(February|April|May|July|August|October|November|Feb|Apr|Jul|Aug|Oct|Nov)\b|(in|of|during|as of|for) (January|April|July|October)\b|monthly|month[- ]to[- ]date|YTD"
for f in sorted(glob.glob("data/mdna/*") + glob.glob("data/decks/*")):
    if not f.endswith(".pdf"): continue
    L = text(f).splitlines()
    for i, l in enumerate(L):
        m = re.search(P, l, re.I)
        if m:
            c = " ".join(L[max(0, i - 1):i + 2]); c = re.sub(r"\d[\d,]*\.\d+|\d{1,3}(,\d{3})+|\d+(?= ?(%|million|M ?litre))|(?<!\d)\d{3}(?!\d)", "#", c)
            print(f[5:][-42:], "|", re.sub(r"\s+", " ", c)[:300])
