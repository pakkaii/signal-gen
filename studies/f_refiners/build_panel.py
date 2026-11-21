"""Read each refiner's saved earnings releases (data/sec/<ticker>/) and write panel.csv:
one row per company and quarter with the reported refining margin per barrel, the
throughput, the release date and the source document.

Run:  .venv/Scripts/python -I studies/f_refiners/build_panel.py

The line taken for each company (the first value in the row is the current quarter):
  PBF   "Gross refining margin, excluding special items, per barrel of throughput" (company total)
  VLO   "Refining margin per barrel of throughput" (earlier: "Throughput margin per barrel"), refining segment
  MPC   "Refining & Marketing margin" per barrel of net refinery throughput
        (2015 to 2017: "R&M gross margin (dollars per barrel)", an older and wider definition)
  PSX   "Realized Refining Margins ($/BBL), Worldwide" from the supplemental data exhibit
  DINO  HollyFrontier / HF Sinclair "Refinery gross margin" per produced barrel sold, consolidated
        (from 2023 "Adjusted refinery gross margin")
  CVI   CVR Energy petroleum segment "Refining margin per total throughput barrel"
  DK    Delek US: no company-wide line; throughput-weighted average of the refinery lines (see parse_dk)
  PARR  Par Pacific: not parsed (no company-wide line for most of the period, refinery set
        changed four times); dropped from the panel

Each parser returns {"margin": ..., "throughput_kbd": ..., "year_ago": ...} or None.
year_ago is the same line's prior-year column where the table has one; it is compared with
what was reported a year earlier to flag changes of definition (column "restated_gap").
"""
import csv
import html
import json
import pathlib
import re

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
SEC = HERE / "data" / "sec"
N = r"\(?\s*-?[\d,]+\.\d+\s*\)?"                       # a number with decimals, maybe in brackets
NOTE = r"(?:\(\s*[a-z0-9]{1,2}\s*\)\s*|\*+\s*)*"            # footnote marks


def text_of(path):
    t = path.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t)


def num(s):
    s = s.strip()
    v = float(re.sub(r"[^\d.]", "", s))
    return -v if s.startswith("(") or "-" in s else v


def two(pattern, t, flags=0):
    """First match of label + two numbers (current quarter, comparison column)."""
    m = re.search(pattern + r"\s*\$?\s*(" + N + r")\s*\$?\s*(" + N + r")?", t, flags)
    if not m:
        return None, None
    return num(m.group(1)), (num(m.group(2)) if m.group(2) else None)


def integer(pattern, t):
    m = re.search(pattern, t)
    return float(m.group(1).replace(",", "")) if m else None


# ---------------------------------------------------------------- one parser per company
def parse_pbf(t, fdate):
    cur, yago = two(r"Gross refining margin(?:,)? excluding special items\s*(?:\(Note \d+\)\s*)?\$\s*\(?\s*-?[\d,]+\.?\d*\s*\)?", t)
    if cur is None:
        cur, yago = two(r"Consolidated gross margin per barrel of throughput.{0,120}?Gross refining margin, excluding special items, per barrel of throughput[^$]{0,40}", t)
        yago = None
    if cur is None:
        return None
    tp = re.findall(r"Total crude oil and feedstocks throughput\s*([\d,]+\.\d)", t)
    if not tp:
        tp = re.findall(r"Crude oil and feedstocks throughput \(bpd in thousands\)\s*([\d,]+\.\d)", t)
    return {"margin": cur, "year_ago": None, "throughput_kbd": float(tp[0].replace(",", "")) if tp else None}


def parse_vlo(t, fdate):
    cur, yago = two(r"(?:Throughput margin per barrel|Refining margin per barrel of throughput)\s*" + NOTE, t)
    if cur is None:
        return None
    return {"margin": cur, "year_ago": yago, "throughput_kbd": integer(r"Total throughput volumes\s*([\d,]+)", t)}


def parse_mpc(t, fdate):
    cur = yago = None
    m = re.search(r"R&M margin was \$\s*(" + N + r") per barrel", t)
    if m:
        cur = num(m.group(1))
        m2 = re.search(r"R&M margin was \$\s*" + N + r" per barrel for the \w+ quarter of \d{4}, versus \$\s*(" + N + ")", t)
        yago = num(m2.group(1)) if m2 else None
    if cur is None:
        for pat in (r"R&M (?:gross )?margin \(dollars per barrel\)\s*" + NOTE,
                    r"Refining & Marketing (?:gross )?margin \(dollars per barrel\)\s*" + NOTE,
                    r"Refining & Marketing margin\s*" + NOTE):
            cur, yago = two(pat, t)
            if cur is not None:
                break
    if cur is None:
        return None
    tp = integer(r"Net refinery throughputs?\s*([\d,]+)", t)
    if tp is None:
        tp = integer(r"Refinery throughputs \(mbpd\):?\s*" + NOTE + r".{0,160}?Total\s*([\d,]+)", t)
    return {"margin": cur, "year_ago": yago, "throughput_kbd": tp}


def psx_pick(nums, fdate):
    """PSX's supplemental table lists quarters and year-to-date for two years. Until the
    February 2017 release the prior year came first; since then the current year does."""
    k = {1: 4, 2: 4, 3: 4, 4: 1, 5: 1, 6: 1, 7: 2, 8: 2, 9: 2, 10: 3, 11: 3, 12: 3}[int(fdate[5:7])]
    i = (5 + k - 1) if fdate < "2017-03-01" else (k - 1)
    return nums[i] if len(nums) == k + 6 else None


def parse_psx(t, fdate):
    m = re.search(r"Realized Refining Margins \(\$/BBL\).{0,600}?Worldwide ([\d.,\(\) -]+)", t)
    if not m:
        return None
    cur = psx_pick([num(x) for x in re.findall(N, m.group(1))], fdate)
    if cur is None:
        return None
    tp = None
    m = re.search(r"Worldwide[^.]{0,70}?Crude Oil Charge Input \(MB/D\)\s*[\d, ]+Total (?:Charge Input|Processed Inputs) \(MB/D\)\s*([\d, ]+)", t)
    if m:
        tp = psx_pick([float(x.replace(",", "")) for x in m.group(1).split()], fdate)
    return {"margin": cur, "year_ago": None, "throughput_kbd": tp}


def parse_dino(t, fdate):
    m = re.search(r"Consolidated Crude charge.{0,300}?Refinery throughput \(BPD\)\s*" + NOTE + r"([\d,]+)", t)
    if not m:
        return None
    seg = t[m.start():m.start() + 1500]
    cur, yago = two(r"(?:Adjusted r|R)efinery gross margin\s*" + NOTE, seg)
    if cur is None:
        return None
    return {"margin": cur, "year_ago": yago, "throughput_kbd": float(m.group(1).replace(",", "")) / 1000}


def parse_cvi(t, fdate):
    """From the Q2 2018 release: the table row 'Refining margin per total throughput barrel'
    (unadjusted). Before that CVR gave only 'Refining margin adjusted for FIFO impact per crude
    oil throughput barrel' in the text; the change of definition is marked in BREAKS."""
    cur, yago = two(r"Refining margin per total throughput barrel\s*" + NOTE, t)
    if cur is None:
        m = re.search(r"Refining margin per total throughput barrel was \$\s*(" + N + ")", t)
        cur = num(m.group(1)) if m else None
    if cur is None:
        m = re.search(r"Refining margin adjusted for FIFO impact per crude oil throughput barrel"
                      r"(?:, a non-GAAP financial measure,)? was \$\s*(" + N + ")", t)
        cur = num(m.group(1)) if m else None
    if cur is None:
        return None
    tp = integer(r"Total throughput\s*([\d,]+)", t)
    return {"margin": cur, "year_ago": yago, "throughput_kbd": tp / 1000 if tp else None}


def parse_dk(t, fdate):
    """Delek reports a margin per barrel for each refinery, not for the company. The figure
    used is the throughput-weighted average of the refinery lines 'X refining margin'
    (from 2023 'X refining production margin'), unadjusted: computed here, not reported.
    Two refineries until Q2 2017, four after the Alon merger (marked in BREAKS)."""
    seen = {}
    for m in re.finditer(r"(Tyler|El Dorado|Big Spring|Krotz Springs) refining (?:production )?margin(?:, excluding SREs)?\s*"
                         + NOTE + r"\$\s*(" + N + ")", t):
        seen.setdefault(m.group(1), num(m.group(2)))
    tps = [float(x.replace(",", "")) for x in re.findall(r"Total throughput\s*([\d,]{5,})", t)]
    if len(seen) < 2 or len(tps) < len(seen):
        return None
    w = tps[:len(seen)]
    return {"margin": round(sum(v * x for v, x in zip(seen.values(), w)) / sum(w), 2), "year_ago": None,
            "throughput_kbd": sum(w) / 1000}


def parse_parr(t, fdate):
    return None


PARSERS = {"PBF": parse_pbf, "VLO": parse_vlo, "MPC": parse_mpc, "PSX": parse_psx, "DINO": parse_dino,
           "CVI": parse_cvi, "DK": parse_dk, "PARR": parse_parr}
LINE = {
    "PBF": "Gross refining margin excluding special items, per barrel of throughput (company total)",
    "VLO": "Refining margin per barrel of throughput (refining segment)",
    "MPC": "Refining & Marketing margin per barrel of net refinery throughput (R&M gross margin per barrel before 2018)",
    "PSX": "Realized refining margin per barrel, worldwide",
    "DINO": "Refinery gross margin per produced barrel sold, consolidated (adjusted from 2023)",
    "CVI": "Petroleum segment refining margin per total throughput barrel",
    "DK": "Throughput-weighted average of the refinery-level refining (production) margins per barrel (computed, not reported)",
    "PARR": "not parsed",
}


def quarter_before(fdate):
    return (pd.Timestamp(fdate) - pd.offsets.QuarterEnd(1)).strftime("%Y-%m-%d")


def main():
    rows = []
    for tick, parser in PARSERS.items():
        ip = SEC / f"{tick}_index.json"
        if not ip.exists():
            print(tick, "no downloads")
            continue
        best = {}
        for r in json.loads(ip.read_text()):
            pe = quarter_before(r["filing_date"])
            days = (pd.Timestamp(r["filing_date"]) - pd.Timestamp(pe)).days
            if days < 12 or days > 80 or pe < "2014-09-30":   # an earnings release comes 2 to 11 weeks after quarter end
                continue
            if pe in best and best[pe]["release_date"] <= r["filing_date"] and best[pe]["margin"] is not None:
                continue
            res = parser(text_of(SEC / tick / r["file"]), r["filing_date"])
            if res and res["margin"] is not None:
                best[pe] = {"company": tick, "period_end": pe, **res, "release_date": r["filing_date"],
                            "source_url": r["url"], "line": LINE[tick]}
        got = sorted(best)
        if not got:
            print(tick, "nothing parsed")
            continue
        allq = [d.strftime("%Y-%m-%d") for d in pd.date_range(got[0], got[-1], freq="QE")]
        print(tick, len(got), "quarters", got[0], "..", got[-1], "| missing:", [q for q in allq if q not in best])
        prev = {}
        for pe in got:
            b = best[pe]
            ya = (pd.Timestamp(pe) - pd.offsets.QuarterEnd(4)).strftime("%Y-%m-%d")
            gap = ""
            if b.get("year_ago") is not None and ya in best:
                gap = round(b["year_ago"] - best[ya]["margin"], 2)
            b["restated_gap"] = gap
            rows.append(b)
    cols = ["company", "period_end", "margin", "throughput_kbd", "release_date", "year_ago", "restated_gap",
            "line", "source_url"]
    with open(HERE / "panel.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    p = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 500)
    print(p.pivot(index="period_end", columns="company", values="margin").to_string())
    print(p.pivot(index="period_end", columns="company", values="throughput_kbd").to_string())
    g = p[p["restated_gap"].astype(str).ne("")]
    g = g[g["restated_gap"].astype(float).abs() > 0.5]
    print("\nPrior-year column differs from what was reported a year earlier by more than $0.50:")
    print(g[["company", "period_end", "margin", "year_ago", "restated_gap"]].to_string())


if __name__ == "__main__":
    main()
