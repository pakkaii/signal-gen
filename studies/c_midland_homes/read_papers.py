"""Reads the frozen row 'Revenues from external customers', column 'Residential properties' (first number) and group total (last number) from each results notice.
First block = the period of the notice, second = the year before. Checks: columns add up to the total. -> data/segment.csv (local)"""
import csv, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", s)]
out, bad = [], []
for f in sorted((H / "data/txt").glob("results_*.txt")):
    p = f.stem.split("_")[1]; L = f.read_text(encoding="utf8").replace("▬", "").splitlines(); got = []
    for i, x in enumerate(L):
        if re.match(r"(Revenues? from external( customers)?|External( sales)?)\b", x):
            y = x if len(num(x)) >= 3 else x + " " + L[i + 1]
            n = num(y)
            if len(n) < 4: continue
            head = " ".join(L[max(0, i - 14):i])
            got.append((n, "esidential" in head, re.findall(r"\b20[0-2]\d\b", " ".join(L[max(0, i - 16):i]))[-1:]))
    got = got[:2]
    for c, (n, r, yr) in zip(("cur", "prev"), got):
        body = n[:-1]; adds = abs(sum(body) - n[-1]) <= 3 or abs(body[0] + body[1] - body[2]) <= 3 and abs(body[2] + sum(body[3:]) - n[-1]) <= 3
        want = str(int(p[:4]) - (c == "prev"))
        if not (adds and r and (not yr or yr[0] == want)): bad.append((p, c, adds, r, yr))
        out.append([p, c, n[0], n[-1]])
    if len(got) != 2: bad.append((p, "rows", len(got)))
with open(H / "data/segment.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "column", "residential", "group"]); w.writerows(out)
print("notices", len({o[0] for o in out}), "rows", len(out), "| to look at:", bad)
V = {(o[0], o[1]): o[2:] for o in out}
n = 0
for (p, c), v in V.items():
    w = V.get((str(int(p[:4]) + 1) + p[4:], "prev"))
    if c == "cur" and w:
        n += 1
        for k in (0, 1):
            if w[k] != v[k]: print("year-ago column a year later differs:", p, ("residential", "group")[k], "by 5% or more" if abs(w[k] / v[k] - 1) >= .05 else "by less than 5%")
print("first prints compared with the year-ago column of the next year:", n)
