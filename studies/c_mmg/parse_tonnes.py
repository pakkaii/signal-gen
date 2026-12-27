"""Reads payable metal sold and metal produced by mine from the June and December quarter reports (2012 on) into
tonnes_auto.csv; the two 2011 reports have another layout and are in tonnes_2011.csv (typed from the reports).
Every row: five quarters and two year-to-date columns. Prints each row whose quarters do not add up."""
import csv, pathlib, re, sys
from look_tables import text
H = pathlib.Path(__file__).resolve().parent
MINES = {"SEPON": "Sepon", "KINSEVERE": "Kinsevere", "CENTURY": "Century", "ROSEBERY": "Rosebery", "GOLDEN GROVE": "Golden Grove",
         "LAS BAMBAS": "Las Bambas", "DUGALD RIVER": "Dugald River", "KHOEMACAU": "Khoemacau"}
MET = ["copper", "zinc", "lead", "gold", "silver", "molybdenum", "cobalt"]
NUM = re.compile(r"(?<![\w.])(?:-(?!\S)|\(?\d[\d,]*(?:\.\d+)?\)?)(?!\S)")
def rows(name):
    L = text(name); st = next(i for i, l in enumerate(L) if re.search(r"QUARTER\s+ENDED", l, re.I)) - 3
    mine = metal = None; joint = ''; oz = 0; out = []; acc = []
    for j, l in enumerate(L[st:], st):
        s = re.sub(r"\s+", " ", l).strip()
        if re.match(r"payable metal in|contained metal", s, re.I) and not re.search(r"sold:$|concentrate$|production$", s) and (
                len(NUM.findall(re.sub(r"[a-z] - ", " ", s))) < 2 or not re.search(r"\b(tonnes|oz)\b", s)
                or (mine in ("Rosebery", "Las Bambas") and re.match(r"payable metal in( all)? (oz|tonnes)? ?[\d-]", s, re.I))):   # label and numbers may run over three lines
            for x in L[j + 1:j + 3]:
                x = re.sub(r"\s+", " ", x).strip()
                if re.match(r"(payable|contain|total|sales|production|mmg|grade|gold dor|ore|[A-Z &]{4,}$|\d+$|–|-)", x) or re.match(r"(payable|contain|total|sales|MMG|grade|gold dor|ore)", x, re.I): break
                s += " " + x
            nn = NUM.findall(re.sub(r"(sold|produced)\s+-", r"\1 ", s)); nn = [x for x in nn]
            unit = re.search(r"\b(tonnes|oz)\b", s)
            if unit and len(nn) >= 2 and not re.search(r"by-products|stream", s):
                lab0 = re.sub(r"\s+", " ", re.sub(r"\b(tonnes|oz)\b", "", NUM.sub("", s))).strip(" -")
                s = f"{lab0} {unit[1]} " + " ".join(nn)
        s = re.sub(r"(?i)^(contain(?:ing|ed copper produced|ed))\d+", r"\1", s)
        u0 = s;  u = re.sub(r"\d+$", "", s.upper()).replace("(CONTINUED)", "").strip()
        if u in MINES: mine = MINES[u]; metal = None; oz = 0; continue
        if re.match(r"gold dor", s, re.I): oz = 0
        m0 = re.match(r"^(COPPER|ZINC|LEAD|GOLD|SILVER|MOLYBDENUM|COBALT|HPM|HIGH PRECIOUS|PRECIOUS)\b[A-Z &/()-]*$", u)
        if m0 and not NUM.search(s[len(m0[0]):] or " "):
            metal = m0[1].lower() if m0[1].lower() in MET else None; joint = u; oz = 0; continue
        if re.search(r"payable|^(gold|silver|lead|copper|zinc) (oz|tonnes)|^contain(ed|ing)\b|contained .*produced|^production oz|produced\d* tonnes", s, re.I):
            parts = re.split(r"\b(?:tonnes|oz|lbs?|pounds|t)\b(?=\s+[-\d(])", s, maxsplit=1)
            if len(parts) < 2: 
                acc.append((name, mine, metal, s, "NO UNIT")); continue
            lab, n = parts[0], NUM.findall(parts[1])
            v = [0.0 if x == "-" else float(x.strip("()").replace(",", "")) for x in n]
            low = lab.lower(); mm = next((x for x in MET if re.search(r"\b" + x + r"\b", low.replace("lead concentrate", "").replace("copper concentrate", "").replace("zinc concentrate", "").replace("gold dore", ""))), metal)
            if re.search(r"payable", low) and re.search(r"payable metal in( all)?( products?)?( sold)?\s*$", low.strip()) and re.search(r"\boz\b", s[len(lab):len(lab) + 4]) and metal in ("gold", "silver", "copper", None) and mine not in ("Sepon", "Century", "Golden Grove"):
                mm = ["gold", "silver"][min(oz, 1)] if (metal != "silver" or "GOLD" in joint or mine == "Rosebery") else "silver"; oz += 1   # wrapped labels: gold first, silver second
            kind = "sold" if re.search(r"payable|^(gold|silver|lead|copper|zinc)", low) and not low.startswith("contain") else "made"
            if kind == "made" and not re.match(r"tonnes", s[len(lab):], re.I): continue
            out.append([name, mine, mm, kind, lab.strip(), v])
    return out, acc
def main():
    res = {}
    for y in range(2012, 2027):
        for q in (2, 4):
            n = f"p_{y}Q{q}"
            if not (H / "data/docs" / (n + ".pdf")).exists(): continue
            hdr = [re.sub(r"\s+", " ", l).strip() for l in text(n) if re.match(r"^\s*(JUN|DEC)\S*(\s+\d{4})?\s+(SEP|MAR)", l, re.I)]
            print("==", n, set(hdr))
            r, acc = rows(n)
            for a in acc: print("   ??", a)
            for _, mine, mm, kind, lab, v in r:
                if mine == "Dugald River" and y == 2018 and len(v) < 7:        # new mine: blanks on the left and right
                    v = [0.0] * (5 - (len(v) - 1)) + v[:-1] + [v[-1], 0.0]; print("   padded", mine, mm, kind, v)
                if len(v) != 7 or mine is None or mm is None:
                    print("   !!", mine, mm, kind, lab, v); continue
                if q == 2: now, prev, tot = v[3] + v[4], v[1] + v[2], v[5]
                else: now, prev, tot = v[3] + v[4], v[1] + v[2], None
                chk = now - tot if q == 2 else sum(v[1:5]) - v[5]
                if abs(chk) > max(3, .001 * abs(v[5])): print("   sum off", mine, mm, kind, lab, v, round(chk, 1))
                t = f"{y}H{q // 2}"; p = f"{y - 1}H2" if q == 2 else f"{y}H1"
                for h, x in ((t, now), (p, prev)):
                    k = (t, h, mine, mm); d = res.setdefault(k, {"sold": 0, "made": 0}); d[kind] += x
    with open(H / "tonnes_auto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["report", "half", "mine", "metal", "sold", "produced"])
        for k, d in sorted(res.items()): w.writerow([*k, round(d["sold"], 1), round(d["made"], 1)])
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); main()
