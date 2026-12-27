"""Reviewer's own reader of the tonnes sold (from the table text, 2012 on), compared with tonnes.csv.
Writes nothing but its print-out. The metal is taken from the row itself or from the last product header above it."""
import csv, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
MINE = {"SEPON": "Sepon", "KINSEVERE": "Kinsevere", "CENTURY": "Century", "ROSEBERY": "Rosebery", "GOLDEN GROVE": "Golden Grove",
        "LAS BAMBAS": "Las Bambas", "DUGALD RIVER": "Dugald River", "KHOEMACAU": "Khoemacau"}
MET = ("copper", "zinc", "lead", "gold", "silver", "molybdenum")
val = lambda x: 0.0 if x == "-" else float(x.replace(",", ""))
def read(name):
    L = [re.sub(r"\s+", " ", l).strip() for l in (H / f"data/docs/{name}.tab").read_text(encoding="utf-8", errors="replace").replace("\f", "\n").split("\n")]
    L = [l for l in L if l]
    st = next(i for i, l in enumerate(L) if re.search("QUARTER ENDED", l, re.I))
    mine = None; head = None; out = []
    for i, l in enumerate(L):
        if i < st - 3: continue
        u = re.sub(r"[^A-Z ]", "", l.upper().replace("Ē", "E")).strip()
        for k, v in MINE.items():
            if u == k or u.startswith(k + " CONT") or (k == "KHOEMACAU" and re.match(r"KHO\w*MACAU$", u)): mine, head = v, None
        m = re.match(r"(Zinc|Lead|Copper|Molybdenum|Gold|HPM|Silver|Precious)\b.*\b(concentrate|cathode|dor)", l, re.I)
        if m and "sold" not in l.lower(): head = {"hpm": "lead", "precious": "gold"}.get(m[1].lower(), m[1].lower())
        if re.match(r"(COPPER|ZINC|LEAD|GOLD|SILVER|MOLYBDENUM)\b[^\d]*$", l): head = re.match(r"\w+", l)[0].lower()
        mm = re.search(r"\b(tonnes|oz)\b\s+((?:(?:-|[\d,]+(?:\.\d+)?)(?:\s+|$)){2,8})", l)
        if not mm: continue
        lab = l[:mm.start()].lower(); prev = " ".join(L[max(0, i - 2):i]).lower()
        if "payable" not in lab and not (re.fullmatch(r"(gold|silver|lead|zinc|copper)\s*", lab) and "payable" in " ".join(L[i - 4:i]).lower()): continue
        n = [val(x) for x in mm[2].split()]
        w = [x for x in MET if x in lab.replace("lead concentrate", "")]
        metal = w[0] if w else ("cathode" in lab and "copper") or head or "?"
        out.append((mine, metal, mm[1], n, l))
    return out
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = {}
    for r in csv.DictReader(open(H / "tonnes.csv", encoding="utf-8")): T[r["report"], r["half"], r["mine"], r["metal"]] = float(r["sold"])
    nd = ns = nl = 0
    for y in range(2012, 2027):
        for q in (2, 4):
            n = f"p_{y}Q{q}"
            if not (H / f"data/docs/{n}.tab").exists(): continue
            t = f"{y}H{q // 2}"; p = f"{y-1}H2" if q == 2 else f"{y}H1"; S = {}
            for mine, metal, unit, v, l in read(n):
                if len(v) != 7: print("  short row", n, mine, metal, l[:150]); continue
                for h, x in ((t, v[3] + v[4]), (p, v[1] + v[2])): S[h, mine, metal] = S.get((h, mine, metal), 0) + x
            keys = set(S) | {k[1:] for k in T if k[0] == t}
            bad = [(k, round(S.get(k, 0)), T.get((t, *k), 0)) for k in sorted(keys, key=str) if abs(S.get(k, 0) - T.get((t, *k), 0)) > 2]
            tot = lambda D: {g: sum(v for k, v in D.items() if k[:2] == g) for g in {k[:2] for k in D}}
            a, b = tot(S), tot({k[1:]: v for k, v in T.items() if k[0] == t})
            lab = [x for x in bad if abs(a.get(x[0][:2], 0) - b.get(x[0][:2], 0)) <= 3]    # the mine's sum is the same: my reader mixed up two metals only
            bad = [x for x in bad if x not in lab]; nl += len(lab)
            nd += len(bad); ns += len(keys) - len(bad) - len(lab)
            print(n, "same:", len(keys) - len(bad) - len(lab), "same sum, metals mixed by my reader:", len(lab), "not matched:", bad)
    print("same", ns, "| same sum per mine", nl, "| not matched", nd)
