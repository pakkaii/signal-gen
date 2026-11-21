"""Build reported.csv (single-quarter orders) and helper files from Okuma's releases on TDnet (JPX copies).

Each earnings release (決算短信) has a table 「①受注状況」 with the fiscal-year-to-date orders (受注高)
for this year and the same period a year earlier. The line 合計 reads:
    prior-year orders, prior-year backlog, this-year orders, this-year backlog   (million yen)
Single quarters are derived from the year-to-date figures: Q1 = 3 months, Q2 = 6 months minus 3 months, etc.
The prior-year columns give the same-quarter-a-year-earlier figure on the same basis.

The reference sheets (決算発表（参考資料）, at the half-year and full-year releases only) split orders by
destination: 日本 (Japan) and 米州, 欧州, アジア・パシフィック (overseas). These are year-to-date halves.

The order forecasts (受注予想 / 受注高 通期予想) in reference sheets and forecast-revision notices are
collected into data/okuma_order_guidance.csv for the earlier-disclosure check.
"""
import os, re, sys, json, csv, subprocess

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
OK = os.path.join(HERE, "data", "okuma")
EXE = r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
ZEN = str.maketrans("０１２３４５６７８９", "0123456789")


def text(name, mode="-raw"):
    pdf = os.path.join(OK, name)
    out = pdf[:-4] + (".raw.txt" if mode == "-raw" else ".layout.txt")
    if not os.path.exists(out):
        subprocess.run([EXE, mode, "-enc", "UTF-8", pdf, out], check=True)
    return open(out, encoding="utf-8", errors="replace").read().translate(ZEN)


def n(s):
    s = s.replace(",", "").replace("△", "-").replace(" ", "")
    return int(s)


disc = json.load(open(os.path.join(OK, "jpx_disclosures.json"), encoding="utf-8"))
recs = []
guid = []
for d in disc:
    t = d["title"].translate(ZEN)
    if re.match(r"[A-Za-z(（]", t):
        continue
    fn = d["url"].rsplit("/", 1)[1]
    if not os.path.exists(os.path.join(OK, fn)):
        continue
    # fiscal year: "2026年３月期" or "平成30年３月期" (Heisei 30 = 2018)
    m = re.search(r"(\d{4})年\s*3月期", t)
    if m:
        fy = int(m.group(1))
    else:
        m = re.search(r"平成(\d+)年\s*3月期", t)
        fy = 1988 + int(m.group(1)) if m else None
    if "決算短信" in t:
        q = 4
        mq = re.search(r"第\s*(\d)\s*四半期", t)
        if mq:
            q = int(mq.group(1))
        raw = text(fn)
        sec = raw[raw.find("受注状況", raw.find("受注及び販売の状況") + 10):]
        sec = sec[: sec.find("販売実績")]
        mm = re.search(r"合計\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)", sec)
        if not mm:
            print("NO ORDERS TABLE", d["date"], t)
            continue
        recs.append({"fy": fy, "q": q, "release_date": d["date"], "url": d["url"],
                     "prior_ytd": n(mm.group(1)), "ytd": n(mm.group(3)), "title": t})
    # order guidance in reference sheets and revision notices
    if "参考資料" in t or "修正" in t or "差異" in t:
        lay = text(fn, "-layout")
        raw = text(fn)
        if "参考資料" in t:
            # table "受注高・受注残高 実績及び予想": header names the columns, line 受 注 高 has the values
            blk = lay[lay.find("受注高・受注残高"):]
            hdr = re.search(r"\n(.*通期.*)\n", blk[:800])
            line = re.search(r"受\s*注\s*高\s+([\d,\s]+)\n", blk)
            hdr2 = re.findall(r"(\d{4}年3月期|平成\d+年3月期)", blk[:600])
            kinds = re.findall(r"(通期実績|通期予想|2四半期実績|2四半期予想|下期予想|上期実績)", blk[:900])
            vals = [n(x) for x in re.findall(r"[\d,]{3,}", line.group(1))] if line else []
            # region table
            reg = {}
            rblk = lay[lay.find("地域別受注高"):]
            for key, lab in (("japan", r"日\s*本"), ("americas", r"米\s*州"), ("europe", r"欧\s*州"),
                             ("asia", r"アジア・パシフィック"), ("total", r"合\s*計")):
                mr = re.search(lab + r"\s+([\d,\s]+)\n", rblk)
                if mr:
                    reg[key] = [n(x) for x in re.findall(r"[\d,]{3,}", mr.group(1))]
            guid.append({"date": d["date"], "fy": fy, "doc": "reference sheet", "title": t, "url": d["url"],
                         "columns": list(zip(hdr2, kinds)), "orders_row": vals, "regions": reg})
        else:
            for mg in re.finditer(r"受注(?:予想|高予想|見通し)[^。]{0,40}?([\d,]{5,})\s*百万円(?:から([\d,]{5,})\s*百万円)?", raw.replace("\n", "")):
                guid.append({"date": d["date"], "fy": fy, "doc": "notice", "title": t, "url": d["url"],
                             "text": mg.group(0)})

recs.sort(key=lambda r: (r["fy"], r["q"]))
json.dump(guid, open(os.path.join(HERE, "data", "okuma_guidance_raw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# single quarters
by = {(r["fy"], r["q"]): r for r in recs}
out = []
for r in recs:
    fy, q = r["fy"], r["q"]
    if q == 1:
        cur, pri, note = r["ytd"], r["prior_ytd"], "3-month year-to-date figure"
    else:
        p = by.get((fy, q - 1))
        if not p:
            print("missing previous release for", fy, q)
            continue
        cur = r["ytd"] - p["ytd"]
        pri = r["prior_ytd"] - p["prior_ytd"]
        note = f"derived: {3*q}-month minus {3*(q-1)}-month year-to-date"
    end_month = {1: 6, 2: 9, 3: 12, 4: 3}[q]
    end_year = fy - 1 if q in (1, 2, 3) else fy
    pe = f"{end_year}-{end_month:02d}-{30 if end_month in (6, 9) else 31}"
    out.append({"period_end": pe, "reported_value": cur, "release_date": r["release_date"], "source_url": r["url"],
                "note": f"FY to Mar {fy} Q{q}; million yen; {note}; same quarter a year earlier = {pri}",
                "fy": fy, "q": q, "prior_year_value": pri, "ytd": r["ytd"], "prior_ytd": r["prior_ytd"]})

with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["period_end", "reported_value", "release_date", "source_url", "note"])
    for o in out:
        w.writerow([o[k] for k in ("period_end", "reported_value", "release_date", "source_url", "note")])
with open(os.path.join(HERE, "data", "okuma_quarters.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

# check: prior-year column of each release against the value first reported a year earlier
diffs = []
for o in out:
    a = by.get((o["fy"] - 1, o["q"]))
    if a:
        diffs.append(o["prior_ytd"] - a["ytd"])
print(len(out), "quarters", out[0]["period_end"], "to", out[-1]["period_end"])
print("prior-year YTD restated vs first reported (million yen), nonzero:", [d for d in diffs if d])
for g in guid:
    print(g["date"], g["doc"], g.get("columns") or "", g.get("orders_row") or g.get("text"))

# ---------- halves with the destination split, and the full-year order forecasts ----------
# Reference-sheet columns (from Oct 2017; earlier sheets have no region table):
#   half-year sheet (Oct/Nov, fiscal year y): FY y-5..y-1 actual, FY y forecast, H1 of y-1, H1 of y
#   full-year sheet (Apr/May, fiscal year y): FY y-4..y actual, FY y+1 forecast, H1 of y-1, H1 of y
#   exception 28 Apr 2020: FY 2016..2020 actual, H1 2019, H1 2020, H1 2021 forecast (no full-year forecast)
fyv, h1v, fc = {}, {}, []
for g in sorted([g for g in guid if g["doc"] == "reference sheet" and len(g["regions"].get("japan", [])) == 8],
                key=lambda g: g["date"]):
    y, R = g["fy"], g["regions"]
    half_sheet = g["date"][5:7] in ("10", "11")
    reg = {k: R[k] for k in ("japan", "americas", "europe", "asia", "total")}
    if g["date"] == "2020-04-28":
        fys, h1s, fcy = list(range(y - 4, y + 1)), [y - 1, y], None
    elif half_sheet:
        fys, h1s, fcy = list(range(y - 5, y)), [y - 1, y], y
    else:
        fys, h1s, fcy = list(range(y - 4, y + 1)), [y - 1, y], y + 1
    for i, f_ in enumerate(fys):
        fyv.setdefault(f_, ({k: reg[k][i] for k in reg}, g["date"], g["url"]))
    for j, h_ in enumerate(h1s):
        h1v.setdefault(h_, ({k: reg[k][6 + j] for k in reg}, g["date"], g["url"]))
    if fcy:
        fc.append({"made_on": g["date"], "forecast_fy": fcy, "orders_forecast": reg["total"][5],
                   "japan_forecast": reg["japan"][5], "kind": "half-year sheet" if half_sheet else "full-year sheet",
                   "url": g["url"]})
halves = []
for f_ in sorted(set(fyv) | set(h1v)):
    if f_ in h1v:
        v, dt, u = h1v[f_]
        halves.append({"fy": f_, "half": 1, "japan": v["japan"], "overseas": v["total"] - v["japan"],
                       "total": v["total"], "first_published": dt, "url": u})
        if f_ in fyv:
            w_, dt2, u2 = fyv[f_]
            halves.append({"fy": f_, "half": 2, "japan": w_["japan"] - v["japan"],
                           "overseas": (w_["total"] - w_["japan"]) - (v["total"] - v["japan"]),
                           "total": w_["total"] - v["total"], "first_published": dt2, "url": u2})
with open(os.path.join(HERE, "data", "okuma_halves.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(halves[0].keys()))
    w.writeheader()
    w.writerows(halves)
with open(os.path.join(HERE, "data", "okuma_order_forecasts.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(fc[0].keys()))
    w.writeheader()
    w.writerows(fc)
# check halves against the quarterly figures
qv = {(o["fy"], o["q"]): o["reported_value"] for o in out}
for h in halves:
    a, b = (1, 2) if h["half"] == 1 else (3, 4)
    if (h["fy"], a) in qv and (h["fy"], b) in qv and qv[(h["fy"], a)] + qv[(h["fy"], b)] != h["total"]:
        print("half/quarter mismatch", h["fy"], h["half"], h["total"], qv[(h["fy"], a)] + qv[(h["fy"], b)])
print(len(halves), "halves with Japan/overseas split;", len(fc), "full-year order forecasts")
