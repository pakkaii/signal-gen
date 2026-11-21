"""Read Sands China's quarterly figures out of Las Vegas Sands' earnings releases (8-K exhibit 99.1).

For each quarterly earnings release (title "Las Vegas Sands Reports ... Quarter ... Results"):
  scl_net    : the "Sands China Ltd. Consolidated Financial Results" paragraph: SCL total net
               revenues (US$ bn, rounded to 0.01) for the quarter and the year-ago quarter, and
               the stated % change (computed by the company from unrounded figures).
  casino     : sum of the "Casino" revenue line over the Macao property tables (The Venetian
               Macao, Sands Cotai Central / The Londoner Macao, The Parisian Macao, The Plaza /
               Four Seasons, Sands Macao), current and year-ago columns (US$ million).
  props_net  : the same sum for the "Net Revenues" line (excludes ferry and other; a check).
  ggr_rebuilt: rolling-chip volume x win% + non-rolling drop x win% + slot handle x hold%, summed
               over the same properties: an estimate of SCL's gross gaming revenue (GGR) on the
               regulator's basis (before rebates and commissions), current and year-ago.

Writes reported.csv (brief format: one row per quarter and series) and reported_wide.csv.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textutil import to_text  # noqa: E402

DATA = os.path.join(HERE, "data")
EIGHTK = os.path.join(DATA, "8k")
filings = json.load(open(os.path.join(DATA, "filings.json")))

QWORD = {"first": 1, "second": 2, "third": 3, "fourth": 4}
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
PROPS = [("venetian", r"Venetian Macao"), ("londoner", r"Sands Cotai Central|Londoner Macao"),
         ("parisian", r"Parisian Macao"), ("plaza", r"Four Seasons|Plaza Macao|Plaza Casino"),
         ("sands_macao", r"Sands Macao")]
NUM = r"\(?-?[\d,]+(?:\.\d+)?"


def flat(t):
    t = re.sub(r"\s+", " ", t.replace("\n", " "))
    return re.sub(r"( ?\| ?)+", " | ", t)


def num(s):
    s = s.strip()
    neg = s.startswith("(") or s.startswith("-")
    v = float(s.strip("()-").replace(",", ""))
    return -v if neg else v


def two_after(seg, label, single=False):
    """First two numbers after a row label in a flattened table: current and year-ago.
    A dash (no value, shown as a special character) before a number counts as zero."""
    m = re.search(label + r" \| (.*)", seg, re.I)
    if not m:
        return None
    vals = []
    for tok in m.group(1).split(" | "):
        tok = tok.strip()
        if tok in ("$", ")", "%", ")%"):
            continue
        if re.fullmatch(NUM + r"\)?%?", tok):
            vals.append(num(tok.rstrip("%)")))
        elif tok in ("—", "-", "–", "'", "�") or tok == "":
            vals.append(0.0)
        else:
            break
        if single and len(vals) == 1:
            return [vals[0], 0.0]
        if len(vals) == 2:
            return vals
    return None


out = []
for fl in filings:
    for d in fl["docs"]:
        if not re.search(r"ex99", d.lower()):
            continue
        p = os.path.join(EIGHTK, f"{fl['date']}_{fl['acc'].replace('-', '')}_{d}")
        if not os.path.exists(p):
            continue
        t = flat(to_text(p))
        head = t[:1500]
        m = re.search(r"Las Vegas Sands Reports (?:Record )?(First|Second|Third|Fourth) Quarter (?:and Full Year )?(\d{4}) Results", head, re.I)
        if not m:
            continue
        q, y = QWORD[m.group(1).lower()], int(m.group(2))
        rec = {"period_end": f"{y}-{QEND[q]}", "release_date": fl["date"], "accepted": fl["accepted"],
               "url": fl["base"] + d}
        # --- SCL headline
        hm = re.search(r"total net revenues for (?:Sands China Ltd\.|SCL)(.{0,260}?)(?:\.\s|; |, while)", t)
        if hm:
            s = hm.group(1)
            pct = re.search(r"(increased|decreased) ([\d.,]+)%", s)
            vals = re.findall(r"\$([\d.,]+) (billion|million)", s)
            rec["scl_text"] = ("total net revenues for SCL" + s)[:300]
            if pct:
                rec["scl_pct"] = float(pct.group(2).replace(",", "")) * (1 if pct.group(1) == "increased" else -1)
            if vals:
                v, unit = vals[0]
                rec["scl_net"] = float(v.replace(",", "")) * (1000 if unit == "billion" else 1)
            if len(vals) > 1:
                v, unit = vals[1]
                rec["scl_net_ya"] = float(v.replace(",", "")) * (1000 if unit == "billion" else 1)
        # --- property tables
        tabs = list(re.finditer(r"\(Dollars in millions\) \| (\d{4})(?: \(\d\))?(?: \| (\d{4})(?: \(\d\))?)? \| "
                                r"(?:\$ Change \| )?(?:Change \| )?Revenues: \| Casino", t))
        props = {}
        for i, tm in enumerate(tabs):
            if int(tm.group(1)) != y:
                continue
            before = t[max(0, tm.start() - 160):tm.start()]
            name, best = None, -1
            for key, pat in PROPS:
                for mm in re.finditer(pat, before):
                    if mm.start() > best:
                        best, name = mm.start(), key
            if name is None or name in props or re.search(r"Marina Bay|Las Vegas|Bethlehem", before[best:]):
                continue
            end = tabs[i + 1].start() if i + 1 < len(tabs) else tm.end() + 4000
            seg = t[tm.start():end]
            seg = seg[:seg.find("Hotel Statistics")] if "Hotel Statistics" in seg else seg[:3000]
            # one year column (new property) or a column that is not the year-ago quarter
            # (The Parisian Macao in 2017 was compared with the previous quarter): keep the
            # current value only and fill the year-ago value from the release a year earlier.
            dates = re.search(r"([A-Z][a-z]+) \d{1,2}, (?:\(\d\) )?\| ([A-Z][a-z]+) \d{1,2}, (?:\(\d\) )?\| $", before)
            sequential = bool(dates) and dates.group(1) != dates.group(2)
            single = tm.group(2) is None or int(tm.group(2)) != y - 1 or sequential
            F = r"(?: \(\d\))?"
            r = {"casino": two_after(seg, r"Revenues: \| Casino \| \$", single),
                 "net": two_after(seg, r"Net Revenues \| \$", single),
                 "rc_vol": two_after(seg, r"Rolling Chip Volume" + F + r" \| \$", single),
                 "rc_win": two_after(seg, r"Rolling Chip Win %" + F, single),
                 "nr_drop": two_after(seg, r"Non-Rolling Chip Drop" + F + r" \| \$", single),
                 "nr_win": two_after(seg, r"Non-Rolling Chip Win %" + F, single),
                 "slot": two_after(seg, r"Slot Handle" + F + r" \| \$", single),
                 "hold": two_after(seg, r"Slot Hold %" + F, single)}
            r["no_year_ago"] = single
            props[name] = r
        rec["props"] = sorted(props)
        rec["prop_detail"] = props
        # LVS segment table: "Macao Operations" net revenues (US$ m; ferry and other included)
        for sm in re.finditer(r"Macao Operations \| ", t):
            if "Ferry Operations and Other" not in t[max(0, sm.start() - 400):sm.start()]:
                continue
            v = two_after(t[sm.start():sm.start() + 200], r"Macao Operations(?: \| \$)?")
            if v:
                if max(v) > 100000:  # 2016 tables were in thousands
                    v = [round(x / 1000, 1) for x in v]
                rec["macao_ops"], rec["macao_ops_ya"] = v
            break
        out.append(rec)

# keep the first release per quarter (an 8-K/A or repeat would come later)
seen, recs = set(), []
for r in sorted(out, key=lambda r: (r["period_end"], r["release_date"])):
    if r["period_end"] in seen:
        continue
    seen.add(r["period_end"])
    recs.append(r)
by_q = {r["period_end"]: r for r in recs}

FIELDS = ("casino", "net", "rc_vol", "rc_win", "nr_drop", "nr_win", "slot", "hold")
for r in recs:
    props = r["prop_detail"]
    ya_rec = by_q.get(f"{int(r['period_end'][:4]) - 1}{r['period_end'][4:]}")
    for n, pr in props.items():
        if not pr["no_year_ago"]:
            continue
        old = ya_rec["prop_detail"].get(n) if ya_rec else None
        for f in FIELDS:
            if pr[f] is None:
                continue
            if old is not None and old[f] is not None:
                pr[f] = [pr[f][0], old[f][0]]  # year-ago value from the release a year earlier
            elif ya_rec is not None and n not in ya_rec["prop_detail"]:
                pr[f] = [pr[f][0], 0.0]        # property did not exist a year earlier
            else:
                pr[f] = None
    for k in ("casino", "net"):
        if props and all(props[n][k] for n in props):
            r[k] = round(sum(props[n][k][0] for n in props), 1)
            r[k + "_ya"] = round(sum(props[n][k][1] for n in props), 1)
    if props and all(all(props[n][f] for f in FIELDS[2:]) for n in props):
        for j, suf in ((0, ""), (1, "_ya")):
            r["ggr" + suf] = round(sum(props[n]["rc_vol"][j] * props[n]["rc_win"][j] / 100 +
                                       props[n]["nr_drop"][j] * props[n]["nr_win"][j] / 100 +
                                       props[n]["slot"][j] * props[n]["hold"][j] / 100 for n in props), 1)

cols = ["period_end", "release_date", "scl_net", "scl_net_ya", "scl_pct", "macao_ops", "macao_ops_ya", "casino", "casino_ya",
        "net", "net_ya", "ggr", "ggr_ya", "props", "url"]
with open(os.path.join(HERE, "reported_wide.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols)
    for r in recs:
        w.writerow([";".join(r[c]) if c == "props" else r.get(c, "") for c in cols])

with open(os.path.join(HERE, "reported.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["period_end", "reported_value", "release_date", "source_url", "note"])
    for r in recs:
        if "scl_net" in r:
            w.writerow([r["period_end"], r["scl_net"], r["release_date"], r["url"],
                        f"scl_net_revenue, US$ million (rounded in text to US$0.01bn); year-ago {r.get('scl_net_ya', '')}; "
                        f"stated change {r.get('scl_pct', '')}%; text: {r.get('scl_text', '')}"])
        if "macao_ops" in r:
            w.writerow([r["period_end"], r["macao_ops"], r["release_date"], r["url"],
                        f"macao_operations_net_revenue, US$ million, LVS segment table row 'Macao Operations'; year-ago {r['macao_ops_ya']}"])
        if "casino" in r:
            w.writerow([r["period_end"], r["casino"], r["release_date"], r["url"],
                        f"casino_revenue, US$ million, sum of Macao property tables ({', '.join(r['props'])}); year-ago {r['casino_ya']}"])
        if "ggr" in r:
            w.writerow([r["period_end"], r["ggr"], r["release_date"], r["url"],
                        f"ggr_rebuilt, US$ million, rolling volume x win + non-rolling drop x win + slot handle x hold; year-ago {r['ggr_ya']}"])

print(f"{len(recs)} quarterly releases: {recs[0]['period_end']} to {recs[-1]['period_end']}")
for r in recs:
    print(r["period_end"], r["release_date"], "SCL", r.get("scl_net"), r.get("scl_net_ya"), r.get("scl_pct"), "| ops", r.get("macao_ops"), r.get("macao_ops_ya"),
          "| casino", r.get("casino"), r.get("casino_ya"), "| props net", r.get("net"), "| ggr", r.get("ggr"), r.get("ggr_ya"),
          "|", ",".join(r["props"]))
