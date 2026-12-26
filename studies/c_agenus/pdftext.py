"""pdftext.py PDF PATTERN [context]: lines rebuilt by position (words with the same height), then searched."""
import re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
def lines(p):
    c = pathlib.Path(str(p) + ".lay.txt")
    if c.exists(): return c.read_text(encoding="utf-8").split("\n")
    import subprocess; subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(p), str(c)], check=True); return c.read_text(encoding="utf-8", errors="replace").split("\n")
if __name__ == "__main__":
    L = lines(sys.argv[1]); c = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    for i in sorted({j for i, l in enumerate(L) if re.search(sys.argv[2], l) for j in range(max(0, i - c), min(len(L), i + c + 1))}): print(i, L[i][:220])
