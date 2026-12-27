"""find_page.py file regex : pages of a pdf whose text matches (pdftotext, form feeds)"""
import re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
def pages(f, mode="-layout"):
    return subprocess.run(["pdftotext", mode, "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf-8", "replace").split("\f")
if __name__ == "__main__":
    for i, p in enumerate(pages(sys.argv[1]), 1):
        if re.search(sys.argv[2], p):
            print(i, re.sub(r"\s+", " ", p)[:80])
