"""Electricity by province from 0686's quarterly notices -> data/notices.csv: notice, date, province, held (subs | other), capacity, quarter, year to date.
Notices before 2017 do not split subsidiaries from associates; make_notices keeps the printed row and SHARE gives the subsidiaries' part (see frozen_choices.json)."""
import csv, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
TOK = r"(?:\(?-?\d[\d,]*(?:\.\d+)?\)?|[–—-])"
num = lambda t: 0.0 if t in "–—-" else float(t.replace(",", ""))
def rows(text):
    """yields (held, block, province, tokens); held "none" when the notice has no split; a block ends with its own sub-total"""
    held, blk, last = "none", 0, None
    text = text.replace("\ufffe", "").replace("\uffff", "").replace("–––", " – – –").replace("––", " – –").replace("——", " – –")
    text = re.sub(r"held by\s+the\s+", "held by the ", text)
    for l in (re.sub(r"\s+", " ", re.sub(r"\(\d\)", " ", x)).strip(" *") for x in text.split("\n")):
        l = re.sub(r"^\(?i+\) ", "", l)
        m = re.match(r"(?:I{1,3}\. )?(?:Solar p|P)ower plants? held by (.*)", l)
        if m: held = "subs" if "subsidiar" in l else "other"; blk += 1; continue
        if re.match(r"(?:I{1,3}\. )?(Total|Surplus) capacity on-grid", l):
            blk += 1; held = "subs" if held == "none" else held; continue
        if re.match(r"(Notes?|Shareholders)", l) and last: break
        m = re.match(rf"([A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)?|TOTAL|Total|Sub-?total|Grand Total|China no partition|China \(no partition\))?(?: Province)?(?:, ?(?:China|PRC))?[ ,]*((?:{TOK} ?){{3,}})$", l)
        if not m: continue
        t = re.findall(TOK, m[2]); name = m[1]
        if name is None:
            if last is None or last.lower().replace("-", "") in ("total", "subtotal"): continue
            name = last                                        # wind row printed under the solar row of the same province
        if name.split()[0] in ("Hong", "As", "For", "Ended"): continue
        last = name; yield held, blk, name, [num(x) for x in t]
if __name__ == "__main__":
    meta = {r["name"]: r for r in csv.DictReader(open(H / "documents.csv", encoding="utf8"))}
    out = []
    for n, r in meta.items():
        if r["company"] != "beh" or r["kind"] != "notice": continue
        p = H / "data/txt" / (n + ".txt")
        if not p.exists(): continue
        s, tot, bad, blk = {}, {}, [], 0.0
        for held, b, name, t in rows(p.read_text(encoding="utf8")):
            back = 3 if r["period"][:4] == "2014" else 4
            k = name.lower().replace("-", "")
            if len(t) < back: bad.append(f"short {name} {t}"); continue
            cap, q, y = t[-back], t[-2], t[-1]
            if k in ("total", "grand total", "grand") and abs(y - sum(s.values())) < 10: tot["all"] = y; continue
            if k in ("subtotal", "total", "grand total"):
                if abs(y - blk) > 5 and abs(y - s.get(held, 0)) > 5: bad.append(f"{name} printed {y:.0f} rows {blk:.0f}")
                blk = 0.0; continue
            s[held] = s.get(held, 0) + y; blk += y
            out.append([n, r["period"], r["date"], {"United Kingdom": "UK", "Xizang": "Tibet"}.get(name.replace(" Province", ""), name.replace(" Province", "")), held, cap, q, y])
        print(n, r["date"], {k: round(v) for k, v in s.items()}, "total ok" if "all" in tot else "TOTAL NOT MATCHED", "; ".join(bad))
    with open(H / "data/notices.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(["name", "period", "date", "province", "held", "capacity", "quarter", "ytd"]); w.writerows(out)
