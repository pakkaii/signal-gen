"""crawl.py KIND YYYY-MM[:DD] ...   finds Getlink's files in the state's open store, which lists files without company names.
KIND: notice (monthly traffic) or revenue. Opens likely files one at a time (one of each French/English pair first),
keeps Getlink's under data/pdf, forgets the rest. data/checked.json remembers what was opened."""
import json, pathlib, re, subprocess, sys
from ls import ls
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REG = DATA / "checked.json"; seen = json.loads(REG.read_text()) if REG.exists() else {}
PDF = DATA / "pdf"; PDF.mkdir(exist_ok=True, parents=True); TMP = DATA / "tmp"; TMP.mkdir(exist_ok=True)
def kb(s): return float(s[:-1]) * (1024 if s.endswith("M") else 1) if s[-1] in "KM" else float(s) / 1024
def look(y, m, name):
    if name in seen: return seen[name]
    t = TMP / name
    s, h, b = fetch(f"https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/{y}/{m}/{name}", t)
    if s != 200: seen[name] = f"status {s}"; save(); return seen[name]
    txt = subprocess.run(["pdftotext", "-layout", str(t), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    k = "other"
    if re.search(r"getlink|eurotunnel", txt[:6000], re.I):
        head = txt[:1500].lower()
        money = re.search(r"\u20ac|exchange rate|taux de change|million d", txt, re.I)
        if re.search(r"truck shuttles|navettes camions|leshuttle freight|le shuttle freight", txt, re.I) and re.search(r"traffic|trafic|activity|activit", head) and not money: k = "notice"
        elif re.search(r"revenue|chiffre d.affaires", head): k = "revenue"
        else: k = "getlink"
        t.replace(PDF / name); (PDF / name).with_suffix(".txt").write_text(txt, encoding="utf-8")
        eng = bool(re.search(r"press release", txt, re.I)); k += " en" if eng else " fr"
    elif t.exists(): t.unlink()
    if not txt.strip(): k = "no text"
    seen[name] = k; save(); return k
def save(): REG.write_text(json.dumps(seen))
def month(kind, spec):
    ym, day, ref = (spec.split(":") + ["", ""])[:3]; y, m = ym.split("-"); ref = float(ref or 0)   # ref: usual file size in KB
    f = []
    if not isinstance(ls(f"BWR/{y}/{m}/"), list): print(spec, "no such folder", flush=True); return
    for n, d, s in ls(f"BWR/{y}/{m}/"):
        x = re.match(r"FCBWR(\d+)_\d{6}(\d\d)\.pdf$", n)
        early = d[:10] == f"{y}-{m}-{x[2]}" and d[11:13] <= "13" if x else 0      # stored the same morning
        if x: f.append((int(x[1]), int(x[2]), kb(s), n, not early))
    f.sort()
    lo, hi, g = (4, 16, int(day or 9)) if kind == "notice" else (int(day or 21) - 2, int(day or 21) + 2, int(day or 21))
    cap = 330 if kind == "notice" else 2500
    c = [x for x in f if lo <= x[1] <= hi and x[2] <= cap and x[2] > 5]
    second = {b[0] for a, b in zip(c, c[1:]) if b[0] - a[0] <= 2 and abs(a[2] - b[2]) <= .2 * max(a[2], b[2])}
    c.sort(key=lambda x: (abs(x[1] - g) > 5, bool(ref) and not ref / 1.5 < x[2] < ref * 1.5, x[4], abs(x[1] - g), x[1], x[0] in second, x[0]))
    n = 0
    for x in c:
        if n >= 32: break                                  # enough; the gap is noted
        new = x[3] not in seen; k = look(y, m, x[3]); n += new
        if k.startswith(kind):
            for z in f:                                   # its other-language twin
                if z[0] != x[0] and abs(z[0] - x[0]) <= 3 and not k.endswith("en"):
                    if look(y, m, z[3]) == kind + " en": x = z; k = kind + " en"; break
            print(spec, "FOUND", x[3], k, "after", n, "opened", flush=True); return
    print(spec, "not found,", n, "opened of", len(c), flush=True)
if __name__ == "__main__":
    for sp in sys.argv[2:]: month(sys.argv[1], sp)
