"""Text of a saved pdf; digits masked unless SHOW=1."""
import os, re, sys, pathlib
import pdfplumber
def text(p):
    p = pathlib.Path(p); t = p.with_suffix(".txt")
    if not t.exists():
        t.write_text("\n".join((x.extract_text() or "") for x in pdfplumber.open(p).pages), "utf8")
    return t.read_text("utf8")
if __name__ == "__main__":
    n = int(sys.argv[1])
    for f in sys.argv[2:]:
        x = text(f)[:n]
        print("=====", f); print(x if os.environ.get("SHOW") else re.sub(r"\d", "#", x))
