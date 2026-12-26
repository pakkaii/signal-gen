"""Bolan Castings' own accounts, from the links on its two pages (quarterly statements, annual reports).
Files opened earlier today or on 22 December by the idea scouts are copied from their folder, not asked for again.
One request at a time, 10 s or more apart, the two spellings of the host counted as one. Any refusal stops the run."""
import pathlib, re, shutil, time
import net
H = pathlib.Path(__file__).resolve().parent
S = H.parent / "idea_scout/data"
OLD = {"2007Q3": "round8_check_pk/b_sep07", "2008Q4": "round8_check_pk/b_dec08", "2010Q1": "round8_check_pk/b_mar10",
       "2012Q1": "round8_check_pk/b_mar12", "2014Q1": "round8_check_pk/b_mar14", "2016Q1": "round8_check_pk/b_mar16",
       "2019Q1": "round8_check_pk/b_mar19", "2024Q4": "round8_check_pk/b_dec24", "2026Q1": "round8_check_pk/b_mar26",
       "2009Q2": "round8_check_pk/b_ar09", "2011Q2": "round8_check_pk/b_ar11", "2012Q2": "round8_check_pk/b_ar12",
       "2013Q2": "round8_check_pk/b_ar13", "2015Q2": "round8_check_pk/b_ar15", "2019Q2": "round8_check_pk/b_ar19",
       "2025Q2": "round8_check_pk/b_ar25", "2014Q3": "scoutE/bc_sep-14", "2014Q4": "scoutE/bc_dec_14",
       "2016Q3": "scoutE/bc_sep-16", "2016Q4": "scoutE/bc_Dec-16", "2018Q3": "scoutE/bc_sep-18", "2018Q4": "scoutE/bc_Dec-18",
       "2015Q3": "round8_A/bcl_sep15", "2026Q3": "round8_A/bcl_sep26"}


def links():
    out = {}
    for f in ("bc_q.html", "bcl_ar.html"):
        for u in re.findall(r'href="([^"]+\.pdf)"', (H / "data" / f).read_text("utf8", "replace")):
            m = re.search(r"accounts-\d\d-\d\d/(?:sep-09/)?(sep|dec|mar)[-_](\d\d)|/(sep|dec|mar)[-_](\d\d)\.pdf|Accounts-(March)-20(\d\d)", u, re.I)
            a = re.search(r"AR20(\d\d)\.pdf|final_accounts_(\d\d)\.pdf|annual-(\d\d)\.pdf", u)
            if a:
                q = f"20{next(g for g in a.groups() if g)}Q2"
            elif m:
                g = [x for x in m.groups() if x]
                q = f"20{g[1]}Q" + {"mar": "1", "sep": "3", "dec": "4"}[g[0][:3].lower()]
            else:
                raise SystemExit("no quarter in " + u)
            out.setdefault(q, u)
    return dict(sorted(out.items()))


if __name__ == "__main__":
    L = links(); print(len(L), "links", list(L)[0], list(L)[-1])
    (H / "data/reports").mkdir(parents=True, exist_ok=True)
    for q, u in L.items():
        d = H / f"data/reports/{q}.pdf"
        if d.exists() and d.stat().st_size: continue
        if q in OLD and (S / (OLD[q] + ".pdf")).exists():
            shutil.copy2(S / (OLD[q] + ".pdf"), d); print(q, "copied"); continue
        s, h, b = net.fetch(u, d); print(q, s, len(b), h.get("Last-Modified", ""), flush=True)
        if s != 200 and s != 404: raise SystemExit("stopped at " + str(s))
        if b and b[:4] != b"%PDF": print("   not a pdf")
        time.sleep(10)
