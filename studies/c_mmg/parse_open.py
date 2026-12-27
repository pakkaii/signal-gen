"""Open (not yet finally priced) tonnes at the end of each half-year, from the June and December quarter reports."""
import csv, pathlib, re, sys
from look_tables import text
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
out = []
for y in range(2010, 2027):
    for q in (2, 4):
        n = f"p_{y}Q{q}"
        if not (H / "data/docs" / (n + ".pdf")).exists(): continue
        L = text(n); i = next((i for i, l in enumerate(L) if re.search(r"open pricing.* at ", l, re.I)), None)
        if i is None: print(n, "NO TABLE"); continue
        head = i if len(re.findall(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", re.sub(r"(?i)^.*?\d{4}", "", L[i], count=1))) else i + 1
        H0 = L[head] if head != i else re.sub(r"(?i)^(.*?at.*?\d{4})", lambda m: " " * len(m[1]), L[i], count=1)
        cols = [(m.start(), m.end(), m[1].lower()[:3]) for m in re.finditer(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|grand total|total)", H0)]
        ms = [c for c in cols if c[2] in MON]
        first = 0 if q == 4 else 6
        print("==", n, re.sub(r"\s+", " ", L[head])[:110])
        j = head + 1; pend = ""
        while j < min(len(L), head + 16):
            l = L[j]; m = re.match(r"\s*(copper|zinc|lead|gold|silver|molybdenum|cobalt)", l, re.I)
            nums = [(x.start(), x[0]) for x in re.finditer(r"(?<![\w-])\d[\d,]*(?![\w])|(?<=\s)-(?=\s|$)", l)]
            if re.search(r"OPERATIONS|hedg|MMG .* Report", l): break
            if m and not nums: pend = m[1].lower()
            if nums and (m or pend and re.match(r'\s*(in concentrate\))?\s*[\d-]', l)):
                met = m[1].lower() if m else pend; pend = ''; v = [float(x.replace(",", "")) if x != "-" else 0.0 for _, x in nums]
                tot = v[-1]; body = v[:-1]; row = [0.0] * 6
                if len(nums) == 1: row[0] = tot                     # December 2011: one month only, no total
                elif len(body) == len(ms):
                    for (a, b, c), x in zip(ms, body): row[(MON[c] - first) % 12] += x
                else:                                    # blanks: place each number under the nearest heading
                    for (p, x), val in zip(nums[:-1], body):
                        c = min(ms, key=lambda c: abs((c[0] + c[1]) / 2 - (p + len(x) / 2))); row[(MON[c[2]] - first) % 12] += val
                flag = "" if abs(sum(row) - tot) <= 3 else "   <-- SUM OFF"
                print("  ", met, row, tot, flag, "" if len(body) == len(ms) else "(placed)")
                out.append([f"{y}H{q // 2}", met, *row, tot, n, "pounds" if re.search("pounds", l, re.I) else ""])
            j += 1
with open(H / "open_pricing.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("at metal m1 m2 m3 m4 m5 m6 total doc unit_note".split()); w.writerows(out)
