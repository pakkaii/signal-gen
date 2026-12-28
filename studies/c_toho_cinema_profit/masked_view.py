"""masked_view.py stem page...: slide page with every digit, and every word or sign for up or down, hidden (used before the freeze)"""
import re, sys, unicodedata, pathlib
from masked import text, mask
sys.stdout.reconfigure(encoding="utf-8")
def hide(s):
    s = mask(unicodedata.normalize("NFKC", s))
    return re.sub(r"[増減↗↘→▲△\-+]|好調|低調|過去最高|上回|下回|大幅|反動|ヒット|好稼働|堅調", "~", s)
if __name__ == "__main__":
    D = pathlib.Path("../c_toho_cinema_revenue/data/slides"); f = sys.argv[1]; pg = text(D / f"{f}.pdf").split("\f")
    for p in map(int, sys.argv[2:]):
        print("=====", f, p)
        for l in hide(pg[p - 1]).splitlines():
            if l.strip(): print(re.sub(r"\s{2,}", "  ", l)[:200])
