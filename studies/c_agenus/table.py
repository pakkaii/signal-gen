"""table.py PDF...: on every page with a vaccines table, prints the words at the height of the labels Shingrix and Arexvy, with their left edge."""
import re, sys, pdfplumber
sys.stdout.reconfigure(encoding="utf-8")
for p in sys.argv[1:]:
    print("=====", p.split("gsk_")[-1])
    with pdfplumber.open(p) as d:
        for i, g in enumerate(d.pages):
            t = g.extract_text() or ""
            if not (re.search(r"Shingrix", t) and re.search(r"Bexsero", t) and re.search(r"(?i)vaccines turnover|turnover by|three months ended|Vaccines", t) and re.search(r"Fluarix|Influenza", t)): continue
            W = g.extract_words(); head = [w["text"] for w in W if w["top"] < g.height * .3]
            print(f"-- page {i+1}: {' '.join(re.findall(r'(?i)(?:three|six|nine) months ended [0-9]+ [A-Z][a-z]+ [0-9]{4}|(?:year|quarter) ended [0-9]+ [A-Z][a-z]+ [0-9]{4}', t)[:4])}")
            for w in W:
                if w["text"] in ("Shingrix", "Arexvy") and w["x0"] < g.width * .25:
                    r = [(round(v["x0"]), v["text"]) for v in sorted(W, key=lambda v: v["x0"]) if abs((v["top"] + v["bottom"] - w["top"] - w["bottom"]) / 2) < 3.5]
                    if sum(bool(re.search(r"\d", x[1])) for x in r) >= 1 and len(r) < 25: print("  ", round(w["top"]), " ".join(f"{a}@{x}" for x, a in r))
