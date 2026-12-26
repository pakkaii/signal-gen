"""masked.py PATTERN [context] [glob]: matching lines in the saved reports with amounts masked. Day numbers beside a month name and years stay."""
import pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
def text(p):
    t = H / "data/txt" / (p.stem + ".txt"); t.parent.mkdir(exist_ok=True)
    if not t.exists():
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(p), str(t)], capture_output=True)
    return t.read_text("utf8", "replace") if t.exists() else ""
def mask(s):
    M = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
    keep = {m.span() for m in re.finditer(rf"(?i)\b\d{{1,2}}(?=(st|nd|rd|th)?\s*(of )?(to|and|-|–)?\s*({M}))|(?<=[a-z] )\d{{1,2}}(?=(st|nd|rd|th)?,)|\b(19|20)\d\d\b(?!,)", s)}
    return re.sub(r"\d[\d,]*\.?\d*", lambda m: m.group() if m.span() in keep else "#", s)
if __name__ == "__main__":
    c = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for p in sorted((H / "data/reports").glob((sys.argv[3] if len(sys.argv) > 3 else "*") + ".pdf")):
        L = text(p).splitlines(); show = set()
        for i, l in enumerate(L):
            if re.search(sys.argv[1], l, re.I): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
        if show: print("##", p.stem)
        q = None
        for i in sorted(show):
            if q is not None and i != q + 1: print("--")
            print(re.sub(r"\s{3,}", "  ", mask(L[i])).strip()[:260]); q = i
