"""Text of every saved PDF -> data/txt/ (as printed, local only) and data/masked/ (digits hidden except years; read before the rules are fixed)."""
import pathlib, re, logging
from concurrent.futures import ProcessPoolExecutor
import pdfplumber
D = pathlib.Path(__file__).resolve().parent / "data"
def hide(t): return re.sub(r"\d", "#", re.sub(r"(?<![\d,.])20([012]\d)(?![\d,.]\d|\d)", lambda m: "Y" + "".join("ABCDEFGHIJ"[int(c)] for c in m[1]), t))
def one(f):
    logging.disable(logging.WARNING); o = D / "txt" / (f.stem + ".txt")
    if o.exists(): return
    with pdfplumber.open(f) as d: t = "\n".join(f"#### page {i + 1}\n" + (p.extract_text() or "[no text]") for i, p in enumerate(d.pages))
    o.write_text(t, encoding="utf-8")
    (D / "masked" / (f.stem + ".txt")).write_text("\n".join(l if l.startswith("####") else hide(l) for l in t.split("\n")), encoding="utf-8")
if __name__ == "__main__":
    for x in ("txt", "masked"): (D / x).mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as ex: list(ex.map(one, sorted(D.glob("20*Q?.pdf"))))
