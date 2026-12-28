"""Prints the revenue note (every line up to 'Total revenue') and the upstream lines. Usage: note.py key..."""
import re, sys
sys.stdout.reconfigure(encoding="utf8")
import pathlib, subprocess, pypdfium2 as p
D = pathlib.Path(__file__).resolve().parent / "data"
for k in sys.argv[1:]:
    d = p.PdfDocument(D / f"{k}.pdf"); print("########", k, len(d))
    for i in range(len(d)):
        t = d[i].get_textpage().get_text_range(); f = " ".join(t.split())
        if re.search(r"Revenue from gas ?sold", f, re.I):
            print(f"-- p{i+1}"); on = False
            for l in t.splitlines():
                if re.search(r"(?i)revenue from gas( ?sold|$)", l.strip()): on = True
                if on: print("   ", l.strip())
                if on and re.match(r"(?i)\W*[\d,\.\s\-–%]*total revenue(?! from)", l.strip()): break
        if re.search(r"Upstream", f) and re.search(r"(?i)third.party", f):
            T = subprocess.run(["pdftotext", "-table", "-f", str(i + 1), "-l", str(i + 1), str(D / f"{k}.pdf"), "-"], capture_output=True).stdout.decode("latin1")
            print(f"-- p{i+1} segments")
            for l in T.splitlines():
                l = re.sub(r"\s{2,}", "  ", l.strip())
                if re.search(r"(?i)months|ended|20\d\d.*upstream|^ ?revenue  ?\d|third|segments  ?\(", l) and len(l) < 200: print("   ", l)
