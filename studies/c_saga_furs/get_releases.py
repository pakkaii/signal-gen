"""Downloads releases listed by get_list.py. Mode 'signal': auction notices, outlook changes and calendars since
December 2012. Mode 'reports': half-year reports, yearly bulletins and the 2014 comparison figures (run only after
the rules are committed). Stops at the first answer that is not 200."""
import csv, sys
import net
sys.stdout.reconfigure(encoding="utf-8")
D = net.DATA / "cis"
REP = ("osavuosikatsaus", "puolivuosikatsaus", "tilinpaatostiedote", "vertailutiedot")
SKIP = ("yhtiokokou", "tilinpaatosmater", "nimitet", "nimitys", "liiketoim", "ateljee", "vuosikertomus", "toimitusjohtaja", "hallituksen-puheen", "tiilitason", "rahoitusjohtaja", "johtoryhm", "design", "muotiviik", "suurimman-osak", "kiinteisto", "jasenisto",
        "yt-neuvottelu", "yhteistoimintaneuv", "vahittaismyyntikauden-onn", "lisaosin", "osingonjako", "investoi", "avasi-uudet",
        "epavarmuus-heijastuu-tur", "kiinan-kasvun-hidastuminen-haastaa", "ulkomaista-tytar", "etumatkaansa")
def pick(mode):
    for d, t, u in csv.reader(open(D / "list_fi.csv", encoding="utf-8")):
        if d < "2012-12": continue
        s = u.rsplit("/", 1)[1].lower()
        rep = any(x in s for x in REP)
        if (mode == "reports") == rep and (rep or not any(x in s for x in SKIP)): yield d, t, u
if __name__ == "__main__":
    L = list(pick(sys.argv[1])); print(len(L))
    if "--list" in sys.argv:
        for d, t, u in L: print(d, u.rsplit("/", 1)[1][:90])
        sys.exit()
    for d, t, u in L:
        s, h, b = net.fetch(u, D / sys.argv[1] / (d[:10] + "_" + u.rsplit(",", 1)[1] + ".html"))
        if s != 200: print("STOP", s, u); break
    print("done")
