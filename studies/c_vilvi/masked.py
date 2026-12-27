"""Shows report layouts with every digit masked (used before the rules were fixed)."""
import re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pat, files, ctx = sys.argv[1], sys.argv[3:], int(sys.argv[2])
for f in files:
    L = pathlib.Path(f).read_text(encoding="utf8", errors="replace").replace("\f", "\n").split("\n")
    print("=====", pathlib.Path(f).name)
    shown = set()
    for i, l in enumerate(L):
        if re.search(pat, l, re.I):
            for j in range(max(0, i - ctx), min(len(L), i + ctx + 1)):
                if j not in shown and L[j].strip():
                    shown.add(j)
                    print("  ", re.sub(r"\d", "#", re.sub(r"\b20[012]\d\b", lambda m: "Y" + chr(65 + int(m[0][2:]) ) if int(m[0][2:]) < 27 else m[0], L[j]))[:190])
            print("   --")
