"""Reads the saved papers into data/revenue.csv, tonnes.csv, fees.csv. Prints checks only, no amounts (SHOW=1 prints the rows of what failed)."""
import csv, glob, logging, os, pathlib, re, sys
import pdfplumber
logging.disable(logging.CRITICAL)
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NUM = r"\(?-?\d[\d,]*(?:\.\d+)?\)?"
num = lambda s: float(s.replace(",", "").strip("()"))


def text(p):
    t = pathlib.Path(str(p) + ".txt")
    if not t.exists():
        with pdfplumber.open(p) as d:
            t.write_text("\n".join((g.extract_text() or "") for g in d.pages), encoding="utf-8")
    return t.read_text(encoding="utf-8")


squash = lambda l: re.sub(r"[^a-z]", "", l.lower())
CARGO = {"coal": "coal", "metalore": "ore", "metalores": "ore", "ironore": "ore", "oilandliquefiedchemicals": "oil", "oilandliquefiedchemical": "oil", "liquefiedcargoes": "oil", "container": "container", "containers": "container",
         "generalandothercargoes": "general", "generalandothercargo": "general", "generalcargoesandothers": "general", "generalandothercargos": "general", "total": "total"}


def notice(t):
    """two columns of million tonnes: this year, last year"""
    o = {}
    for l in t.split("\n"):
        m = re.match(rf"[\s-]*([A-Za-z ,&/]+?)(?:\s?\d(?:\s?,\s?\d)?(?=\s+\d))?\s*((?:{NUM}%?\s*)+)", l)
        if not m: continue
        k = CARGO.get(squash(m[1])); v = [num(x) for x in re.findall(NUM, m[2])]
        if k and len(v) >= 2 and k not in o: o[k] = v[:2]
    return o


def ports(t):
    """tonnes by port: this year, last year"""
    o = {}
    for l in t[max(t.lower().find("by port"), 0):].split("\n"):
        m = re.match(rf"\s*(Qinhuangdao|Caofeidian|Huanghua)\s*Port(?:\s?\d(?:\s?,\s?\d)?(?=\s+\d))?\s*((?:{NUM}%?\s*)+)", l)
        v = [num(x) for x in re.findall(NUM, m[2])] if m else []
        if len(v) >= 2 and m[1] not in o: o[m[1]] = v[:2]
    return o


def regions(t):
    """service income by place, yearly paper: Qinhuangdao and others, this year"""
    for a in ("Principal place of business", "Principal Operations by Regions", "By regions", "Breakdown of revenue", "breakdown of operating revenue", "Revenue is as follows"):
        i = t.find(a)
        if i < 0: continue
        o = {}
        for l in t[i:i + 2200].split("\n"):
            m = re.match(r"\s*(Qinhuangdao|[Oo]thers)\s+(\d[\d,]{6,}(?:\.\d+)?)", l)
            if m and (m[1] == "Qinhuangdao" or "Qinhuangdao" in o) and m[1].title() not in o: o[m[1].title()] = num(m[2])
        if len(o) == 2: return o
    return {}


def report(t):
    """first 'Revenue' line of the income statement with two amounts: this year, last year"""
    i = max(t.find("CONSOLIDATED INCOME STATEMENT"), 0) or t.upper().find("CONSOLIDATED INCOME STATEMENT")
    for l in t[i:].split("\n"):
        m = re.match(r"\s*(?:I\.\s*|1\.\s*|Including:\s*)?(?:Operating\s+)?[Rr]evenue\b\D*?(?:\s\d{1,2}(?:\(\d+\))?)?\s+(\d[\d,]{6,}(?:\.\d+)?)\s+(\d[\d,]{6,}(?:\.\d+)?)", l)
        if m:
            v = re.findall(r"\d[\d,]{6,}\.\d\d", l)          # older nine-month papers: July-September twice, then nine months twice
            return (num(v[2]), num(v[3])) if len(v) == 4 else (num(m[1]), num(m[2]))


SERV = [("coal", r"coal and relevant|^and relevant products"), ("ore", r"(?:metal )?ores? and relevant"), ("general", r"general and other|^(?:and )?other cargo"), ("container", r"container service"), ("oil", r"liquefied|liquid|Fluid cargo"), ("other", r"^(?:Revenue from )?[Oo]thers\b")]


def services(t):
    """table 'Main types of services' of the notes, else the table by industries: this year, last year"""
    for a in ("Main types of services", "ain types of service", "breakdown of operating revenue", "Revenue is as follows", "Breakdown of revenue", "categorised as follows", "categorized as follows"):
        i = t.find(a)
        while i >= 0:
            o = {}
            for l in t[i:i + 2500].split("\n")[1:]:
                v = re.findall(r"\d[\d,]{5,}(?:\.\d+)?", l)
                if len(v) < 2: continue
                for k, rx in SERV:
                    if k not in o and re.search(rx, l, re.I if k != "other" else 0): o[k] = [num(v[0]), num(v[2] if len(v) == 4 else v[1])]; break
            if {"coal", "ore"} <= set(o): return o
            i = t.find(a, i + 5)
    return {}


def main():
    K = "coal ore oil container general total".split(); N, R, F, G, P = {}, {}, {}, {}, {}
    for p in sorted(glob.glob(str(H / "data/docs/*.pdf"))):
        k, y, q = re.search(r"(notice|report)_(\d{4})Q(\d)", p).groups(); y, q = int(y), int(q); t = text(p)
        if k == "notice":
            o = notice(t); N[y, q] = o; P[y, q] = ports(t)
            z = P[y, q]
            if len(z) < 3 or any(abs(sum(v[c] for v in z.values()) - o["total"][c]) > .03 for c in (0, 1)): print("ports", y, q, "missing or sum off", len(z))
            bad = [c for c in K if c not in o] or [c for c in (0, 1) if abs(sum(o[x][c] for x in K[:5]) - o["total"][c]) > .03]
            if bad: print("notice", y, q, "missing or sum off", bad); (os.environ.get("SHOW") and print(t[:3500]))
        else:
            r = report(t); R[y, q] = r
            if not r: print("no revenue", y, q)
            if q == 4:
                F[y] = services(t); G[y] = regions(t)
                print("regions", y, f"sum / revenue {sum(G[y].values()) / r[0]:.4f}" if r and G[y] else "missing")
                if {"coal", "ore", "general", "container", "oil", "other"} - set(F[y]): print("services", y, "missing", {"coal", "ore", "general", "container", "oil", "other"} - set(F[y]))
                elif r: print("services", y, f"sum / revenue {sum(v[0] for v in F[y].values()) / r[0]:.4f}, others {F[y]['other'][0] / r[0]:.3%}")
    for (y, q), o in sorted(N.items()):                       # printed year-ago column against first print, and rising totals
        b = N.get((y - 1, q))
        if b and "total" in o and "total" in b:
            d = o["total"][1] / b["total"][0] - 1
            if abs(d) > .002: print("tonnes restated", y - 1, q, f"{abs(d):.1%}")
            for c in K[:5]:
                if c in o and c in b and b[c][0] and abs(o[c][1] / b[c][0] - 1) > .01: print("   cargo", c, y - 1, q, f"{abs(o[c][1] / b[c][0] - 1):.1%}")
    for (y, q), r in sorted(R.items()):
        b = R.get((y - 1, q))
        if r and b and abs(r[1] / b[0] - 1) > .0005: print("revenue restated", y - 1, q, f"{abs(r[1] / b[0] - 1):.2%}")
        t = text(H / f"data/docs/report_{y}Q{q}.pdf")
        z = re.search(r"\n\s*Revenue\s+(\d[\d,]{6,}\.\d\d)\s+\(?-?[\d.]+\)?%?\s+(\d[\d,]{6,}\.\d\d)", t)
        if q == 3 and r and z and R.get((y, 2)): print("July-September printed v difference", y, f"{abs(num(z[1]) / (r[0] - R[y, 2][0]) - 1):.3%}", "year to date agrees", abs(num(z[2]) - r[0]) < 1)
    if "write" in sys.argv:
        with open(H / "data/tonnes.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["year", "quarter", *K, *[k + "_c" for k in K]])
            for (y, q), o in sorted(N.items()): w.writerow([y, q, *[o[k][0] for k in K], *[o[k][1] for k in K]])
        with open(H / "data/ports.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("year quarter Qinhuangdao Caofeidian Huanghua Qinhuangdao_c Caofeidian_c Huanghua_c".split())
            for (y, q), o in sorted(P.items()): w.writerow([y, q, *[o[k][c] for c in (0, 1) for k in ("Qinhuangdao", "Caofeidian", "Huanghua")]])
        with open(H / "data/regions.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("year Qinhuangdao others".split())
            for y, o in sorted(G.items()):
                if o: w.writerow([y, o["Qinhuangdao"], o["Others"]])
        with open(H / "data/revenue.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("year quarter ytd comp".split())
            for (y, q), r in sorted(R.items()): w.writerow([y, q, *r])
        with open(H / "data/fees.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["year", *K[:5], "other"])
            for y, o in sorted(F.items()): w.writerow([y, *[o[k][0] for k in K[:5]], o["other"][0]])


if __name__ == "__main__":
    main()
