"""Text of the saved notices of www.gpw.pl, with every amount of money masked. showgpw.py 2016 2017 ..."""
import glob, re, sys
from text import plain
sys.stdout.reconfigure(encoding="utf8")
money = re.compile(r"\d[\d .,]*(?= ?(?:mln|mld|tys\.? zł|tys\. PLN|zł|PLN|EUR|euro))")
def body(p):
    t = plain(p); a = t.find("PEŁNA NAZWA") if "PEŁNA NAZWA" in t else 0
    i = max(t.find("Treść raportu"), t.find("Podstawa prawna"))
    return money.sub("#", t[max(0, i):])
if __name__ == "__main__":
    for y in sys.argv[1:]:
        for p in sorted(glob.glob(f"data/gpw/n_{y}*.html")): print("=====", p[-22:]); print(re.sub(r"\n+", " / ", body(p))[:2300])
