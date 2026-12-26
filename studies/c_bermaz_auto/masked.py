"""masked.py PATTERN [context] [files]: matching lines of the reports with amounts masked. Years (20xx), day-month dates and
percent stakes next to 'owned' stay; lines on sales, revenue or profit are not printed at all, so no result is seen."""
import pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
HIDE = re.compile(r"(?i)revenue|volume|profit|loss|higher|lower|increase|decrease|improve|declin|partly offset|quarter|period")
MON = "January|February|March|April|May|June|July|August|September|October|November|December"
def text(f): return subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
def mask(s): return re.sub(rf"(?<![\w.,])(?!20\d\d(?![\d.,]\d))(?!\d\d?\s+(?:{MON}))(?!\d+%[- ]owned)[\d][\d,.]*", "#", s)
if __name__ == "__main__":
    c = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    F = sorted(H.glob("data/reports/*.pdf")) if len(sys.argv) < 4 else [H / f"data/reports/{x}.pdf" for x in sys.argv[3].split(",")]
    for f in F:
        L = text(f).splitlines(); show = set()
        for i, l in enumerate(L):
            if re.search(sys.argv[1], l): show |= set(range(max(0, i - c), min(len(L), i + c + 1)))
        print("==", f.stem, len(L))
        for i in sorted(show):
            if L[i].strip() and not HIDE.search(L[i]): print("  ", re.sub(r"\s{3,}", "  ", mask(L[i]))[:230])
