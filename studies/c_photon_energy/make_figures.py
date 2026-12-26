"""Reads the "Total Czech PP" row of every monthly report by word position -> data/figures.csv (never committed).
--check prints only sizes, dates and which cells were found: no output figure is shown before the rules are committed."""
import csv, datetime as dt, pathlib, pdfplumber, re, subprocess, sys
from words import czech_page
HERE = pathlib.Path(__file__).resolve().parent; D = HERE / "data"
MON = "January February March April May June July August September October November December".split()
NUM = re.compile(r"^-?\d{1,3}(?:[,.\s]\d{3})*$|^-?\d+$")
val = lambda s: int(re.sub(r"[^\d-]", "", s))
def release(path, ym):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True).stdout.decode("utf8", "replace")
    y, m = map(int, ym.split("-")); end = dt.date(y + m // 12, m % 12 + 1, 1); out = []
    for d, mo, yy in re.findall(r"(\d{1,2})(?:st|nd|rd|th)?\s+(" + "|".join(MON) + r")\s*,?\s*(20\d\d)", t):
        try: x = dt.date(int(yy), MON.index(mo) + 1, int(d))
        except ValueError: continue
        if 3 <= (x - end).days <= 35: out.append(x)
    fixed = {"2018-12": "2019-01-10"}      # the notice is signed "10 January 2018", a slip for 2019
    return fixed.get(ym) or (out[-1].isoformat() if out else "")
def glue(r):                            # one report prints thousands with spaces: join "14 996" again
    out = []
    for x in r:
        if out and re.fullmatch(r"\d{3}", x["text"]) and re.fullmatch(r"\d{1,3}(?: \d{3})*", out[-1]["text"]) and x["x0"] - out[-1]["x1"] < 3:
            out[-1] = {**out[-1], "text": out[-1]["text"] + " " + x["text"], "x1": x["x1"]}
        else: out.append(x)
    return out
def find(W):
    for x in W:
        if x["text"].startswith("Czech") and any(z["text"].startswith("Total") and abs(z["top"] - x["top"]) < 4 and 0 < x["x0"] - z["x0"] < 40 for z in W): return x
def row(path):
    try:
        n, w, W = czech_page(path); cz = find(W)
        if not cz:                      # the table runs over two pages
            with pdfplumber.open(path) as pdf:
                for i, p in enumerate(pdf.pages):
                    W = p.extract_words(x_tolerance=1.5, y_tolerance=2); cz = find(W); n = i + 1
                    if cz: break
    except Exception as e: print(path.stem, "file cannot be read:", type(e).__name__); return None
    if not cz: return None
    y = cz["top"]; r = glue(sorted((x for x in W if abs(x["top"] - y) < 4), key=lambda x: x["x0"]))
    return n, r, [x for x in r if NUM.match(x["text"]) and x["x0"] > cz["x1"] + 12]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    check = "--check" in sys.argv; out = []
    lim = [z for z in sys.argv[1:] if z[0] == "2"] or ["2013-01", "2030-01"]
    for p in sorted(q for q in (D / "pdf").glob("*.pdf") if lim[0] <= q.stem <= lim[-1]):
        q = row(p)
        if not q: print(p.stem, "NO ROW"); continue
        n, r, big = q; pct = [x["text"] for x in r if "%" in x["text"]]
        cap = val(big[0]["text"]) if big else None
        # order of columns: size, (price), output, projection, output so far this year, projection so far this year
        nums = [x for x in big[1:] if not any(z["text"] in ("EUR", "€") and 0 < z["x0"] - x["x1"] < 8 for z in r)]
        rel = release(p, p.stem)
        if check:
            print(p.stem, "size", cap, "| cells after size:", len(nums), "| % cells:", len(pct), "| dated", rel, "|", " ".join("%" if "%" in x["text"] else re.sub(r"\d", "#", x["text"]) for x in r))
        else:
            v = [val(x["text"]) for x in nums]
            out.append([p.stem, cap] + (v + [""] * 4)[:4] + ["|".join(pct), rel])
    if not check:
        with open(D / "figures_raw.csv", "w", newline="", encoding="utf8") as f:
            csv.writer(f).writerows([["month", "kwp", "prod", "proj", "ytd_prod", "ytd_proj", "pcts", "release"]] + out)
        print(len(out), "rows")
        R = {r[0]: r for r in out}; months = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in range(1, 13)]; bad = []
        with open(D / "figures.csv", "w", newline="", encoding="utf8") as f:
            c = csv.writer(f); c.writerow(["month", "kwp", "prod", "proj", "release", "note"])
            for i, k in enumerate(months):
                if k in R: c.writerow([k, *R[k][1:4], R[k][7], ""])
                elif 0 < i < len(months) - 1 and months[i - 1] in R and months[i + 1] in R and k[5:] not in ("01", "12"):
                    A, Z = R[months[i - 1]], R[months[i + 1]]      # missing report: next year-to-date less next month less the one before
                    c.writerow([k, A[1], Z[4] - Z[2] - A[4], Z[5] - Z[3] - A[5], "", "derived"])
                if k in R and k[5:] != "01" and months[i - 1] in R and R[k][4] and R[months[i - 1]][4]:
                    d = R[k][4] - R[months[i - 1]][4] - R[k][2]
                    if abs(d) > .01 * R[k][2]: bad.append((k, f"{d / R[k][2]:+.1%}"))
        print("year-to-date does not add up by more than 1%:", bad)
