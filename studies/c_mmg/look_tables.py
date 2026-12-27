"""Prints the sales and output rows of a production report's appendix, for reading the layouts."""
import pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = pathlib.Path(__file__).resolve().parent / "data/docs"
def text(n):
    f = D / (n + ".tab")
    if not f.exists():
        f.write_bytes(subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", str(D / (n + ".pdf")), "-"], capture_output=True).stdout)
    return [l for l in f.read_text(encoding="utf-8", errors="replace").replace("\f", "\n").split("\n") if l.strip()]
if __name__ == "__main__":
    for n in sys.argv[1:]:
        print("=====", n); L = text(n)
        i = next((i for i, l in enumerate(L) if re.search(r"QUARTER ENDED|Quarter Ended", l)), 0)
        for l in L[max(0, i - 3):]:
            if re.search(r"payable|contain|QUARTER ENDED|YEAR|\b(JUN|DEC)|cathode|^\s*(SEPON|KINSEVERE|CENTURY|ROSEBERY|GOLDEN GROVE|LAS BAMBAS|DUGALD RIVER|KHOEMACAU|COPPER|ZINC|LEAD|GOLD|SILVER|MOLY|20\d\d)|produced|dor[eé]|refined", l, re.I):
                print(re.sub(r"\s{3,}", "  ", l)[:190])
