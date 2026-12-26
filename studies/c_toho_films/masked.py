"""masked.py FILE.pdf : text of a notice with every digit masked, except in dates (year, month, day)"""
import re, subprocess, sys
def text(f): return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s): return re.sub(r"[\d０-９](?![\d０-９]*\s*[年月日])", "#", s)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for f in sys.argv[1:]:
        print("=====", f.split("/")[-1])
        for l in text(f).splitlines():
            if l.strip(): print(re.sub(r"\s{3,}", "   ", mask(l)))
