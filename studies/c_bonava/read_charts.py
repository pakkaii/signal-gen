"""Reads the completion charts from the drawings inside the reports: every bar, by country, and the sold line.
Writes data/charts.json (private). Prints checks against the totals printed above the bars."""
import json, re, sys, statistics as st
import pdfplumber
import pathlib
H = pathlib.Path(__file__).resolve().parent
PAGES = json.load(open(H / "data" / "chart_pages.json"))
CN = {"sweden": "Sweden", "germany": "Germany", "finland": "Finland", "denmark": "Denmark-Norway", "norway": "Norway", "nordic": "Nordic", "balticum": "Baltics",
      "baltics": "Baltics", "estonia": "Baltics", "latvia": "Baltics", "investors": "ALL", "st.": "St Petersburg", "s:t": "St Petersburg", "petersburg": "St Petersburg"}
num = lambda s: int(s.replace(",", "").replace(" ", ""))
def axes(words):
    """columns of axis numbers that go down to 0"""
    W = [w for w in words if re.fullmatch(r"\d{1,2},\d{3}|\d{1,3}", w["text"])]
    out = []
    for z in [w for w in W if w["text"] == "0"]:
        col = sorted([w for w in W if abs(w["x1"] - z["x1"]) < 2.5 and w["top"] <= z["top"] + .1], key=lambda w: -w["top"])
        v = [num(w["text"]) for w in col]
        good = [col[0]]
        for w in col[1:]:
            if num(w["text"]) > num(good[-1]["text"]): good.append(w)
        if len(good) >= 4:
            ys = [(w["top"] + w["bottom"]) / 2 for w in good]; vs = [num(w["text"]) for w in good]
            step = [b - a for a, b in zip(vs, vs[1:])]
            if max(step) - min(step) <= 1:
                slope = (vs[-1] - vs[0]) / (ys[0] - ys[-1])
                out.append({"x": z["x1"], "y0": ys[0], "ytop": ys[-1], "perpt": slope, "max": vs[-1]})
    return out
def read(rep):
    o = {}
    with pdfplumber.open(H / "data" / "reports" / f"{rep}.pdf") as p:
        pg = p.pages[PAGES[rep]["page"] - 1]
        X0, Y0, X1, Y1 = PAGES[rep]["box"]
        ins = lambda q: X0 <= q["x0"] and q["x1"] <= X1 + 2 and Y0 <= q["top"] and q["bottom"] <= Y1
        words = [w for w in pg.extract_words() if ins(w)]
        shapes = [r for r in pg.rects + pg.curves if ins(r)]
        lines = [l for l in pg.lines if ins(l)]
        man = PAGES[rep].get("axis")                             # axis ends read off the drawn axis where its numbers are not text
        AX = [dict(a, perpt=a["max"] / (a["y0"] - a["ytop"])) for a in man] if man else sorted(axes(words), key=lambda a: a["x"])
        pal = PAGES[rep].get("colors", [])
        for i, a in enumerate(AX):
            right = a.get("xr") or (AX[i + 1]["x"] - 15 if i + 1 < len(AX) else X1)
            S = [r for r in shapes if a["x"] - 3 < r["x0"] and r["x1"] < right]
            bars = [r for r in S if r.get("fill") and 9 < r["x1"] - r["x0"] < 30 and r["bottom"] <= a["y0"] + 4 and r["top"] >= a["ytop"] - 30 and r["object_type"] == "rect"]
            legs = [r for r in S if r.get("fill") and r["top"] > a["y0"] + 6 and r["x1"] - r["x0"] > 3 and r["bottom"] - r["top"] < 9 and r["x1"] - r["x0"] < 25]
            cmap = {}
            for r in legs:
                yc = (r["top"] + r["bottom"]) / 2
                near = sorted([w for w in words if abs((w["top"] + w["bottom"]) / 2 - yc) < 4 and 0 < w["x0"] - r["x1"] < 14], key=lambda w: w["x0"])
                if near:
                    c = CN.get(re.split(r"[–\-/�]", near[0]["text"].lower())[0])
                    if c: cmap[json.dumps(r["non_stroking_color"])] = c
            base = max((r["bottom"] for r in bars), default=None)
            labs = sorted([w for w in words if re.match(r"Q\d|Later", w["text"]) and 0 < w["top"] - a["y0"] < 14 and a["x"] - 5 < w["x0"] < right], key=lambda w: w["x0"])
            pts = [(l["x0"], l["top"] if l["pts"][0][1] == l["top"] else l["pts"][0][1], l) for l in lines if a["x"] < l["x0"] < right and l["x1"] - l["x0"] > 12 and abs(l["x1"] - l["x0"]) < 45 and l["bottom"] <= a["y0"] + 4]
            curv = [r for r in S if not r.get("fill") and r.get("pts") and len(r["pts"]) >= 3 and r["x1"] - r["x0"] > 80]
            seq = []
            for l in labs:
                xc = (l["x0"] + l["x1"]) / 2
                blk = [r for r in bars if r["x0"] - 3 < xc < r["x1"] + 3]
                d, unk = {}, []
                for r in blk:
                    col = r["non_stroking_color"]
                    c = cmap.get(json.dumps(col)) or next((nm for q, nm in pal if isinstance(col, (list, tuple)) and len(col) == len(q) and max(abs(u - v) for u, v in zip(col, q)) < .02), None)
                    n = (r["bottom"] - r["top"]) * a["perpt"]
                    if c is None: unk.append((str(r["non_stroking_color"]), round(n)))
                    else: d[c] = d.get(c, 0) + n
                sold = None
                for r in curv:
                    for x, y in r["pts"]:
                        if abs(x - xc) < 5: sold = (base - y) * a["perpt"]
                for l2 in lines:
                    if l2["x1"] - l2["x0"] > 12:
                        for x, y in l2["pts"]:
                            if abs(x - xc) < 3 and not (abs(l2["pts"][0][1] - l2["pts"][1][1]) < .02 and l2["x1"] - l2["x0"] < 22) and l2["x1"] - l2["x0"] < 45 and a["x"] < l2["x0"] and y <= a["y0"] + 4:
                                sold = (base - y) * a["perpt"]
                top = min((r["top"] for r in blk), default=base)
                tl = [num(w["text"]) for w in words if re.fullmatch(r"\d{1,2},\d{3}|\d{1,3}", w["text"]) and abs((w["x0"] + w["x1"]) / 2 - xc) < 8 and w["bottom"] < a["y0"] + 4 and w["x1"] > a["x"] + 4]
                seq.append({"label": l["text"], "homes": {k: round(v, 1) for k, v in d.items()}, "sold": None if sold is None else round(sold, 1), "printed": tl, "unknown": unk})
            o[f"chart{i + 1}"] = {"max": a["max"], "legend": sorted(set(cmap.values())), "bars": seq}
    return o
if __name__ == "__main__":
    out = {}
    for rep in PAGES:
        try: out[rep] = read(rep)
        except Exception as e: print(rep, "ERR", repr(e)[:200]); continue
        for c, d in out[rep].items():
            b = d["bars"][0] if d["bars"] else None
            print(rep, c, d["max"], d["legend"], len(d["bars"]), b and (b["label"], b["homes"], "sum", round(sum(b["homes"].values())), "sold", b["sold"], "printed", b["printed"], b["unknown"]))
    json.dump(out, open(H / "data" / "charts.json", "w"), indent=1)
