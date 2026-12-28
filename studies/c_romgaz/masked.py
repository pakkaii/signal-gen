"""Shows the text of a PDF with every digit masked, so that layouts can be learned before the rules are fixed.
Usage: masked.py key regex [context lines]. A line that has lei/MWh (a price order) is shown with its digits."""
import re, sys, pathlib, pypdfium2 as p
sys.stdout.reconfigure(encoding="utf8")
D = pathlib.Path(__file__).resolve().parent / "data"
k, rx = sys.argv[1], sys.argv[2]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 0
d = p.PdfDocument(D / f"{k}.pdf"); n = 0
for i in range(len(d)):
    L = [l.strip() for l in d[i].get_textpage().get_text_range().splitlines()]; n += sum(map(len, L)); show = set()
    for j, l in enumerate(L):
        if re.search(rx, l): show |= set(range(max(0, j - c), min(len(L), j + c + 1)))
    if show: print(f"--- {k} page {i+1}")
    for j in sorted(show): print(L[j][:200] if re.search(r"(?i)(lei|ron)\s*/\s*mwh", L[j]) else re.sub(r"\d", "9", L[j])[:200])
print(k, len(d), "pages", n, "characters")
