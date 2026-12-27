"""Shows lines of a results document with every digit replaced by #, except years and dates, so that layouts can be
read before the rules are frozen without seeing a figure.  masked.py NAME PATTERN [before after]"""
import pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
n, pat = sys.argv[1:3]; b, a = (int(x) for x in (sys.argv[3:5] or (0, 0)))
p = pathlib.Path(__file__).resolve().parent / "data/docs" / (n + ".pdf")
t = subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", str(p), "-"], capture_output=True).stdout.decode("utf-8", "replace")
L = [x for x in t.split("\n") if x.strip()]
KEEP = r"\b(?:30 June|31 December|1 January|1 July)?\s?20[012]\d\b(?![,.]\d)"
def mask(s):
    out, i = "", 0
    for m in re.finditer(KEEP, s):
        out += re.sub(r"\d", "#", s[i:m.start()]) + m[0]; i = m.end()
    out = out + re.sub(r"\d", "#", s[i:])
    return re.sub(r"\(\s*#[#,.\s]*\)|-?#[#,.]*", "#", out)     # hides size and sign too
show = set()
for i, l in enumerate(L):
    if re.search(pat, l, re.I): show |= set(range(max(0, i - b), min(len(L), i + a + 1)))
last = None
for i in sorted(show):
    if last is not None and i > last + 1: print("  ...")
    print(i, re.sub(r"\s{3,}", "   ", mask(L[i]))[:230]); last = i
