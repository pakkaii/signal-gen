"""Readers for the downloaded files (used by build_panel.py). Nothing here goes online."""
import html
import json
import pathlib
import re
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
sys.path.insert(0, str(HERE.parent / "f_korea_exporters"))
import pdftext  # noqa: E402  the small PDF text reader written for the Korean exporters test

MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
DE_MONTHS = {"januar": 1, "februar": 2, "märz": 3, "maerz": 3, "april": 4, "mai": 5, "juni": 6, "juli": 7, "august": 8,
             "september": 9, "oktober": 10, "november": 11, "dezember": 12}
NUM = r"\d{1,3}(?:,\d{3})*"


def page_text(path, sep=" "):
    b = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", b, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", sep, t))
    return re.sub(r"\s+", " ", t), b


def to_int(s):
    return int(re.sub(r"[^\d]", "", s))


# ------------------------------------------------------------------ ACEA
ACEA_NAMES = {"vw_group": r"(?:Volkswagen|VW) Group", "renault_group": r"Renault Group", "bmw_group": r"BMW Group",
              "tesla": r"Tesla", "market": r"(?:TOTAL MARKET|Total market|Total)"}


def _split_pair(s, pct):
    """'308,474 317,589' (possibly with stray spaces inside a number) -> (308474, 317589), checked against the % change."""
    z = s.replace(" ", "")
    best = None
    for i in range(1, len(z)):
        a, b = z[:i], z[i:]
        if re.fullmatch(NUM, a) and re.fullmatch(NUM, b):
            x, y = to_int(a), to_int(b)
            if y > 0:
                err = abs((x / y - 1) * 100 - pct)
                if best is None or err < best[0]:
                    best = (err, x, y)
    return best if best and best[0] < 0.2 else None


def acea_release(path):
    """One press-release PDF -> (date printed in the file or None, {name: (month, month_prev_year, ytd, ytd_prev_year)})
    for the widest geography in it (EU + EFTA + UK; the same countries as 'EU + EFTA' before 2020)."""
    t = pdftext.extract(str(path))
    t = t if isinstance(t, str) else "\n".join(t)
    t = re.sub(r"\s*\|\s*", " ", t)
    t = re.sub(r"\s+", " ", t)
    d = re.search(r"\b(\d{2})/(\d{2})/(20\d{2})\b", t)
    inner = pd.Timestamp(int(d.group(3)), int(d.group(2)), int(d.group(1))) if d else None
    out = {}
    pct = r"([+\-−–‐?]? ?\d[\d ]{0,3}\. ?\d)"
    sh = r"\d{1,2} ?\. ?\d"

    def num(x):
        x = x.replace(" ", "").replace("−", "-").replace("–", "-").replace("‐", "-").replace("?", "-")
        return float(x)
    for key, name in ACEA_NAMES.items():
        pat = re.compile(r"(?i:" + name + r")\s*\d?\s+" + sh + r"\s+" + sh + r"\s+([\d, ]{5,30}?)\s*" + pct + r"\s+" + sh + r"\s+" + sh +
                         r"\s+([\d, ]{5,30}?)\s*" + pct)
        best = None
        for m in pat.finditer(t):
            a = _split_pair(m.group(1), num(m.group(2)))
            b = _split_pair(m.group(3), num(m.group(4)))
            if a and b and (best is None or b[1] > best[2]):
                best = (a[1], a[2], b[1], b[2])
        if best:
            out[key] = best
    return inner, out


def acea_all():
    """All releases -> one row per (reference month, name). The publication date is the date printed in the PDF where
    there is one (several old posts link to a different month's file), otherwise the post's date."""
    posts = json.loads((DATA / "acea" / "_posts.json").read_text(encoding="utf-8"))
    rows = []
    for p in posts:
        for i in range(2):
            f = DATA / "acea" / ("%s_%s_%d.pdf" % (p["date"][:10], p["id"], i))
            if not f.exists():
                continue
            try:
                inner, got = acea_release(f)
            except Exception:
                continue
            pub = inner if inner is not None else pd.Timestamp(p["date"][:10])
            ref = (pub.replace(day=1) - pd.Timedelta(days=1)).replace(day=1)          # the month before publication
            for k, (m, mp, y, yp) in got.items():
                rows.append({"pub": pub, "ref_month": ref, "name": k, "month": m, "month_prev": mp, "ytd": y, "ytd_prev": yp,
                             "pub_from": "file" if inner is not None else "post", "url": p["pdfs"][i] if len(p["pdfs"]) > i else ""})
    d = pd.DataFrame(rows)
    return d.sort_values("pub").drop_duplicates(["ref_month", "name"], keep="first").reset_index(drop=True)


# ------------------------------------------------------------------ KBA
def kba_all():
    """Each monthly FZ 10 file -> rows (month, brand, total, bev, publication date)."""
    import openpyxl
    rows = []
    for f in sorted((DATA / "kba").glob("fz10_*.xls*")):
        y, m = int(f.stem.split("_")[1]), int(f.stem.split("_")[2])
        if f.suffix == ".xlsx":
            wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
            sheets = {w.title: list(w.iter_rows(values_only=True)) for w in wb.worksheets}
        else:
            import xlrd
            wb = xlrd.open_workbook(str(f))
            sheets = {sh.name: [sh.row_values(i) for i in range(sh.nrows)] for sh in wb.sheets()}
        pub = None
        for r in sheets.get("Impressum", []):
            if len(r) > 2 and r[1] and "ffentlichung" in str(r[1]):
                mm = re.match(r"(?:(\d{1,2})\.\s*)?([A-Za-zä]+)\s+(\d{4})", str(r[2]).strip())
                if mm and mm.group(2).lower() in DE_MONTHS:
                    pub = pd.Timestamp(int(mm.group(3)), DE_MONTHS[mm.group(2).lower()], int(mm.group(1) or 6))
        data = [v for k, v in sheets.items() if k.replace(" ", "").startswith("FZ10.1")]
        if not data:
            continue
        data = data[0]
        head = [i for i, r in enumerate(data) if any(c and str(c).strip() == "Marke" for c in r)][0]
        hrow = data[head]
        name_c = [i for i, c in enumerate(hrow) if c and str(c).strip() == "Marke"][0]
        tot_c = name_c + 2                                   # first figure column: all fuels, this month
        bev_c = None
        for hr in data[max(0, head - 2):head + 1]:           # the fuel names sit on the header row or the one above
            hit = [i for i, c in enumerate(hr) if c and "Elektro" in str(c) and "BEV" in str(c)]
            if hit:
                bev_c = hit[0]
        for r in data[head + 1:]:
            nm = str(r[name_c] or "").strip()
            if nm.endswith(" ZUSAMMEN") or nm.startswith("NEUZULASSUNGEN INSGESAMT"):
                def val(c):
                    v = r[c] if c is not None else None
                    return int(v) if isinstance(v, (int, float)) else 0
                rows.append({"month": pd.Timestamp(y, m, 1), "brand": nm.replace(" ZUSAMMEN", "").replace("NEUZULASSUNGEN INSGESAMT", "ALL"),
                             "total": val(tot_c), "bev": val(bev_c), "pub": pub or pd.Timestamp(y, m, 1) + pd.offsets.MonthBegin(1) + pd.Timedelta(days=5),
                             "pub_exact": pub is not None})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Finland
def fin_all():
    import itertools
    j = json.loads((DATA / "fin" / "first_registrations.json").read_text(encoding="utf-8"))
    cats = [list(j["dimension"][d]["category"]["label"].values()) for d in j["id"]]
    rows = []
    for combo, v in zip(itertools.product(*cats), j["value"]):
        mo = [c for c in combo if re.fullmatch(r"\d{4}M\d{2}", c)][0]
        fu = [c for c in combo if c in ("Total", "Electricity")][0]
        mk = [c for c in combo if c.endswith(" total")][0]
        rows.append({"month": pd.Timestamp(int(mo[:4]), int(mo[5:7]), 1), "brand": mk.replace(" total", "").upper(), "fuel": fu, "n": v or 0})
    d = pd.DataFrame(rows).pivot_table(index=["month", "brand"], columns="fuel", values="n").reset_index()
    d = d.rename(columns={"Total": "total", "Electricity": "bev"})
    d["brand"] = d.brand.replace({"PASSENGER CARS": "ALL"})
    return d


# ------------------------------------------------------------------ Tesla (SEC 8-K exhibit 99.1)
def tesla_reported():
    d = DATA / "sec" / "tesla"
    rows = []
    for p in sorted(d.glob("*.htm*")):
        if not re.search(r"ex-?99|exhibit99", p.name.lower()):
            continue
        t, _ = page_text(p)
        if "deliver" not in t.lower() or len(t) > 40000 or not re.search(r"Production (?:&|and) Deliveries|deliver", t[:600]):
            continue
        filed = pd.Timestamp(p.name[:10])
        q_end = (filed.replace(day=1) - pd.Timedelta(days=1))
        if q_end.month not in (3, 6, 9, 12):
            continue
        val = None
        m = re.search(r"Total\s+(\d{1,3},\d(?: ?\d){2})\s+(" + NUM + r")", t)
        if m:
            val = to_int(m.group(2))
        else:
            for pat in (r"[Dd]eliveries (?:totaled|grew to|were approximately|of approximately)\s+(" + NUM + ")",
                        r"delivered (?:approximately |just over |over |nearly )?(" + NUM + r")\s+vehicles"):
                m = re.search(pat, t)
                if m:
                    val = to_int(m.group(1))
                    break
        if val and val > 5000 and q_end >= pd.Timestamp("2018-01-01"):
            acc = p.name.split("_")[1]
            rows.append({"company": "tesla", "period_end": q_end.normalize(), "value": val, "release_date": filed,
                         "source_url": "https://www.sec.gov/Archives/edgar/data/1318605/%s/%s" % (acc.replace("-", ""), p.name.split("_", 2)[2]),
                         "note": "total deliveries, first release (table)" if re.search(r"Total\s+" + NUM, t) else "total deliveries, first release (sentence)"})
    return pd.DataFrame(rows).drop_duplicates("period_end", keep="first")


# ------------------------------------------------------------------ Volkswagen Group (press releases)
_PER = re.compile(r"(?:([A-Z][a-z]{2})[a-z]*\.?\s*[-–�]\s*)?([A-Z][a-z]{2})[a-z]*\.?\s*(\d{4})")


def _vw_periods(header):
    """Header text of the deliveries table -> list of (year, first month, last month), one per figure column."""
    h = header.replace("|", " ")
    out = []
    for m in _PER.finditer(h):
        a, b_, y = m.group(1), m.group(2).lower(), int(m.group(3))
        if b_ not in MONTHS or (a and a.lower() not in MONTHS):
            continue
        out.append((y, MONTHS[a.lower()] if a else MONTHS[b_], MONTHS[b_]))
    bare = re.findall(r"(?<![A-Za-z.] )(?<![A-Za-z.])\b(20\d{2})\b", re.sub(_PER, " ", h))
    if len(out) == 2 and len(bare) == 2 and out[0][2] == 12:          # 'Dec 2019 | Dec. 2018 | % | 2019 | 2018'
        out += [(int(bare[0]), 1, 12), (int(bare[1]), 1, 12)]
    return out


def vw_reported():
    """Western Europe deliveries. Each release has a table row 'Western Europe | period | same period last year | % |
    year to date | last year to date | %'; the header says which periods. A quarter is taken, in this order, from a
    quarter column, from differences of year-to-date figures, or from three monthly figures. The release that first
    made the quarter computable dates it; figures taken only from a later release's prior-year column have no first
    release date in the data (estimated as 12 days after quarter end and flagged)."""
    urls = {u.rsplit("-", 1)[-1]: u for u in json.loads((DATA / "vw" / "_urls.json").read_text())}
    val = {}        # (year, first month, last month) -> (value, release date, url, first-hand?)
    recs = []
    for f in sorted((DATA / "vw").glob("*.html")):
        t, raw = page_text(f, " | ")
        t = re.sub(r"(\s*\|\s*)+", " | ", t)
        d = re.search(r'"datePublished":"(\d{4}-\d{2}-\d{2})', raw)
        if d:
            recs.append((pd.Timestamp(d.group(1)), f, t))
    for pub, f, t in sorted(recs, key=lambda r: r[0]):
        for m in re.finditer(r"Western Europe \| (" + NUM + r") \| (" + NUM + r") \| [+-]? ?[\d.,]+ ?%? ?\|(?: (" + NUM + r") \| (" + NUM + r") \|)?", t):
            starts = [x.end() for x in re.finditer(r"by \| ?markets?|by markets?", t[:m.start()])]
            if not starts:
                continue
            per = _vw_periods(t[starts[-1]:m.start()].split("Europe")[0])
            nums = [to_int(g) for g in m.groups() if g]
            if len(per) < len(nums) or len(nums) not in (2, 4):
                continue
            for k, (pp, v) in enumerate(zip(per, nums)):
                first = k % 2 == 0
                if pp not in val or (first and not val[pp][3]):
                    val[pp] = (v, pub if first else pd.NaT, urls.get(f.stem, ""), first)
    rows = []
    for y in range(2014, 2027):
        for em in (3, 6, 9, 12):
            cands = []
            if (y, em - 2, em) in val:
                cands.append(val[(y, em - 2, em)])
            if em > 3 and (y, 1, em) in val and (y, 1, em - 3) in val:
                a, b_ = val[(y, 1, em)], val[(y, 1, em - 3)]
                cands.append((a[0] - b_[0], a[1], a[2], a[3]))
            ms = [val.get((y, k, k)) for k in (em - 2, em - 1, em)]
            if all(ms):
                cands.append((sum(x[0] for x in ms), ms[2][1], ms[2][2], all(x[3] for x in ms)))
            if not cands:
                continue
            c = sorted(cands, key=lambda x: (not x[3], pd.Timestamp.max if pd.isna(x[1]) else x[1]))[0]
            rows.append({"company": "vw", "period_end": pd.Timestamp(y, em, 1) + pd.offsets.MonthEnd(0), "value": c[0],
                         "release_date": c[1], "source_url": c[2],
                         "note": "Western Europe deliveries; " + ("first release" if c[3] and not pd.isna(c[1]) else
                                                                 "prior-year column of a later release (release date estimated)")})
    return pd.DataFrame(rows), val


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_rows", 500)
    what = sys.argv[1] if len(sys.argv) > 1 else "acea"
    if what == "acea":
        a = acea_all()
        w = a.pivot_table(index="ref_month", columns="name", values="month").astype("Int64")
        print(w.groupby(w.index.year).count().to_string())
        print(w.tail(4).to_string())
    elif what == "kba":
        k = kba_all()
        print(k[k.brand.isin(["TESLA", "VW", "BMW", "RENAULT", "POLESTAR", "ALL"])].pivot_table(index="month", columns="brand", values="total").to_string())
        print(k.groupby("month").agg(pub=("pub", "first"), exact=("pub_exact", "first")).tail(30).to_string())
        print(sorted(k.brand.unique()))
    elif what == "tesla":
        print(tesla_reported().drop(columns="source_url").to_string())
    elif what == "vw":
        r, ytd = vw_reported()
        print(r.drop(columns="source_url").to_string())
        print(sorted(k for k in ytd))
    elif what == "fin":
        f = fin_all()
        print(f[f.brand.isin(["TESLA", "ALL"])].tail(8).to_string())
