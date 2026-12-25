"""parse_notices.py: reads trucks and passenger vehicles, January to date, this year and last, from the saved notices."""
import json, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = json.load(open("data/checked.json"))
def rows(t):
    n = lambda s: [int(x.replace(",", "")) for x in re.findall(r"(?<![\d,.])\d{1,3}(?:,\d{3})+(?!\d)", s)]
    out = {}
    L = t.splitlines()
    for i, l in enumerate(L):
        v = n(l)
        if len(v) >= 4:
            near = " ".join(L[max(0, i - 2): i + 2]).lower()
            k = "trucks" if ("trucks" not in out and "truck" in near) else "cars"
            out.setdefault(k, v[:4])
    return out
if __name__ == "__main__":
    for f, k in sorted(D.items(), key=lambda x: x[0][-12:]):
        if k == "notice en":
            t = pathlib.Path("data/pdf/" + f).with_suffix(".txt").read_text(encoding="utf-8")
            title = next((l.strip() for l in t.splitlines() if re.search(r"traffic", l, re.I)), "")
            r = rows(t); print(f, "|", title[:60], "|", r)
