"""Shows lines of a saved paper that match a pattern, digits masked (years, notes and percentages of holdings are kept only with --pct). Used before the freeze.
python -I -X utf8 masked.py FILEPATTERN REGEX [context] [--pct]"""
import pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
a = [x for x in sys.argv[1:] if not x.startswith("--")]; pct = "--pct" in sys.argv
c = int(a[2]) if len(a) > 2 else 0
def mask(t):
    keep = r"\b(?:19|20)\d\d\b" + (r"|\b\d{1,2}\.\d+ ?%" if pct else "")
    out, i = [], 0
    for m in re.finditer(keep, t): out += [re.sub(r"\d", "#", t[i:m.start()]), m.group()]; i = m.end()
    return "".join(out) + re.sub(r"\d", "#", t[i:])
for f in sorted((pathlib.Path(__file__).resolve().parent / "data/txt").glob(a[0])):
    L = f.read_text(encoding="utf8", errors="replace").splitlines(); print("=====", f.stem[:45]); seen = set()
    for i, t in enumerate(L):
        if re.search(a[1], t, re.I):
            for j in range(max(0, i - c), min(len(L), i + c + 1)):
                if j not in seen: seen.add(j); print(f"{j:5d} {mask(L[j])[:330]}")
