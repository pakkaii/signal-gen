"""Vale average realised prices: turn the 6-K filings on disk into text and print candidate lines.

Usage (from the project root):
  python -I -X utf8 studies/c_labrador/vale_prices.py text  TEXTDIR          turn filings into text (resumable)
  python -I -X utf8 studies/c_labrador/vale_prices.py cand  TEXTDIR [FROM] [TO]   print candidate price lines
No internet. Values are then checked by eye and typed into vale_prices_table.py.
"""
import html, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "c_vale" / "data" / "6k"


def to_text(raw):
    raw = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<!--.*?-->", " ", raw)
    raw = re.sub(r'(?is)src="data:[^"]*"', " ", raw)
    raw = re.sub(r"[\r\n]+", " ", raw)
    raw = re.sub(r"(?i)</t[dh]\s*>", " | ", raw)
    # paragraphs inside a table row must not break the row
    raw = re.sub(r"(?is)<tr\b.*?</tr\s*>",
                 lambda m: "\n" + re.sub(r"(?i)</?(p|div|br)\b[^>]*>", " ", m.group(0)) + "\n", raw)
    raw = re.sub(r"(?i)<(/p|/div|br|/h\d|/li|hr)\b[^>]*>", "\n", raw)
    raw = html.unescape(re.sub(r"(?s)<[^>]*>", "", raw)).replace("\u200b", "")
    out = []
    for ln in raw.split("\n"):
        ln = re.sub(r"[\s\xa0]+", " ", ln)
        ln = re.sub(r"(\s*\|\s*)+", " | ", ln).strip(" |")
        if ln:
            out.append(ln)
    return "\n".join(out)


def make_text(outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for f in sorted(SRC.glob("*.htm")):
        if f.name[:10] < "2016-01-01":
            continue
        o = outdir / (f.stem + ".txt")
        if o.exists():
            continue
        if time.time() - t0 > 50:
            print("more to do, run again"); return
        o.write_text(to_text(f.read_bytes().decode("utf-8", "replace")), encoding="utf-8")
    print("all done")


PRICE = re.compile(r"(?i)(realized price|realised price|average price|sales? price|average realized|US\$ ?/ ?(metric )?t|prices? per)")
ROW = re.compile(r"(?i)^(iron ore )?(pellets?|fines)\b[^|]{0,60}\|")


def candidates(outdir, lo, hi):
    for o in sorted(outdir.glob("*.txt")):
        if not lo <= o.name[:10] <= hi:
            continue
        hits = []
        lines = o.read_text(encoding="utf-8").split("\n")
        ctx = -99
        for i, ln in enumerate(lines):
            if PRICE.search(ln):
                ctx = i
            low = ln.lower()
            if ("pellet" in low or "fines" in low) and re.search(r"\d", ln):
                if (PRICE.search(ln)) or (ROW.search(ln) and i - ctx < 25 and re.search(r"\|\s*\(?\d{2,3}\.\d", ln)):
                    hits.append((i + 1, ln[:420]))
        if hits:
            print("=====", o.stem, len(lines))
            for i, h in hits:
                print(f"{i}: {h}")


if __name__ == "__main__":
    d = Path(sys.argv[2])
    if sys.argv[1] == "text":
        make_text(d)
    else:
        candidates(d, sys.argv[3] if len(sys.argv) > 3 else "0", sys.argv[4] if len(sys.argv) > 4 else "9")
