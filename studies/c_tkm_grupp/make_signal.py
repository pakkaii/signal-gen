"""New passenger cars (M1, M1G) first registered per month, Kia and all makes, from the agency's sheets. Writes data/signal.csv.
Prefers the detailed sheet 'Uued sõidukid' (category, make, ..., count last). Prints each file's own save date and server date."""
import csv, datetime as dt, pathlib, struct, re, sys, warnings, zipfile
import pandas as pd
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
norm = lambda v: " ".join(str(v).split()).upper()
def table(d):
    """finds the header row with a category column and a make column followed by a count column; sums M1 rows"""
    for i in range(min(12, len(d))):
        h = [norm(v) for v in d.iloc[i]]
        cat = next((j for j, v in enumerate(h) if v in ("KAT", "KATEGOORIA", "KAT.")), None)
        mk = next((j for j, v in enumerate(h) if v == "MARK"), None)
        n = next((j for j, v in enumerate(h) if v in ("KOKKU", "ARV", "UUED", "KOGUS", "SÕIDUKEID")), None)
        if mk is not None and n is not None: return i, cat, mk, n, h
    return None
def one(f):
    x = pd.read_excel(f, sheet_name=None, header=None); out = {}
    for k, d in x.items():
        if not re.search(r"(?i)uu[es]", k) or re.search(r"(?i)kytus|kütus", k): continue
        t = table(d)
        if not t: continue
        i, cat, mk, n, h = t; b = d.iloc[i + 1:]
        if cat is not None: b = b[b[cat].map(norm).isin(("M1", "M1G"))]
        c = pd.to_numeric(b[n], errors="coerce").fillna(0); m = b[mk].map(norm)
        ok = m.ne("NAN") & ~m.str.contains("KOKKU")
        out[k] = (int(c[ok & m.str.startswith("KIA")].sum()), int(c[ok].sum()), h[n], sorted(set(m[m.str.startswith("KIA")])))
    return out
def saved(f):
    try:
        if f.suffix == ".xlsx":
            c = zipfile.ZipFile(f).read("docProps/core.xml").decode("utf8", "replace"); m = re.search(r"modified[^>]*>([^<]+)", c); return m.group(1)[:10] if m else ""
        b = f.read_bytes(); i = b.find(bytes.fromhex("E0859FF2F94F6810AB9108002B27B3D9"))      # summary block of old Excel files
        o = i + 20; n = struct.unpack("<I", b[o + 4:o + 8])[0]
        for j in range(n):
            pid, off = struct.unpack("<II", b[o + 8 + 8 * j:o + 16 + 8 * j])
            if pid == 13: return str(dt.datetime(1601, 1, 1) + dt.timedelta(microseconds=struct.unpack("<Q", b[o + off + 4:o + off + 12])[0] // 10))[:10]
        return ""
    except Exception as e: return "?" + type(e).__name__
if __name__ == "__main__":
    R = []
    for f in sorted((H / "data" / "sheets").glob("20*.xls*")):
        o = one(f); print(f.stem, saved(f), {k[:22]: v for k, v in o.items()}, flush=True); R.append((f.stem, saved(f), o))
    W, note = [], []
    for k, s, o in R:
        a = next((v for n, v in o.items() if n.strip().startswith("Uued")), None); b = next((v for n, v in o.items() if n.strip().startswith("Sõidu")), None)
        v = a if a and a[1] >= 100 else b
        if v is None: note.append((k, "NO TABLE", list(o))); continue
        if a and b and a[:2] != b[:2]: note.append((k, "two tables differ", a[:2], b[:2], "used", v[:2]))
        y, m = map(int, k.split("-")); lim = f"{y + (m == 12)}-{m % 12 + 1:02d}-10"
        W.append((k, v[0], v[1], s))
        if m % 3 == 2 and not (k < s <= lim): note.append((k, "second month, file save date not by the 10th:", s))
    with open(H / "data" / "signal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["month", "kia", "all_makes", "file_saved"]); w.writerows(W)
    print("\nNOTES"); [print(n) for n in note]; print(len(W), "months", W[0][0], W[-1][0])
