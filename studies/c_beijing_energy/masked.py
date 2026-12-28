"""Prints a saved document's text with every figure hidden (digits become #; years 20xx kept). masked.py name regex [context] | name from-to"""
import pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
def hide(t): return re.sub(r"(?<![\d.,])(?!(?:19|20)\d\d(?![\d,.]\d|\d))\d[\d,]*(?:\.\d+)?", "#", t)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    n, pat, c = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0
    L = [l for l in hide((H / "data/txt" / (n + ".txt")).read_text(encoding="utf8")).split("\n") if l.strip()]
    m = re.fullmatch(r"(\d+)-(\d+)", pat)
    hit = set(range(int(m[1]), min(len(L), int(m[2])))) if m else {j for i, l in enumerate(L) if re.search(pat, l, re.I) for j in range(max(0, i - c), min(len(L), i + c + 1))}
    last = None
    for i in sorted(hit):
        if last is not None and i > last + 1: print("  ...")
        print(i, L[i][:230]); last = i
