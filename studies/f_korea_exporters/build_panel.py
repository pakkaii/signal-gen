"""Builds the monthly customs table and the company panel for the Korean exporters deep test.

Run: .venv/Scripts/python -I studies/f_korea_exporters/build_panel.py
Reads data/ (see get_data.py, get_skhynix.py, get_samyang.py), samyang_overseas.csv and apr_reported.csv
(both written by write_reported_quartr.py).
Writes customs_monthly.csv, skhynix_reported.csv, samsung_reported.csv, micron_reported.csv, panel.csv,
and panel_consumer.csv (Samyang and APR with the history read through Quartr; used by analyse_consumer.py).

Customs value by product, in dollars: UN Comtrade (Korea's own customs figures by HS code) for
2013-01 to 2025-12. Comtrade has not loaded 2026, so 2026 months are the Bank of Korea export value
index (built from the same customs records, by product) scaled to Comtrade dollars on the last
24 months both exist. Won = dollars x the month's average won/dollar rate.
"""
import csv
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import pdftext  # noqa: E402

PRODUCTS = {"noodles": ("190230", "xval_noodles"), "cosmetics": ("3304", "xval_cosmetics"),
            "semis": ("8542", "xval_semis"), "memory": ("854232", None), "cars": ("8703", "xval_cars")}
COMPANY = {"skhynix": ("SK hynix", "semis"), "samsung_mem": ("Samsung Electronics memory division", "semis"),
           "samyang": ("Samyang Foods", "noodles")}


# ------------------------------------------------------------------ monthly customs table
def ecos(name):
    f = DATA / "ecos" / f"{name}.json"
    if not f.exists():
        return pd.Series(dtype=float)
    rows = json.loads(f.read_text(encoding="utf-8"))
    s = pd.Series({r["TIME"]: float(r["DATA_VALUE"]) for r in rows if r["DATA_VALUE"] not in (None, "")})
    return s.sort_index()


def customs_monthly():
    rec = []
    for f in sorted((DATA / "comtrade").glob("*.json")):
        for r in json.loads(f.read_text(encoding="utf-8"))["data"]:
            rec.append((f.stem, r["cmdCode"], int(r["partnerCode"]), r["primaryValue"], r["netWgt"]))
    c = pd.DataFrame(rec, columns=["month", "hs", "partner", "usd", "kg"])
    months = [f"{y}{m:02d}" for y in range(2012, 2027) for m in range(1, 13) if f"{y}{m:02d}" <= "202610"]
    out = pd.DataFrame({"month": months}).set_index("month")
    out["fx"] = ecos("fx_krw_usd").reindex(out.index)
    checks = []
    for prod, (hs, idx) in PRODUCTS.items():
        g = c[c.hs == hs]
        w = g[g.partner == 0].set_index("month")
        out[f"{prod}_usd_comtrade"] = w.usd.reindex(out.index) / 1e6
        out[f"{prod}_kg"] = w.kg.reindex(out.index)
        cn = g[g.partner.isin([156, 344])].groupby("month").usd.sum()
        us = g[g.partner == 842].set_index("month").usd
        out[f"{prod}_china_share"] = (cn.reindex(out.index) / w.usd.reindex(out.index))
        out[f"{prod}_us_share"] = (us.reindex(out.index) / w.usd.reindex(out.index))
        if idx:
            ix = ecos(idx).reindex(out.index)
            out[f"{prod}_index"] = ix
            both = out[[f"{prod}_usd_comtrade", f"{prod}_index"]].dropna()
            k = (both.iloc[-24:, 0] / both.iloc[-24:, 1]).median()
            est = ix * k
            # agreement of the two sources: year-on-year growth by month
            ya = np.log(both.iloc[:, 0]).diff(12)
            yb = np.log(both.iloc[:, 1]).diff(12)
            checks.append({"product": prod, "hs": hs, "months_both": len(both),
                           "corr_yoy": round(float(ya.corr(yb)), 3),
                           "median_abs_gap_yoy_pts": round(float((np.exp(ya) - np.exp(yb)).abs().median() * 100), 2),
                           "scale_usd_m_per_index_point": round(float(k), 3)})
            out[f"{prod}_usd"] = out[f"{prod}_usd_comtrade"].where(out[f"{prod}_usd_comtrade"].notna(), est)
            out[f"{prod}_src"] = np.where(out[f"{prod}_usd_comtrade"].notna(), "comtrade", np.where(est.notna(), "bok_index", ""))
        else:
            out[f"{prod}_usd"] = out[f"{prod}_usd_comtrade"]
        out[f"{prod}_krw_bn"] = out[f"{prod}_usd"] * out.fx / 1000.0          # $m x won / 1000 = won bn
    for nm in ("xvol_semis", "xvol_noodles", "xvol_cosmetics", "xpx_dram", "xpx_flash", "xpx_noodles", "xpx_cosmetics"):
        out[nm] = ecos(nm).reindex(out.index)
    out.reset_index().to_csv(HERE / "customs_monthly.csv", index=False)
    pd.DataFrame(checks).to_csv(HERE / "source_checks.csv", index=False)
    print("Comtrade against the Bank of Korea index (same customs records, two routes):")
    print(pd.DataFrame(checks).to_string(index=False))
    return out


# ------------------------------------------------------------------ SK hynix (from its releases)
SKH_FIX = {(2018, 4): 9940.0}   # "fourth quarter revenue fell by 13% ... to 9.94 trillion won" (wording the pattern misses)


def skhynix():
    rows = json.loads((DATA / "skhynix_parsed_review.json").read_text(encoding="utf-8"))
    out = []
    for r in rows:
        y, q = r["year"], r["q"]
        if y < 2012:
            continue
        c = r["cands"]
        if (y, q) in SKH_FIX:
            v = SKH_FIX[(y, q)]
        elif not c:
            continue
        elif q == 4:
            small = [x for x in c if x < 0.6 * max(c)] if len(c) > 1 else c
            v = small[0] if small else c[0]
        else:
            v = c[0]
        out.append({"period_end": pd.Period(f"{y}Q{q}").end_time.strftime("%Y-%m-%d"), "value_krw_bn": v,
                    "release_date": r["release_date"], "source_url": r["link"], "note": "revenue as stated in the results release"})
    df = pd.DataFrame(out).drop_duplicates("period_end").sort_values("period_end")
    df.to_csv(HERE / "skhynix_reported.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    return df


# ------------------------------------------------------------------ Samsung memory division (from slides)
NUM = r"\(?-?\d{1,3}\.\d{1,2}\)?"


def samsung():
    rows = []
    for f in sorted((DATA / "samsung").glob("20??_?Q_conference_eng*.pdf")):
        m = re.match(r"(\d{4})_(\d)Q", f.name)
        y, q = int(m.group(1)), int(m.group(2))
        if (y, q) < (2019, 3):
            continue                       # older slides use fonts this reader cannot decode
        raw = f.read_bytes()
        cd = re.findall(rb"/CreationDate\s*\(D:(\d{8})", raw)
        created = cd[0].decode() if cd else ""
        flat = re.sub(r"\s+", " ", re.sub(r"\s*\|\s*", " ", " || ".join(pdftext.extract(f))))
        mm = re.search(r"Memory\s+(" + NUM + r")\s+(" + NUM + r")\s+(" + NUM + r")", flat)
        t = tuple(float(x.strip("()")) for x in mm.groups()) if mm else None
        if t:
            if (y, q) == (2019, 3):
                cur, yoy, prev = t
            elif (y, q) <= (2024, 1):
                cur, prev, yoy = t
            else:
                yoy, prev, cur = t
        else:
            cur = prev = yoy = np.nan
        rows.append({"y": y, "q": q, "cur": cur, "prev": prev, "yoy": yoy, "created": created, "file": f.name})
    d = pd.DataFrame(rows)
    d["p"] = [pd.Period(f"{y}Q{q}") for y, q in zip(d.y, d.q)]
    d = d.set_index("p")
    level, src = {}, {}
    for p, r in d.iterrows():                      # as first shown; later slides fill the gaps
        for per, v, how in ((p, r.cur, "own slides"), (p - 1, r.prev, "next quarter's slides"), (p - 4, r.yoy, "slides a year later")):
            if pd.notna(v) and per not in level:
                level[per], src[per] = v, how
    bad = [(str(p), r.cur, level.get(p)) for p, r in d.iterrows() if pd.notna(r.cur) and abs(level[p] - r.cur) > 0.06]
    for p, r in d.iterrows():                      # consistency of the column order across decks
        if pd.notna(r.prev) and (p - 1) in d.index and pd.notna(d.loc[p - 1, "cur"]) and abs(d.loc[p - 1, "cur"] - r.prev) > 0.3:
            bad.append((str(p), "prev", r.prev, d.loc[p - 1, "cur"]))
    if bad:
        print("Samsung: columns that do not agree across decks (restatements or a misread):", bad)
    out = []
    for p in sorted(level):
        if p not in d.index:               # quarters before the first readable deck: taken from later decks
            if p < pd.Period("2019Q1"):
                continue
            out.append({"period_end": p.end_time.strftime("%Y-%m-%d"), "value_krw_bn": level[p] * 1000,
                        "year_ago_krw_bn": level[p - 4] * 1000 if (p - 4) in level else np.nan,
                        "release_date": (p.end_time.normalize() + pd.Timedelta(days=30)).strftime("%Y-%m-%d"),
                        "source_url": "https://www.samsung.com/global/ir/financial-information/earnings-release/",
                        "note": f"Memory sales, KRW trillion as printed in {src[p]}; release date assumed (quarter end + 30 days)"})
            continue
        r = d.loc[p]
        if r.created:
            rel = (pd.Timestamp(r.created) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            note = "release date = slide file creation date + 1 day"
        else:
            rel = (p.end_time.normalize() + pd.Timedelta(days=29)).strftime("%Y-%m-%d")
            note = "release date assumed (quarter end + 29 days)"
        ya = r.yoy if pd.notna(r.yoy) else level.get(p - 4, np.nan)
        out.append({"period_end": p.end_time.strftime("%Y-%m-%d"), "value_krw_bn": level[p] * 1000, "year_ago_krw_bn": ya * 1000 if pd.notna(ya) else np.nan,
                    "release_date": rel,
                    "source_url": "https://images.samsung.com/is/content/samsung/assets/global/ir/docs/" + r.file,
                    "note": f"Memory sales, KRW trillion as printed; value from {src[p]}; {note}"})
    df = pd.DataFrame(out)
    df.to_csv(HERE / "samsung_reported.csv", index=False)
    return df


# ------------------------------------------------------------------ Micron (peer input only)
def micron():
    ent = []
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
        f = DATA / f"micron_{tag}.json"
        if f.exists():
            ent += json.loads(f.read_text(encoding="utf-8"))["units"]["USD"]
    d = pd.DataFrame(ent)
    d["start"], d["end"], d["filed"] = pd.to_datetime(d.start), pd.to_datetime(d.end), pd.to_datetime(d.filed)
    d["days"] = (d.end - d.start).dt.days
    q = d[(d.days > 80) & (d.days < 100)].sort_values("filed").drop_duplicates("end", keep="first")
    fy = d[(d.days > 350) & (d.days < 380)].sort_values("filed").drop_duplicates("end", keep="first")
    rows = {r.end: (r.val, r.filed) for r in q.itertuples()}
    for r in fy.itertuples():                      # fourth fiscal quarter = year minus the three quarters before it
        if r.end in rows:
            continue
        prior = [rows[e][0] for e in rows if r.start <= e < r.end - pd.Timedelta(days=30)]
        if len(prior) == 3:
            rows[r.end] = (r.val - sum(prior), r.filed)
    m = pd.DataFrame([{"end": e, "revenue_usd_m": v / 1e6, "filed": f} for e, (v, f) in sorted(rows.items())])
    m.to_csv(HERE / "micron_reported.csv", index=False)
    return m


# ------------------------------------------------------------------ Samyang Foods and APR (figures read through Quartr)
CONSUMER = {"samyang": ("Samyang Foods", "noodles", "samyang_overseas.csv"), "apr": ("APR Corp", "cosmetics", "apr_reported.csv")}


def consumer(cm, qk):
    """panel_consumer.csv: overseas sales by quarter against Korea's exports of the product, in won."""
    rows = []
    for co, (name, prod, fn) in CONSUMER.items():
        d = pd.read_csv(HERE / fn)
        d = pd.DataFrame({"company": co, "name": name, "product": prod, "period_end": pd.to_datetime(d.period_end),
                          "value_krw_bn": d.reported_value / 1000.0, "total_sales_krw_bn": d.total_sales / 1000.0,
                          "release_date": d.release_date, "release_estimated": d.release_estimated,
                          "source_url": d.source_url, "note": d.note}).sort_values("period_end").reset_index(drop=True)
        d["q"] = d.period_end.dt.to_period("Q").astype(str)
        d["year_ago_krw_bn"] = d.period_end.map(dict(zip(d.period_end + pd.offsets.QuarterEnd(4), d.value_krw_bn)))
        d["growth"] = (d.value_krw_bn / d.year_ago_krw_bn - 1) * 100
        d["overseas_share_of_sales"] = d.value_krw_bn / d.total_sales_krw_bn
        d["customs_krw_bn"] = d.q.map(qk[prod])
        d["ratio"] = d.value_krw_bn / d.customs_krw_bn
        d["days_to_release"] = (pd.to_datetime(d.release_date) - d.period_end).dt.days
        rows.append(d)
    out = pd.concat(rows, ignore_index=True)
    cols = ["company", "name", "product", "period_end", "value_krw_bn", "total_sales_krw_bn", "overseas_share_of_sales", "year_ago_krw_bn",
            "growth", "release_date", "release_estimated", "days_to_release", "customs_krw_bn", "ratio", "source_url", "note"]
    out[cols].to_csv(HERE / "panel_consumer.csv", index=False)
    print("\nConsumer panel (Samyang, APR):")
    print(out.groupby("company").agg(first=("period_end", "min"), last=("period_end", "max"), quarters=("value_krw_bn", "count"),
                                     with_growth=("growth", "count"), ratio_first=("ratio", "first"), ratio_last=("ratio", "last")).to_string())


# ------------------------------------------------------------------ panel
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cm = customs_monthly()
    cm["q"] = [str(pd.Period(m[:4] + "-" + m[4:], "M").asfreq("Q")) for m in cm.index]
    full = cm.groupby("q").size() == 3
    qk = {p: cm.groupby("q")[f"{p}_krw_bn"].sum(min_count=3).where(full) for p in PRODUCTS}
    qu = {p: cm.groupby("q")[f"{p}_usd"].sum(min_count=3).where(full) for p in PRODUCTS}

    sk = skhynix()
    sk["company"], sk["year_ago_krw_bn"] = "skhynix", np.nan
    ss = samsung()
    ss["company"] = "samsung_mem"
    # Samyang in this pooled panel stays exactly as in the first test (12 quarters from the company-site decks,
    # kept in the first_test_* columns), so nothing changes for the chip makers. The longer history read
    # through Quartr goes to panel_consumer.csv (see consumer() below).
    sy = pd.read_csv(HERE / "samyang_overseas.csv")
    sy = sy[sy.first_test_value_krw_100m.notna()].reset_index(drop=True)
    sy = pd.DataFrame({"company": "samyang", "period_end": sy.period_end, "value_krw_bn": sy.first_test_value_krw_100m / 10.0,
                       "year_ago_krw_bn": np.nan, "release_date": sy.first_test_deck_posted, "source_url": sy.first_test_source_url,
                       "note": sy.first_test_note})
    # Samyang: the overseas figure is in the news on the day of the preliminary results (about 45 days after
    # quarter end); the deck is posted later. Release = the earlier of deck date and quarter end + 45 days.
    pe = pd.to_datetime(sy.period_end)
    assumed = pe + pd.Timedelta(days=45)
    rd = pd.to_datetime(sy.release_date)
    sy["note"] = np.where(rd > assumed, sy.note + "; release date assumed = quarter end + 45 days (deck posted " + sy.release_date + ")", sy.note)
    sy["release_date"] = np.minimum(rd, assumed).dt.strftime("%Y-%m-%d")

    p = pd.concat([sk, ss, sy], ignore_index=True)
    p["period_end"] = pd.to_datetime(p.period_end)
    p = p.sort_values(["company", "period_end"]).reset_index(drop=True)
    p["q"] = p.period_end.dt.to_period("Q").astype(str)
    p["name"] = p.company.map(lambda c: COMPANY[c][0])
    p["product"] = p.company.map(lambda c: COMPANY[c][1])
    lag4 = p.merge(p[["company", "period_end", "value_krw_bn"]].assign(period_end=lambda d: d.period_end + pd.offsets.QuarterEnd(4)),
                   on=["company", "period_end"], how="left", suffixes=("", "_lag4")).value_krw_bn_lag4
    p["year_ago_krw_bn"] = p.year_ago_krw_bn.where(p.year_ago_krw_bn.notna(), lag4.values)
    p["growth"] = (p.value_krw_bn / p.year_ago_krw_bn - 1) * 100
    p["customs_krw_bn"] = [qk[pr].get(q, np.nan) for pr, q in zip(p["product"], p.q)]
    p["customs_usd_m"] = [qu[pr].get(q, np.nan) for pr, q in zip(p["product"], p.q)]
    p["ratio"] = p.value_krw_bn / p.customs_krw_bn
    p["days_to_release"] = (pd.to_datetime(p.release_date) - p.period_end).dt.days
    p["scope"] = ""
    sc = pd.read_csv(HERE / "scope_changes.csv")
    for r in sc.itertuples():
        m = (p.company == r.company) & (p.period_end >= r.first_period) & (p.period_end <= r.last_period)
        p.loc[m, "scope"] = r.treatment
    cols = ["company", "name", "product", "period_end", "value_krw_bn", "year_ago_krw_bn", "growth", "release_date", "days_to_release",
            "customs_krw_bn", "customs_usd_m", "ratio", "scope", "source_url", "note"]
    p[cols].to_csv(HERE / "panel.csv", index=False)
    micron()
    consumer(cm, qk)
    print("\nPanel:", len(p), "company-quarters")
    print(p.groupby("company").agg(first=("period_end", "min"), last=("period_end", "max"), n=("growth", "count"),
                                   days_to_release=("days_to_release", "median"), ratio_med=("ratio", "median")).to_string())


if __name__ == "__main__":
    main()
