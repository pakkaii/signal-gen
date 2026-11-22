"""Builds reported.csv, monthly.csv, timing.csv and features.csv for the Cheniere deep test from the files in data/.

  .venv/Scripts/python -I studies/c_cheniere/build.py

reported.csv   Cheniere's own "LNG exported" table from each earnings release on SEC EDGAR: cargoes and TBtu.
monthly.csv    Official cargo list (US Department of Energy) for Sabine Pass + Corpus Christi by month, the date each
               month became public, the EIA monthly figure for the same two terminals, and PortWatch tanker calls.
features.csv   One row per quarter and per "days before the release" (0, 3, 14, 30, 60): what was public, and every
               no-fit forecast of the quarter's TBtu and cargo count. Nothing here looks at the future: each row uses
               only months and days public before its as-of date.

Publication rules (measured on 22 Nov 2026, see deep_results.md):
  DOE month M   to Aug 2023: the date printed on the DOE page (15th of the third month after, 75-77 days);
                before April 2021 no dates survive, so the same rule is assumed.
                from Sep 2023: the printed date where it is a first posting; otherwise the 25th of the second month after.
  PortWatch     day D is public 11 days later (newest record on the test day was 9 days old; refreshed weekly).
"""
import csv
import html
import json
import pathlib
import re
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
TERMINALS = {"Sabine Pass, LA": "spl", "Corpus Christi, TX": "ccl"}
PW_LAG = 11
HS = [0, 3, 14, 30, 60]
QE = pd.offsets.QuarterEnd


# ---------------------------------------------------------------- reported figures
def reported():
    idx = json.loads((DATA / "sec_index.json").read_text())
    rows = {}
    num = r"\(?([\d,]+)\)?"
    for r in idx:
        if "ex99" not in r["doc"].lower():
            continue
        b = (DATA / "sec" / r["file"]).read_text(encoding="utf-8", errors="replace")
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b)).replace("\xa0", " "))
        pe = re.search(r"ended ((?:March|June|September|December) \d+), ?(\d{4})", t)
        c = re.search(r"Number of cargoes %s %s" % (num, num), t)
        v = re.search(r"(?:Volumes \(TBtu\)|Number of cargoes [\d ,]+ TBtu) %s %s" % (num, num), t)
        if not (pe and c and v):
            continue
        end = pd.Timestamp(pe.group(1) + " " + pe.group(2))
        d = re.search(r"BUSINESS WIRE\)--\s*([A-Z][a-z]{2,8})\.? (\d{1,2}), (\d{4})", t)
        rel = pd.Timestamp(r["filing_date"])
        if d:
            try:
                rd = pd.Timestamp(f"{d.group(1)[:3]} {d.group(2)} {d.group(3)}")
                rel = min(rel, rd) if abs((rd - rel).days) < 5 else rel
            except ValueError:
                pass
        f = lambda s: int(s.replace(",", ""))
        rows[end] = {"period_end": end, "reported_value": f(v.group(1)), "cargoes": f(c.group(1)), "release_date": rel,
                     "source_url": r["url"], "note": "LNG exported, volumes (TBtu) and number of cargoes, current-quarter column"}
        prev = end - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0)
        if prev not in rows:
            rows[prev] = {"period_end": prev, "reported_value": f(v.group(2)), "cargoes": f(c.group(2)), "release_date": pd.NaT,
                          "source_url": r["url"], "note": "year-ago column of the release one year later; used only as a base for growth"}
    R = pd.DataFrame(sorted(rows.values(), key=lambda x: x["period_end"]))
    with open(HERE / "reported.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["period_end", "reported_value", "cargoes", "release_date", "source_url", "note"])
        for _, x in R.iterrows():
            w.writerow([x.period_end.date(), x.reported_value, x.cargoes, "" if pd.isna(x.release_date) else x.release_date.date(), x.source_url, x.note])
    return R.set_index("period_end")


# ---------------------------------------------------------------- official cargo list and its publication dates
def bday(d):
    while d.weekday() >= 5:
        d += pd.Timedelta(days=1)
    return d


def rule_date(m):
    """m: month-end Timestamp of the data month."""
    if m <= pd.Timestamp("2023-08-31"):
        return bday((m + pd.offsets.MonthBegin(3)) + pd.Timedelta(days=14))      # 15th of the third month after
    return bday((m + pd.offsets.MonthBegin(2)) + pd.Timedelta(days=24))          # 25th of the second month after


def doe_pub_dates(months):
    P = pd.read_csv(HERE / "doe_publication_dates.csv", dtype=str).dropna(subset=["data_month"])
    pdf = pd.read_csv(HERE / "doe_pdf_dates.csv", dtype=str) if (HERE / "doe_pdf_dates.csv").exists() else pd.DataFrame(columns=["data_month", "pdf_created"])
    out = []
    for m in months:
        key, r = m.strftime("%Y-%m"), rule_date(m)
        cand = []
        for _, x in P[P.data_month == key].iterrows():
            if x.upload_folder == x.printed_date[:7]:                     # the folder month matches: a posting, not a later re-upload
                cand.append(pd.Timestamp(x.printed_date))
        for _, x in pdf[pdf.data_month == key].iterrows():               # new-style PDFs carry their own creation date
            if isinstance(x.pdf_created, str) and m > pd.Timestamp("2023-08-31") and pd.Timestamp(x.pdf_created) >= m + pd.Timedelta(days=40):
                cand.append(pd.Timestamp(x.pdf_created))
        cand = [c for c in cand if c <= r + pd.Timedelta(days=10)]
        out.append({"month": m, "doe_public": min(cand) if cand else r, "doe_public_estimated": not cand})
    return pd.DataFrame(out).set_index("month")


def doe_cargoes():
    df = pd.read_excel(DATA / "doe_lng_details_latest.xlsx", sheet_name="By Vessel and ISO Container")
    df.columns = ["date", "company", "docket", "term", "activity", "gas", "supplier", "mode", "tanker", "point", "country", "mmcf", "contig"]
    c = df[df.point.isin(TERMINALS) & (df["mode"] == "Vessel")].copy()
    c["date"] = pd.to_datetime(c.date)
    c["term"] = c.point.map(TERMINALS)
    c["key"] = c.date.dt.strftime("%Y%m%d") + "|" + c.tanker.astype(str).str.upper().str.strip() + "|" + c.term
    cg = c.groupby("key").agg(date=("date", "first"), term=("term", "first"), mmcf=("mmcf", "sum")).reset_index()   # one row per cargo
    cg["month"] = cg.date + pd.offsets.MonthEnd(0)
    M = cg.groupby("month").agg(doe_cargoes=("key", "size"), doe_mmcf=("mmcf", "sum"))
    for t in ("spl", "ccl"):
        M[f"doe_mmcf_{t}"] = cg[cg.term == t].groupby("month").mmcf.sum()
        M[f"doe_cargoes_{t}"] = cg[cg.term == t].groupby("month").size()
    return M.fillna(0), cg


def eia_monthly():
    df = pd.read_excel(DATA / "eia_poe2_exports_lng.xls", sheet_name="Data 2", header=None)
    ids = df.iloc[1].astype(str)
    d = pd.to_datetime(df.iloc[3:, 0]) + pd.offsets.MonthEnd(0)
    out = pd.DataFrame(index=d)
    for sid, nm in (("NGM_EPG0_ENG_YSPL-Z00_MMCF", "eia_mmcf_spl"), ("NGM_EPG0_ENG_YCRP-Z00_MMCF", "eia_mmcf_ccl")):
        out[nm] = pd.to_numeric(df.loc[3:, ids[ids == sid].index[0]], errors="coerce").values
    out["eia_mmcf"] = out.eia_mmcf_spl.fillna(0) + out.eia_mmcf_ccl.fillna(0)
    return out[out.index >= "2016-01-31"]


def portwatch():
    fr = []
    for pid, nm in (("port2388", "sabine"), ("port264", "corpus"), ("port932", "aransas")):
        f = pd.DataFrame(json.loads((DATA / "portwatch" / f"{pid}.json").read_text()))
        f["date"] = pd.to_datetime(f.date)
        f = f.set_index("date")[["portcalls_tanker", "export_tanker"]].rename(columns={"portcalls_tanker": f"pw_calls_{nm}", "export_tanker": f"pw_tonnes_{nm}"})
        fr.append(f)
    P = pd.concat(fr, axis=1).sort_index()
    P["pw_calls"] = P.pw_calls_sabine + P.pw_calls_corpus            # the signal named in the design
    P["pw_tonnes"] = P.pw_tonnes_sabine + P.pw_tonnes_corpus
    return P


# ---------------------------------------------------------------- features
def main():
    R = reported()
    M, cargo = doe_cargoes()
    months = pd.date_range("2016-01-31", M.index.max(), freq="M") if False else pd.date_range("2016-01-31", M.index.max(), freq=pd.offsets.MonthEnd())
    M = M.reindex(months).fillna(0)
    M = M.join(doe_pub_dates(months)).join(eia_monthly())
    P = portwatch()
    pm = P.resample(pd.offsets.MonthEnd()).sum()
    M = M.join(pm[["pw_calls", "pw_calls_sabine", "pw_calls_corpus", "pw_calls_aransas", "pw_tonnes", "pw_tonnes_sabine", "pw_tonnes_corpus"]])
    M["doe_lag_days"] = (M.doe_public - M.index).dt.days
    M.index.name = "month"
    M.round(2).to_csv(HERE / "monthly.csv")
    pw_last = P.index.max()
    doe_last = M.index.max()

    Rq = R[R.release_date.notna()]
    feats = []
    sig = {"tbtu": ("reported_value", "doe_mmcf", "pw_calls"), "cargoes": ("cargoes", "doe_cargoes", "pw_calls")}
    ndays = lambda idx: int(sum(i.day for i in idx))

    def full_q(q, col):
        ms = pd.date_range(q - pd.offsets.MonthEnd(2), q, freq=pd.offsets.MonthEnd())
        return M.loc[ms, col].sum() if ms[-1] <= doe_last else np.nan

    def q_public(q, asof):
        """Is the whole quarter q of the official list public before asof?"""
        return q in M.index and M.doe_public[q] < asof

    for q, x in Rq.iterrows():
        qs = q - pd.offsets.MonthEnd(3) + pd.Timedelta(days=1)
        qdays = (q - qs).days + 1
        qm = pd.date_range(q - pd.offsets.MonthEnd(2), q, freq=pd.offsets.MonthEnd())
        for h in HS:
            asof = x.release_date - pd.Timedelta(days=h)
            pub = [m for m in qm if m in M.index and M.doe_public[m] < asof]
            row = {"period_end": q.date(), "h": h, "release_date": x.release_date.date(), "asof": asof.date(),
                   "doe_months_public": len(pub), "doe_last_month_public": M.doe_public[pub[-1]].date() if pub else "",
                   "doe_dates_estimated": bool(M.doe_public_estimated[[m for m in qm if m in M.index]].any())}
            # PortWatch days public: through asof - lag (exclusive), capped at quarter end
            pw_to = min(q, asof - pd.Timedelta(days=PW_LAG + 1), pw_last)
            pw_ok = q >= pd.Timestamp("2019-03-31") and pw_to >= qs
            row["pw_days_public"] = (pw_to - qs).days + 1 if pw_ok else 0
            row["pw_last_day_public"] = pw_to.date() if pw_ok else ""
            for tgt, (rc, sc, pc) in sig.items():
                X = R[rc]
                ya = X.get(q - QE(4), np.nan)
                row[f"{tgt}"] = x[rc]
                row[f"{tgt}_year_ago"] = ya
                row[f"{tgt}_last_q"] = X.get(q - QE(1), np.nan)
                row[f"{tgt}_last_q_year_ago"] = X.get(q - QE(5), np.nan)
                row[f"{tgt}_signal_full"] = full_q(q, sc)                               # hindsight: for the ratio table only
                row[f"{tgt}_pw_full"] = P.loc[qs:q, pc].sum() if q >= pd.Timestamp("2019-03-31") and q <= pw_last else np.nan
                # ratios from earlier quarters whose figure is released and whose official months are all public
                ratios = []
                for k in range(1, 9):
                    p = q - QE(k)
                    if p in Rq.index and Rq.release_date[p] < asof and q_public(p, asof) and full_q(p, sc) > 0:
                        ratios.append(R.loc[p, rc] / full_q(p, sc))
                r1 = ratios[0] if ratios else np.nan
                r4 = float(np.mean(ratios[:4])) if len(ratios) >= 4 else np.nan
                row[f"{tgt}_ratio_last"] = r1
                # (1) solo and (2) four-quarter ratio
                est = M.loc[pub, sc].sum() * qdays / ndays(pub) if pub else np.nan
                row[f"{tgt}_f_solo"] = est * r1
                row[f"{tgt}_f_ratio4"] = est * r4
                # (5) growth of the public months against the same months a year earlier, applied to last year's figure
                if pub:
                    ly = [m - pd.DateOffset(years=1) + pd.offsets.MonthEnd(0) for m in pub]
                    base = M.loc[ly, sc].sum()
                    row[f"{tgt}_f_growth"] = ya * M.loc[pub, sc].sum() / base if base > 0 else np.nan
                else:
                    row[f"{tgt}_f_growth"] = np.nan
                # (7) the latest three public months, whatever quarter they fall in
                allpub = [m for m in M.index if M.doe_public[m] < asof and m <= q]
                l3 = allpub[-3:]
                row[f"{tgt}_f_last3"] = M.loc[l3, sc].sum() * qdays / ndays(l3) * r1 if len(l3) == 3 and (q - l3[-1]).days < 200 else np.nan
                # (3) blend: official months + PortWatch calls for the days after them, converted at the recent rate per call
                #     main version: Sabine Pass port calls stand in for Sabine Pass cargoes only (the Corpus Christi port
                #     count failed the first check); Corpus Christi runs at its rate over the latest three public months.
                #     "both" version (the design as first written): calls at both ports for both terminals.
                # (4) PortWatch alone
                if pw_ok:
                    cal = [m for m in allpub if m >= pd.Timestamp("2019-01-31")][-6:]
                    d0 = (pub[-1] + pd.Timedelta(days=1)) if pub else qs
                    xdays = (pw_to - d0).days + 1 if pw_to >= d0 else 0
                    covered = ((pub[-1] - qs).days + 1 if pub else 0) + xdays
                    have = M.loc[pub, sc].sum() if pub else 0.0
                    if len(cal) == 6 and covered > 0:
                        k_both = M.loc[cal, sc].sum() / M.loc[cal, "pw_calls"].sum()
                        k_spl = M.loc[cal, sc + "_spl"].sum() / M.loc[cal, "pw_calls_sabine"].sum()
                        ccl_rate = M.loc[cal[-3:], sc + "_ccl"].sum() / ndays(cal[-3:])
                        ex_both = P.loc[d0:pw_to, "pw_calls"].sum() * k_both if xdays else 0.0
                        ex_sab = P.loc[d0:pw_to, "pw_calls_sabine"].sum() * k_spl + ccl_rate * xdays if xdays else 0.0
                        row[f"{tgt}_f_blend"] = (have + ex_sab) * qdays / covered * r1
                        row[f"{tgt}_f_blend_both"] = (have + ex_both) * qdays / covered * r1
                    else:
                        row[f"{tgt}_f_blend"] = row[f"{tgt}_f_blend_both"] = np.nan
                    for col, nm in (("pw_calls_sabine", "f_pw"), ("pw_calls", "f_pw_both")):
                        pr = []
                        for kq in range(1, 3):
                            pq = q - QE(kq)
                            if pq in Rq.index and Rq.release_date[pq] < asof and pq >= pd.Timestamp("2019-03-31"):
                                ps = pq - pd.offsets.MonthEnd(3) + pd.Timedelta(days=1)
                                pr.append(R.loc[pq, rc] / P.loc[ps:pq, col].sum())
                        row[f"{tgt}_{nm}"] = P.loc[qs:pw_to, col].sum() * qdays / row["pw_days_public"] * pr[0] if pr else np.nan
                    lys, lye = qs - pd.DateOffset(years=1), pw_to - pd.DateOffset(years=1)
                    row[f"{tgt}_f_pw_growth"] = ya * P.loc[qs:pw_to, "pw_calls_sabine"].sum() / P.loc[lys:lye, "pw_calls_sabine"].sum() if lys >= pd.Timestamp("2019-01-01") else np.nan
                else:
                    for nm in ("f_blend", "f_blend_both", "f_pw", "f_pw_both", "f_pw_growth"):
                        row[f"{tgt}_{nm}"] = np.nan
            feats.append(row)
    F = pd.DataFrame(feats)
    F.to_csv(HERE / "features.csv", index=False)
    print("reported quarters:", len(R), "with a release date:", len(Rq), "| features rows:", len(F))
    print(R.tail(6).drop(columns=["source_url", "note"]).to_string())
    print(M.tail(5).to_string())
    print("DOE lag (days after month end) by year, median:", M.groupby(M.index.year).doe_lag_days.median().to_dict())

    # ---------------------------------------------------------------- timing.csv
    f0 = F[F.h == 0]
    T = [
        {"source": "US DOE cargo list (Natural Gas Imports and Exports Monthly; LNG Monthly to Sep 2023)", "scriptable": "yes, keyless, US government work",
         "history": "every cargo from Feb 2016", "detail": "by terminal, ship, departure date, volume (million cubic feet)",
         "newest_record_on_test_day": str(doe_last.date()), "published": "2026-10-22",
         "lag": "52 days after month end (2026: 52 to 58); 75 to 77 days up to Aug 2023", "cadence": "monthly, around the 22nd to 27th",
         "clean": "exact: the two Cheniere terminals only"},
        {"source": "EIA, LNG exports by point of exit (keyless workbook)", "scriptable": "yes", "history": "Sabine Pass from 2016, Corpus Christi from 2018",
         "detail": "by terminal and destination, monthly volume, no cargo count", "newest_record_on_test_day": "2026-08", "published": "2026-10-28 (stamp inside the file)",
         "lag": "58 days after month end", "cadence": "monthly, end of month", "clean": "same figures as DOE; slower today"},
        {"source": "EIA Natural Gas Weekly Update (weekly LNG vessel counts)", "scriptable": "no longer exists", "history": "text only; archive barred by EIA's robots file",
         "detail": "US total and, in the text, by terminal", "newest_record_on_test_day": "2026-01-21", "published": "2026-01-22",
         "lag": "ended: the page says the 22 Jan 2026 issue was the last", "cadence": "was weekly", "clean": "was sourced from Bloomberg ship data"},
        {"source": "IMF PortWatch daily port data", "scriptable": "yes, keyless", "history": "1 Jan 2019 on", "detail": "by port, tanker calls and estimated tonnes; no LNG split",
         "newest_record_on_test_day": str(pw_last.date()), "published": "fetched 2026-11-22", "lag": "9 days on the test day (assumed 11)", "cadence": "daily values, refreshed weekly",
         "clean": "see sees_company.csv"},
        {"source": "MarineCadastre AIS archive", "scriptable": "yes but not downloaded (very large daily files)", "history": "2009 on", "detail": "every ship position: berth-level counts possible",
         "newest_record_on_test_day": "not checked", "published": "", "lag": "months to a year", "cadence": "yearly batches", "clean": "exact at the berth; too late for a forecast, useful only for back-testing"},
        {"source": "AISStream live feed", "scriptable": "needs a free key (GitHub sign-in); not used", "history": "none", "detail": "live ship positions",
         "newest_record_on_test_day": "", "published": "", "lag": "live", "cadence": "live", "clean": "exact at the berth once recorded"},
        {"source": "Cheniere earnings release (SEC EDGAR 8-K, exhibit 99.1)", "scriptable": "yes", "history": f"{len(Rq)} quarters, {Rq.index.min().date()} to {Rq.index.max().date()}",
         "detail": "cargoes and TBtu exported", "newest_record_on_test_day": str(Rq.index.max().date()), "published": str(Rq.release_date.max().date()),
         "lag": f"median {int((Rq.release_date - Rq.index).dt.days.median())} days after quarter end", "cadence": "quarterly", "clean": "the figure itself"},
    ]
    pd.DataFrame(T).to_csv(HERE / "timing.csv", index=False)
    f0["yr"] = pd.to_datetime(f0.period_end).dt.year
    print("official months public at release, by year:", f0.groupby("yr").doe_months_public.mean().round(2).to_dict())
    print("days from quarter end to release: median", int((Rq.release_date - Rq.index).dt.days.median()), "min", int((Rq.release_date - Rq.index).dt.days.min()),
          "max", int((Rq.release_date - Rq.index).dt.days.max()))


if __name__ == "__main__":
    main()
