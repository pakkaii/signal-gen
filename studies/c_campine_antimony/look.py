"""Lines of the saved texts that fit a pattern, every digit hidden: look.py PATTERN FILE-PART [lines after]"""
import re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
T = pathlib.Path(__file__).resolve().parent / "data/txt"; n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
hide = lambda l: re.sub(r"\d", "#", re.sub(r"\b(19|20)\d\d\b(?![,.]\d)", lambda m: "Y" + "ZYXWVUTSRQ"[int(m[0][2])] + "ZYXWVUTSRQ"[int(m[0][3])], l))
for f in sorted(T.glob("*.txt")):
    if not re.search(sys.argv[2], f.stem): continue
    pg, L, last = "", f.read_text("utf8").split("\n"), -1
    for i, l in enumerate(L):
        if l.startswith("[[p"): pg = l.strip("[]")
        if re.search(sys.argv[1], l, re.I) and i > last:
            last = i + n
            for x in L[i:i + n + 1]: print(f.stem[:28], pg, "|", hide(x))
