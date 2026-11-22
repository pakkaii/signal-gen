"""Builds features.csv, recipients.csv and lags.csv from the USAspending transaction files.

Run:  .venv/Scripts/python -I studies/f_federal_contracts/features.py

When is a contract action public?
  Each action has an action date (when the money was committed) and an initial report date (when
  the agency first filed it in the government's procurement system; recorded from October 2015).
  Civilian: on USAspending within about 3 days of being filed, and 94 to 99% of dollars are filed
            within a week of the action date.
            public date = the later of action date and initial report date, + 3 days.
  Defense:  held back. On 22 November 2026 the newest Defense actions visible were dated about
            28 July 2026 (117 days earlier), whatever their filing date: a 90-day hold plus the
            loading cycle.   public date = action date + 120 days (or filing date + 3 if later).
  Actions before October 2015 carry no initial report date: action date + 7 days is assumed
  (Defense: action date + 120). lags.csv holds the measurements.
  The dollar amounts are today's (a later correction to an action overwrites the original), so this
  rebuilds WHICH actions were visible on a date, not any corrected amounts.

The signal on a date D (for a quarter, D = release date minus 3, 14, 30 or 60 days)
  For each of two parts, civilian and Defense, the newest complete month is the last month whose
  end is at least 10 days (civilian) or 120 days (Defense) before D. Obligations are summed over
  the 12 months ending there, using only actions public by D, and compared with the 12 months
  before that. "Lag k" moves both windows back k quarters.
      g{k}      growth of trailing-12-month obligations, percent (all agencies)
      gc{k}     the same for the company's main customer agencies only (where defined)
      t12_{k}   the trailing-12-month dollars themselves ($ millions)
"""
import io
import json
import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from companies import ACQUIRED, COMPANIES   # noqa: E402

USA = HERE / "data" / "usa"
CIV_LOAD = 3                        # days from filing to public (civilian)
DOD_HOLD = 120                      # days from action date to public (Defense)
CIV_WAIT, DOD_WAIT = 10, 120        # days after a month ends before it is treated as complete
NO_DATE_LAG = 7
LAGS = (0, 1, 2, 3, 4)
POINTS = (3, 14, 30, 60)


def load_tx(t):
    """Kept contract actions for one company, plus the table of every recipient name downloaded."""
    c = COMPANIES[t]
    z = zipfile.ZipFile(USA / f"{t}_transactions.zip")
    names = [n for n in z.namelist() if "PrimeTransactions" in n]
    df = pd.concat([pd.read_csv(io.BytesIO(z.read(n)), dtype=str) for n in names], ignore_index=True)
    df["obl"] = df["federal_action_obligation"].astype(float)
    df["action"] = pd.to_datetime(df["action_date"])
    df["reported"] = pd.to_datetime(df["initial_report_date"].str[:10])
    rn, pn = df["recipient_name"].fillna(""), df["recipient_parent_name"].fillna("")
    inc_name = rn.str.contains(c["include"], regex=True)
    inc_parent = pn.str.contains(c["include"], regex=True)
    exc = rn.str.contains(c["exclude"], regex=True)
    df["kept"] = (inc_name | inc_parent) & ~exc
    df["why"] = np.where(exc, "dropped: another firm caught by the text search",
                         np.where(inc_name, "kept: recipient name", np.where(inc_parent, "kept: parent name on the action", "dropped: matched only an identifier or unrelated text")))
    df["own_from"] = ""
    for rx, when in ACQUIRED.get(t, []):
        df.loc[rn.str.contains(rx, regex=True), "own_from"] = when
    rec = (df.groupby(["recipient_name", "kept", "why", "own_from"], dropna=False)
           .agg(identifiers=("recipient_uei", lambda s: ";".join(sorted(set(s.dropna()))[:6])), n_identifiers=("recipient_uei", "nunique"),
                actions=("obl", "size"), obligations_usd_m=("obl", lambda s: round(s.sum() / 1e6, 1)),
                first_action=("action_date", "min"), last_action=("action_date", "max")).reset_index())
    rec.insert(0, "company", t)
    k = df[df["kept"]].copy()
    k["dod"] = k["awarding_agency_name"].eq("Department of Defense")
    k["cust"] = k["awarding_sub_agency_name"].fillna("").str.contains(c["customers"], regex=True) if c["customers"] else False
    base = k["reported"].where(k["reported"] > k["action"], k["action"])
    base = base.where(k["reported"].notna(), k["action"] + pd.Timedelta(days=NO_DATE_LAG - CIV_LOAD))
    k["public"] = base + pd.Timedelta(days=CIV_LOAD)
    held = k["action"] + pd.Timedelta(days=DOD_HOLD)
    k["public"] = k["public"].where(~k["dod"] | (k["public"] > held), held)
    k["owned"] = (k["own_from"] == "") | (k["action_date"] >= k["own_from"])
    k["month"] = k["action"].dt.to_period("M")
    return k, rec.sort_values("obligations_usd_m", ascending=False)


def lag_stats(t, k, downloaded):
    """How long after the action date an action was first filed, and how old the newest Defense action is."""
    out = []
    r = k[k["reported"].notna() & (k["action"] >= "2015-10-01")]
    for part, g in (("civilian", r[~r["dod"]]), ("Defense", r[r["dod"]])):
        if len(g) < 30:
            continue
        d = (g["reported"] - g["action"]).dt.days.clip(lower=0)
        w = g["obl"].abs()
        srt = np.argsort(d.values)
        cw = np.cumsum(w.values[srt]) / w.sum()
        recent = g[g["action"] >= pd.Timestamp(downloaded) - pd.Timedelta(days=400)]
        out.append({"company": t, "part": part, "actions": len(g),
                    "filing_delay_days_median": float(d.median()), "filing_delay_days_p90": float(d.quantile(0.9)),
                    "dollar_share_filed_within_7_days": round(float(w[d <= 7].sum() / w.sum()), 3),
                    "dollar_share_filed_within_30_days": round(float(w[d <= 30].sum() / w.sum()), 3),
                    "days_until_90pct_of_dollars_filed": int(d.values[srt][np.searchsorted(cw, 0.9)]),
                    "newest_action_date_visible": recent["action"].max().date().isoformat() if len(recent) else "",
                    "newest_filing_date_visible": recent["reported"].max().date().isoformat() if len(recent) else "",
                    "days_from_newest_filing_to_download": (pd.Timestamp(downloaded) - recent["reported"].max()).days if len(recent) else np.nan})
    return out


def month_end_before(x):
    """The last month end on or before date x."""
    x = pd.Timestamp(x).normalize()
    return x if x.is_month_end else x - pd.offsets.MonthEnd(1)


class Obligations:
    """Fast window sums for one company: obligations by action month, known by a given date."""

    def __init__(self, k, first):
        self.first = pd.Timestamp(first)          # first action date downloaded: no window may start before it
        g = k.groupby(["dod", "cust", "month", "public"], as_index=False)["obl"].sum()
        self.m = g["month"].dt.to_timestamp("M").values.astype("datetime64[D]")     # month end
        self.p = g["public"].values.astype("datetime64[D]")
        self.dod, self.cust, self.v = g["dod"].values, g["cust"].values, g["obl"].values / 1e6

    def window(self, end, D, dod, cust_only=False):
        """Dollars ($m) with action month in the 12 months ending at month-end `end`, public by D."""
        end = np.datetime64(end, "D")
        start = np.datetime64((pd.Timestamp(end) - pd.DateOffset(months=12) + pd.offsets.MonthEnd(0)).date(), "D")
        sel = (self.dod == dod) & (self.m > start) & (self.m <= end) & (self.p <= np.datetime64(D, "D"))
        if cust_only:
            sel &= self.cust
        return float(self.v[sel].sum())

    def t12(self, D, k=0, shift_years=0, cust_only=False):
        D = pd.Timestamp(D)
        tot = 0.0
        for dod, wait in ((False, CIV_WAIT), (True, DOD_WAIT)):
            end = month_end_before(D - pd.Timedelta(days=wait)) - pd.DateOffset(months=3 * k + 12 * shift_years) + pd.offsets.MonthEnd(0)
            tot += self.window(end.date(), D.date(), dod, cust_only)
        return tot

    def growth(self, D, k=0, cust_only=False):
        if month_end_before(pd.Timestamp(D) - pd.Timedelta(days=DOD_WAIT)) - pd.DateOffset(months=3 * k + 24) + pd.Timedelta(days=5) < self.first:
            return np.nan
        cur, old = self.t12(D, k, 0, cust_only), self.t12(D, k, 1, cust_only)
        return 100 * (cur / old - 1) if old > 1.0 and cur > 0 else np.nan


def quarter_sums(k, owned_only=True):
    """Obligations ($m) by calendar month from today's data (no publication cut), for the first check."""
    d = k[k["owned"]] if owned_only else k
    return d.groupby("month")["obl"].sum() / 1e6


def main():
    panel = pd.read_csv(HERE / "panel.csv")
    feats, recs, lags, monthly = [], [], [], []
    for t in COMPANIES:
        if not (USA / f"{t}_transactions.zip").exists():
            print(t, "no transaction file: run get_data.py usa", flush=True)
            continue
        k, rec = load_tx(t)
        recs.append(rec)
        meta = json.loads((USA / f"{t}_download.json").read_text())
        lags += lag_stats(t, k, meta["downloaded"])
        ob = Obligations(k, COMPANIES[t]["usa_start"])
        own = quarter_sums(k, True)
        pro = quarter_sums(k, False)
        dodm = k[k["dod"]].groupby("month")["obl"].sum() / 1e6
        cust = k[k["cust"]].groupby("month")["obl"].sum() / 1e6
        mm = pd.DataFrame({"obligations_pro_forma_usd_m": pro, "obligations_as_owned_usd_m": own, "of_which_defense_usd_m": dodm,
                           "of_which_main_customers_usd_m": cust}).fillna(0.0).round(3)
        mm.insert(0, "company", t)
        mm.insert(1, "month", mm.index.astype(str))
        monthly.append(mm)
        p = panel[panel["company"] == t]
        for _, r in p.iterrows():
            row = {"company": t, "period_end": r["period_end"], "release_date": r["release_date"]}
            rel = pd.Timestamp(r["release_date"])
            for pt in POINTS:
                D = rel - pd.Timedelta(days=pt)
                for lag in LAGS:
                    row[f"g{lag}_d{pt}"] = ob.growth(D, lag)
                    if COMPANIES[t]["customers"]:
                        row[f"gc{lag}_d{pt}"] = ob.growth(D, lag, cust_only=True)
                row[f"t12_0_d{pt}"] = ob.t12(D, 0)
            D3 = rel - pd.Timedelta(days=3)
            for lag in LAGS[1:]:
                row[f"t12_{lag}_d3"] = ob.t12(D3, lag)
            row["civilian_window_end_d3"] = month_end_before(D3 - pd.Timedelta(days=CIV_WAIT)).date().isoformat()
            row["defense_window_end_d3"] = month_end_before(D3 - pd.Timedelta(days=DOD_WAIT)).date().isoformat()
            row["inputs_public_by"] = D3.date().isoformat()
            # today's data, aligned to the fiscal quarter (first check only; not used for forecasting)
            qm = pd.period_range(pd.Timestamp(r["period_end"]).to_period("M") - 2, pd.Timestamp(r["period_end"]).to_period("M"), freq="M")
            if pd.Timestamp(r["period_end"]).day < 15:          # quarters ending in the first days of a month (Leidos, V2X)
                qm = qm - 1
            row["obl_quarter_as_owned_today"] = float(own.reindex(qm).fillna(0).sum())
            row["obl_quarter_pro_forma_today"] = float(pro.reindex(qm).fillna(0).sum())
            row["defense_share_of_obligations_t12"] = np.nan
            y = pd.period_range(qm[-1] - 11, qm[-1], freq="M")
            tot = float(pro.reindex(y).fillna(0).sum())
            if tot > 0:
                row["defense_share_of_obligations_t12"] = round(float(dodm.reindex(y).fillna(0).sum()) / tot, 3)
            feats.append(row)
        print(t, "kept", len(k), "actions, $", round(k["obl"].sum() / 1e9, 1), "bn; Defense share of dollars", round(k.loc[k["dod"], "obl"].sum() / k["obl"].sum(), 2),
              "; main-customer share", round(k.loc[k["cust"], "obl"].sum() / k["obl"].sum(), 2) if COMPANIES[t]["customers"] else "n/a",
              "; no report date", round(float(k["reported"].isna().mean()), 2), flush=True)
    pd.DataFrame(feats).round(3).to_csv(HERE / "features.csv", index=False)
    pd.concat(recs).to_csv(HERE / "recipients.csv", index=False)
    pd.DataFrame(lags).to_csv(HERE / "lags.csv", index=False)
    pd.concat(monthly).to_csv(HERE / "monthly_obligations.csv", index=False)
    print(pd.DataFrame(lags).to_string())


if __name__ == "__main__":
    main()
