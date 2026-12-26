"""read_traffic.py: aircraft and passenger movements at the two Bangkok airports from the traffic PDFs kept by studies/c_aot
(read only, nothing downloaded). Writes data/traffic.csv. International + domestic must equal the printed total."""
import csv, pathlib, re, subprocess, sys
import pdfplumber
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; SRC = H.parent / "c_aot" / "data" / "traffic"
def words(page):
    ch = [c for c in page.dedupe_chars(tolerance=1).chars if c["text"].strip()]; rows = {}; ws = []
    for c in ch: rows.setdefault(round(c["top"]), []).append(c)
    for top, cs in rows.items():
        cs.sort(key=lambda c: c["x0"]); w = None
        for c in cs:
            if w and c["x0"] - w["x1"] <= 3: w["text"] += c["text"]; w["x1"] = c["x1"]
            else: w = {"text": c["text"], "x0": c["x0"], "x1": c["x1"], "top": top}; ws.append(w)
    return ws
def triples(ws, lab, a, b):
    """The first row with this label between heights a and b whose three counts add up."""
    out = None
    for z in ws:
        if re.fullmatch(lab, z["text"]) and z["x0"] < 200 and a < z["top"] < b:
            r = sorted((w["x0"], int(w["text"].replace(",", ""))) for w in ws if abs(w["top"] - z["top"]) < 6 and re.fullmatch(r"\d{1,3}(,\d{3})+|\d{1,3}", w["text"]))
            v = [x for _, x in r]
            if len(v) == 3 and v[0] + v[1] == v[2]: return v
            out = out or v
    return ["BAD " + str(out)] + [""] * 2
def read(f):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
    title = re.sub(r"\s+", " ", next((l for l in t.splitlines() if "Traffic" in l), "")).strip()[:95]
    with pdfplumber.open(f) as pdf: ws = words(pdf.pages[0])
    top = lambda s: next((z["top"] for z in ws if z["text"].startswith(s) and z["x0"] < 200), None)
    A, P, C = top("Aircraft"), top("Passenger"), top("Cargo")
    if None in (A, P, C): return [title, f"NO HEADS {A} {P} {C}"]
    r = [title]
    for a, b in ((A, P), (P, C)):
        for lab in ("Suvarnabhumi", "DonMueang|DonMuang|Mueang"): r += triples(ws, lab, a, b)
    return r
if __name__ == "__main__":
    with open(H / "data" / "traffic.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow("file title".split() + [f"{k}_{a}_{s}" for k in ("air", "pax") for a in ("bkk", "dmk") for s in ("int", "dom", "tot")])
        for f in sorted(SRC.glob("2*.pdf")): r = read(f); w.writerow([f.name] + r); print(f.name, *r, sep=" | ")
