"""Sentences of saved pages that match a pattern, with the page's own date. read.py REGEX FILE [FILE ...]"""
import glob, re, sys
from text import plain
sys.stdout.reconfigure(encoding="utf8"); rx = re.compile(sys.argv[1], re.I)
for g in sys.argv[2:]:
    for p in sorted(glob.glob(g)):
        t = plain(p); a = t.find("Udostępnij"); t = t[a if a > 0 else 0:]
        for end in ("Najważniejsze wiadomości", "Zobacz także", "Przeczytaj także", "Powiązane"): t = t.split(end)[0]
        raw = open(p, encoding="utf8", errors="replace").read(); d = re.search(r'(?:datePublished|published_time|datetime)["\s:=]+(?:content=")?"?([\dT:+\- ]{10,25})', raw)
        print("=====", p.replace("\\", "/").split("/")[-1], d[1] if d else "?"); last = None
        for s in re.split(r"\n|(?<=[.!?])\s+(?=[A-ZŁŚŻ„\"–-])", t):
            if rx.search(s) and s != last: print("  -", s.strip()[:700]); last = s
