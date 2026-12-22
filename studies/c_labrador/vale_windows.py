"""Print short text windows round the price labels (for filings whose tables were flattened).
Usage: python -I -X utf8 studies/c_labrador/vale_windows.py TEXTDIR FROM TO [REGEX] [BEFORE] [AFTER]"""
import re, sys
from pathlib import Path
d, lo, hi = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
pat = re.compile(sys.argv[4] if len(sys.argv) > 4 else r"(?i)pellets? (CFR|FOB)|CFR/FOB realized|CFR/FOB \(?wmt|realized prices?,? (for|of) pellets?|pellets?'? ?(average )?(realized|sales?) price|average (realized |sales? )?price (of|for) (iron ore )?pellets")
b = int(sys.argv[5]) if len(sys.argv) > 5 else 150
a = int(sys.argv[6]) if len(sys.argv) > 6 else 260
for o in sorted(d.glob("*.txt")):
    if not lo <= o.name[:10] <= hi:
        continue
    t = o.read_text(encoding="utf-8").replace("\n", " // ")
    last, shown = -1, 0
    for m in pat.finditer(t):
        if m.start() < last:
            continue
        if not shown:
            print("=====", o.stem)
        shown += 1
        last = m.end() + a
        print("  >>", t[max(0, m.start() - b):last])
