"""Prints the parts of a report with a text layer that hold the figures: revenue note, segments, shares at the fixed price, dates.
Usage: show.py key [regex]"""
import re, sys, pathlib, subprocess, pypdfium2 as p
sys.stdout.reconfigure(encoding="utf8")
D = pathlib.Path(__file__).resolve().parent / "data"
k = sys.argv[1]; d = p.PdfDocument(D / f"{k}.pdf")
def tab(i): return subprocess.run(["pdftotext", "-table", "-f", str(i), "-l", str(i), str(D / f"{k}.pdf"), "-"], capture_output=True).stdout.decode("latin1")
for i in range(len(d)):
    t = d[i].get_textpage().get_text_range(); f = " ".join(t.split())
    if i < 2:
        for m in re.finditer(r"(?i)(report date|date of (the )?report)[^\n]{0,60}", t): print(f"p{i+1} DATE {m.group(0)!r}")
    if len(sys.argv) > 2:
        for m in re.finditer(sys.argv[2], f): print(f"p{i+1}: ...{f[max(0,m.start()-250):m.end()+250]}...")
        continue
    if re.search(r"(?i)Revenue from gas sold", f) or re.search(r"(?i)third party", f):
        print(f"---- {k} p{i+1}")
        for l in tab(i + 1).splitlines():
            l = re.sub(r"\s{2,}", "  ", l.rstrip())
            if re.search(r"\d{1,3},\d{3}", l) and re.search(r"(?i)revenue|gas|arrang|electric|resale|party|segments|reserv|20\d\d", l) or re.search(r"(?i)ended|upstream|revenue from|third|months", l): print(l[:210])
    for m in re.finditer(r"(?i)[^.;•]{0,220}(regulated price|RON ?1[0-9]{2}/MWh|1[125]0 ?(RON|lei)/ ?MWh)[^;•]{0,160}", f):
        if re.search(r"\d ?%", m.group(0)): print(f"p{i+1} SHARE? {m.group(0)[:420]}")
