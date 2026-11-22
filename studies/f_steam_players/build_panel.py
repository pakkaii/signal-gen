"""Turn the downloads into one table per company and quarter (studies/f_steam_players).

Reads   apps.csv, reported/*_reported.csv, scope_changes.csv, early_disclosures.csv,
        data/signals/steamcharts/<appid>.html, data/signals/wiki/*.json, eurofxref-hist.zip
Writes  players_monthly.csv   one row per game and month: average and peak concurrent players
        app_checks.csv        per game: page title, first and last month, break checks
        panel.csv             one row per company, figure and quarter: reported figure, release
                              date, every signal, and the date each signal was public
        reported.csv          the reported figures used, in the project's usual five columns

Words: "concurrent players" = people in the game at the same moment. "avg" = the month's
average of that; "peak" = the month's highest hour.

Run:  .venv/Scripts/python -I studies/f_steam_players/build_panel.py
"""
import csv
import html
import io
import json
import os
import re
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SIG = os.path.join(HERE, "data", "signals")
LAST_FULL_MONTH = "2026-10"          # today is 22 November 2026; November is a part-month

# company -> (figure_name, kind of figure, currency, app ids that the figure can contain or None=all)
TARGETS = [
    ("paradox", "revenue_total", "primary", "SEK", None),
    ("paradox", "revenue_pc", "extra", "SEK", None),
    ("paradox", "revenue_steam", "extra", "SEK", None),
    ("11bit", "revenue_quarter", "primary", "PLN", None),
    ("cdprojekt", "red_segment_sales_of_products", "primary", "PLN", None),
    ("pearlabyss", "black_desert_ip_revenue", "primary", "KRW", ["582660"]),
    ("pearlabyss", "crimson_desert_revenue", "extra", "KRW", ["3321460"]),
    ("krafton", "pc_revenue_quarter", "primary", "KRW", None),
    ("ubisoft", "pc_net_bookings_implied", "primary", "EUR", None),
    ("ubisoft", "net_bookings", "extra", "EUR", None),
]
MONTHS = {m: i + 1 for i, m in enumerate(
    "January February March April May June July August September October November December".split())}


def parse_steamcharts(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r'<h1 id="app-title"><a[^>]*>(.*?)</a>', t, re.S)
    title = html.unescape(m.group(1).strip()) if m else ""
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        mm = re.search(r'month-cell left">\s*([A-Z][a-z]+) (\d{4})\s*<', tr)
        if not mm:
            continue
        cells = re.findall(r'<td class="right num[^"]*">\s*([-\d.]+)\s*</td>', tr)
        # cells: avg (num-f), gain (num-p, may be '-'), peak (num)
        avg = float(re.search(r'num-f">\s*([\d.]+)', tr).group(1))
        peak = float(re.search(r'<td class="right num">\s*([\d.]+)', tr).group(1))
        rows.append(("%s-%02d" % (mm.group(2), MONTHS[mm.group(1)]), avg, peak))
    return title, rows


def quarter_months(pe):
    y, m = int(pe[:4]), int(pe[5:7])
    return ["%d-%02d" % (y, m - 2), "%d-%02d" % (y, m - 1), "%d-%02d" % (y, m)]


def main():
    apps = pd.read_csv(os.path.join(HERE, "apps.csv"), dtype=str).fillna("")
    # ------------------------------------------------ players by game and month
    recs, checks = [], []
    for _, a in apps.iterrows():
        p = os.path.join(SIG, "steamcharts", a.appid + ".html")
        if not os.path.exists(p):
            checks.append({**a[["company", "appid", "title"]], "page_title": "", "problem": "page not downloaded"})
            continue
        title, rows = parse_steamcharts(p)
        rows = [r for r in rows if r[0] <= LAST_FULL_MONTH]
        norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("’", "'"))
        same = norm(a.title)[:12] in norm(title) or norm(title)[:12] in norm(a.title)
        months = sorted(r[0] for r in rows)
        prob = []
        if not same:
            prob.append("page title differs from expected title")
        if not months:
            prob.append("no monthly rows")
        elif months[-1] < LAST_FULL_MONTH:
            prob.append("series stops at " + months[-1])
        if months:
            allm = pd.period_range(months[0], months[-1], freq="M").strftime("%Y-%m")
            gaps = sorted(set(allm) - set(months))
            if gaps:
                prob.append("missing months: " + " ".join(gaps[:6]))
        checks.append({"company": a.company, "appid": a.appid, "title": a.title, "page_title": title,
                       "first_month": months[0] if months else "", "last_month": months[-1] if months else "",
                       "months": len(months), "last_avg": rows[0][1] if rows else "",
                       "title_ok": same, "problem": "; ".join(prob)})
        if not same:
            continue                                  # an app id that is not the game is not used
        for mth, avg, peak in rows:
            if a.include_from and mth < a.include_from:
                continue
            recs.append({"company": a.company, "appid": a.appid, "title": a.title, "month": mth,
                         "avg_players": avg, "peak_players": peak})
    pm = pd.DataFrame(recs).sort_values(["company", "appid", "month"])
    # surge: how far the month's average stands above the game's previous three months
    # (zero before release), a rough stand-in for new buyers arriving (launches, add-ons, sales)
    pm["prior3"] = (pm.groupby("appid")["avg_players"]
                    .transform(lambda s: s.shift(1).rolling(3, min_periods=1).mean()).fillna(0.0))
    pm["surge"] = (pm["avg_players"] - pm["prior3"]).clip(lower=0)
    # launch month = the first month the game averaged at least 100 players (closed tests before
    # release show a handful of players and must not count). It counts as a launch only if it is
    # after the site's start (July 2012) and the game did not join the company later (include_from).
    big = pm[pm.avg_players >= 100].groupby("appid")["month"].min()
    first = pm["appid"].map(big)
    pm["first_month"] = first
    inc = dict(zip(apps.appid, apps.include_from))
    pm["launch_month"] = (pm["month"] == first) & (first > "2012-08") & (pm["appid"].map(inc) == "")
    pm.to_csv(os.path.join(HERE, "players_monthly.csv"), index=False)
    pd.DataFrame(checks).to_csv(os.path.join(HERE, "app_checks.csv"), index=False)

    # ------------------------------------------------ wikipedia views by article and month
    wiki = {}
    for _, a in apps[apps.wiki_article != ""].iterrows():
        p = os.path.join(SIG, "wiki", a.wiki_article.replace(":", "_").replace("'", "_") + ".json")
        if os.path.exists(p):
            items = json.load(open(p, encoding="utf-8")).get("items", [])
            s = {i["timestamp"][:4] + "-" + i["timestamp"][4:6]: i["views"] for i in items}
            wiki.setdefault(a.company, {})[a.appid] = s

    # ------------------------------------------------ exchange rates (monthly average, local per USD)
    z = zipfile.ZipFile(os.path.join(SIG, "eurofxref-hist.zip"))
    fx = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), na_values=["N/A"])
    fx["month"] = fx["Date"].str[:7]
    fxm = fx.groupby("month")[["USD", "SEK", "PLN", "KRW"]].mean()
    per_usd = pd.DataFrame({"SEK": fxm.SEK / fxm.USD, "PLN": fxm.PLN / fxm.USD,
                            "KRW": fxm.KRW / fxm.USD, "EUR": 1 / fxm.USD})

    scope = pd.read_csv(os.path.join(HERE, "scope_changes.csv"), dtype=str)
    early = pd.read_csv(os.path.join(HERE, "early_disclosures.csv"), dtype=str)

    out, rep_rows = [], []
    for comp, fig, role, cur, only in TARGETS:
        rep = pd.read_csv(os.path.join(HERE, "reported", comp + "_reported.csv"), dtype=str)
        rep = rep[rep.figure_name == fig].sort_values("period_end")
        g = pm[pm.company == comp]
        if only:
            g = g[g.appid.isin(only)]
        w = wiki.get(comp, {})
        if only:
            w = {k: v for k, v in w.items() if k in only}
        for _, r in rep.iterrows():
            pe = r.period_end
            q = quarter_months(pe)
            row = {"company": comp, "figure": fig, "role": role, "period_end": pe,
                   "reported": float(r.reported_value), "unit": r.unit,
                   "release_date": r.release_date if isinstance(r.release_date, str) else "",
                   "release_date_source": r.release_date_source}
            gq = g[g.month.isin(q)]
            for tag, ms in (("", q), ("_2m", q[:2]), ("_1m", q[:1])):
                gm = gq[gq.month.isin(ms)]
                have = all(m <= LAST_FULL_MONTH and m >= "2012-07" for m in ms) and len(gm) > 0
                row["avg" + tag] = gm.avg_players.sum() / len(ms) if have else np.nan
                row["peak" + tag] = gm.peak_players.sum() / len(ms) if have else np.nan
                row["surge" + tag] = gm.surge.sum() / len(ms) if have else np.nan
            row["launch"] = int(gq.launch_month.any())
            row["launch_titles"] = "; ".join(sorted(set(gq[gq.launch_month].title)))
            wv = [sum(s.get(m, np.nan) for m in q) for s in w.values()
                  if all(m in s for m in q)]
            row["wiki"] = float(np.sum(wv)) if wv and q[0] >= "2015-07" else np.nan
            row["wiki_articles"] = len(wv)
            row["fx"] = per_usd[cur].reindex(q).mean() if all(m in per_usd.index for m in q) else np.nan
            # dates: month figures are on steamcharts once the month has ended (unverified to
            # the day; the hourly feed is live). Signals count as public the day after.
            row["signal_public_3m"] = str((pd.Timestamp(pe) + pd.Timedelta(days=1)).date())
            row["signal_public_2m"] = str((pd.Timestamp(q[2] + "-01")).date())
            sc = scope[(scope.company == comp) & (scope.figure == fig) & (scope.period_end == pe)]
            row["scope_change"] = sc.reason.iloc[0] if len(sc) else ""
            ed = early[(early.company == comp) & (early.figure == fig) & (early.period_end == pe)]
            row["early_disclosure_date"] = ed.date.iloc[0] if len(ed) else ""
            row["early_disclosure"] = ed.what.iloc[0] if len(ed) else ""
            first_pub = min([d for d in (row["release_date"], row["early_disclosure_date"]) if d] or [""])
            row["figure_first_public"] = first_pub
            if first_pub:
                row["lead_days_3m"] = (pd.Timestamp(first_pub) - pd.Timestamp(row["signal_public_3m"])).days
                row["lead_days_2m"] = (pd.Timestamp(first_pub) - pd.Timestamp(row["signal_public_2m"])).days
            out.append(row)
            rep_rows.append([comp, fig, pe, r.reported_value, r.release_date if isinstance(r.release_date, str) else "",
                             r.source_url, (r.note if isinstance(r.note, str) else "")])
    panel = pd.DataFrame(out)
    panel.to_csv(os.path.join(HERE, "panel.csv"), index=False)
    with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["company", "figure", "period_end", "reported_value", "release_date", "source_url", "note"])
        wr.writerows(rep_rows)
    print("players_monthly rows", len(pm), "| games used", pm.appid.nunique(), "| panel rows", len(panel))
    ck = pd.DataFrame(checks)
    print(ck[ck.problem.fillna("") != ""][["company", "appid", "title", "page_title", "last_month", "problem"]].to_string())


if __name__ == "__main__":
    main()
