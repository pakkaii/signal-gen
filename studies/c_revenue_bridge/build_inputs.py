"""Hand-collected notes in in/ -> figures.csv, weights.csv, deals.csv. No scoring here.
in/<group>_fig.txt   quarter release revenue organic% purchase% link
in/<group>_tab.txt   period total total_year_ago currency purchases_now purchases_year_ago link (purchases carry the sign of the table: minus = added sales taken out; H1, M9, FY rows give the quarters between)
in/<group>_rel.txt   quarter release_date
in/<group>_deals.txt "@link", then: YYYY-MM[-DD] yearly_sales name [known=date]
in/<group>_w.txt     "@anchor link", then: amount label"""
import calendar
import csv
import datetime as dt
import pathlib
import re
H = pathlib.Path(__file__).resolve().parent
G = ["Indutrade", "Randstad", "Securitas", "Lagercrantz", "Addtech", "Loomis"]
ONE = {"Sweden": "SEK SE", "Finland": "EUR FI", "Norway": "NOK NO", "Denmark": "DKK DK", "Germany": "EUR DE", "Netherlands": "EUR NL",
       "Benelux": "EUR NL", "Belgium": "EUR BE", "France": "EUR FR", "Spain": "EUR ES", "Iberia": "EUR ES", "Italy": "EUR IT",
       "Portugal": "EUR ES", "Austria": "EUR AT", "Switzerland": "CHF CH", "Poland": "PLN PL", "UK": "GBP UK", "US": "USD US", "Canada": "CAD US",
       "North America": "USD US", "Other Europe": "EUR DE", "Baltics Russia Poland": "EUR PL", "Baltics": "EUR PL",
       "Rest of world": "USD XX", "Asia": "USD XX", "Other": "USD XX", "Other half euro": "EUR DE", "Turkey": "TRY XX", "Argentina": "USD XX", "EUR": "EUR DE",
       "Australia": "AUD XX", "Czech": "CZK XX", "Hungary": "HUF XX", "Romania": "RON XX", "China": "CNY XX", "Brazil": "BRL XX"}
SPLIT = {"Other mixed": [("Other half euro", .5), ("Other", .5)], "Denmark and Norway": [("Denmark", .6), ("Norway", .4)]}
# Indutrade 2015: shares by business area (rows) x sales of the six areas
AREA = [1283, 2234, 1249, 2446, 938, 3772]
I15 = {"Asia": (1, 3, 1, 0, 15, 8), "Baltics Russia Poland": (2, 6, 18, 5, 2, 1), "Benelux": (1, 0, 1, 1, 2, 23), "Denmark": (0, 14, 13, 4, 2, 1),
       "Finland": (89, 7, 1, 11, 2, 0), "North America": (0, 0, 3, 0, 19, 8), "Norway": (0, 10, 9, 14, 1, 0), "Switzerland": (0, 0, 0, 0, 1, 14),
       "UK": (1, 8, 2, 0, 3, 22), "Sweden": (1, 49, 46, 63, 30, 0), "Germany": (3, 2, 2, 1, 11, 10), "Other": (2, 1, 4, 1, 12, 13)}


def lines(g, k):
    p = H / "in" / f"{g.lower()}_{k}.txt"
    return [x.strip() for x in open(p, encoding="utf-8") if x.strip() and not x.startswith("#")] if p.exists() else []


def table(g):
    """SEK amounts -> quarter: revenue, organic %, purchase %, link"""
    t = {}
    for x in lines(g, "tab"):
        p, *v, link = x.split()
        t[p] = ([float(a) for a in v], link)
    sub = lambda *a: [a[0][i] - sum(b[i] for b in a[1:]) for i in range(5)]
    for y in {p[:4] for p in t}:
        k = lambda s: t.get(y + s)
        def put(s, a, link):
            t.setdefault(y + s, (a, link))
        if k("H1") and k("Q2"): put("Q1", sub(k("H1")[0], k("Q2")[0]), k("H1")[1])
        if k("H1") and k("Q1"): put("Q2", sub(k("H1")[0], k("Q1")[0]), k("H1")[1])
        if k("M9") and k("H1"): put("Q3", sub(k("M9")[0], k("H1")[0]), k("M9")[1])
        if k("FY") and k("Q4") and k("H1"): put("Q3", sub(k("FY")[0], k("Q4")[0], k("H1")[0]), k("FY")[1])
        if k("M9") and k("Q3") and k("Q1"): put("Q2", sub(k("M9")[0], k("Q3")[0], k("Q1")[0]), k("M9")[1])
    out = {}
    for p, (v, link) in t.items():
        if p[4] == "Q":
            now, ago, cur, a1, a0 = v
            out[p] = (now, 100 * ((now + cur + a1) / (ago + a0) - 1), 100 * ((a0 - a1) / ago), link)
    return out


def main():
    F, W, D = [], [], []
    for g in G:
        rel = dict(x.split()[:2] for x in lines(g, "rel"))
        T = table(g)
        for q, (now, o, pu, link) in sorted(T.items()):
            if q in rel:
                F.append([g, q, now, rel[q], round(o, 3), round(pu, 3), "", link])
        for x in lines(g, "fig"):
            q, r, rev, o, pu, *rest = x.split()
            if q not in T:
                nz = lambda a: "" if a == "." else a
                F.append([g, q, rev, r, nz(o), nz(pu), "", rest[-1]])
        link = anchor = ""
        for x in lines(g, "w"):
            if x.startswith("@@"):
                for lab, s in I15.items():
                    W.append([g, 2015, round(sum(a * b for a, b in zip(s, AREA)) / 100, 1), *ONE[lab].split(), lab, link])
            elif x.startswith("@"):
                anchor, link = x[1:].split()
            else:
                a, lab = x.split(" ", 1)
                for l2, part in SPLIT.get(lab, [(lab, 1)]):
                    W.append([g, anchor, round(float(a) * part, 1), *ONE[l2].split(), lab, link])
        for x in lines(g, "deals"):
            if x.startswith("@"):
                link = x[1:]
                continue
            d, s, name = x.split(" ", 2)
            m = re.search(r"known=(\S+)", name)
            y, mo = int(d[:4]), int(d[5:7])
            known = m.group(1) if m else d if len(d) == 10 else f"{y}-{mo:02d}-{calendar.monthrange(y, mo)[1]}"
            D.append([g, d if len(d) == 10 else d + "-01", s, known, re.sub(r"\s*known=\S+", "", name), link])
    for n, head, R in (("figures.csv", "group quarter revenue release_date organic_pct purchase_pct restated_year_ago link", F),
                       ("weights.csv", "group anchor share currency calendar label link", W), ("deals.csv", "group from yearly_sales known name link", D)):
        with open(H / n, "w", newline="", encoding="utf-8") as f:
            c = csv.writer(f)
            c.writerow(head.split())
            c.writerows(R)
        print(n, len(R))
    for g in G:
        q = sorted(r[1] for r in F if r[0] == g)
        need = [f"{y}Q{k}" for y in (2015, 2016, 2017, 2018, 2019, 2023, 2024, 2025, 2026) for k in (1, 2, 3, 4) if f"{y}Q{k}" < "2026Q4"]
        print(g, len(q), "missing", [x for x in need if x not in q])


if __name__ == "__main__":
    main()
