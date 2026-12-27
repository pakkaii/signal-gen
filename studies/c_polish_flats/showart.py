"""Text of saved notices with any money amount masked (no revenue is seen before the rules are fixed)."""
import re, sys, glob
from text import plain
sys.stdout.reconfigure(encoding="utf8")
money = re.compile(r"\d[\d .,]*(?= ?(?:mln|mld|tys\.? zł|tys\. PLN|zł|PLN|proc\. (?:wzrost )?przych))")
def body(p):
    t = plain(p)
    a = t.find("Udostępnij") if "biznesradar" in t[:3000].lower() else 0
    if a == 0 and "\nStrona główna\n" in t:            # atal.pl: article sits between the trail and the foot menu
        t = t[t.find("\nStrona główna\n") + 15:]
        c = [x for x in (t.find("\nInwestycje\n"), t.find("\nUdogodnienia\n")) if x > 0]
        if c: t = t[:min(c)]
        t = t.split("Przeczytaj również")[0].split("\nPobierz")[0]
        return money.sub("#", t)
    t = t[a:]
    b = min([x for x in (t.find("Biznesradar bez reklam"), t.find("Najważniejsze wiadomości")) if x > 0] or [len(t)])
    return money.sub("#", t[:b])
if __name__ == "__main__":
    pat = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
    for p in sorted(glob.glob(pat)):
        print("=====", p.replace("\\", "/").split("/")[-1][:90]); print(body(p)[:n])
