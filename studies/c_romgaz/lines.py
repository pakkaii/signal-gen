"""Turns the word positions of the text reader into lines. Usage: lines.py name_001 [...] or a pattern"""
import sys, pathlib, glob
D = pathlib.Path(__file__).resolve().parent / "data" / "ocr"
def lines(name):
    w = []
    for l in open(D / f"{name}.txt", encoding="utf8"):
        x, y, ww, h, t = l.rstrip("\n").lstrip("\ufeff").split("\t", 4); w.append((int(y) + int(h) / 2, int(x), int(h), t))
    w.sort(); out, cur = [], []
    for a in w:
        if cur and a[0] - cur[-1][0] > 7: out.append(cur); cur = []
        cur.append(a)
    if cur: out.append(cur)
    return ["  ".join(t[3] for t in sorted(c, key=lambda t: t[1])) for c in out]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    for p in sys.argv[1:]:
        for f in sorted(D.glob(p + ".txt")):
            print("=====", f.stem); print("\n".join(lines(f.stem)))
