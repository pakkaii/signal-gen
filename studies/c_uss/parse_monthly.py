"""Reads the saved monthly pages. Compares each month's figure on its own year's page with the
'previous FY' column of the next year's page, and the months' sum with the printed total."""
import pathlib
import re

D = pathlib.Path(__file__).resolve().parent / "data"
MON = {"Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12, "Jan": 1, "Feb": 2, "Mar": 3}


def rows(path):
    t = path.read_text(encoding="utf-8")
    for r in re.findall(r"<tr.*?</tr>", t, re.S):
        c = [" ".join(re.sub(r"<[^>]+>", " ", x).split()) for x in re.findall(r"<t[hd].*?</t[hd]>", r, re.S)]
        if c and (c[0][:3] in MON or c[0] == "Total") and len(c) >= 12:
            yield c


def num(x):
    x = x.replace(",", "").replace("*", "")
    return int(x) if x.isdigit() else None


def load():
    own, prior, tot, ptot = {}, {}, {}, {}
    files = {y: D / f"en_ir_library_monthly_{y}_index.html" for y in range(2013, 2027)}
    files[2027] = D / "en_ir_library_monthly_index.html"
    for fy, f in files.items():
        if not f.exists():
            continue
        for c in rows(f):
            v = (num(c[3]), num(c[6]))
            p = (num(c[4]), num(c[7]))
            if c[0] == "Total":
                tot[fy], ptot[fy - 1] = v, p
            else:
                m = MON[c[0][:3]]
                y = fy - 1 if m >= 4 else fy
                own[f"{y}-{m:02d}"] = v + (fy,)
                prior[f"{y - 1}-{m:02d}"] = p
    return own, prior, tot, ptot


if __name__ == "__main__":
    own, prior, tot, ptot = load()
    for k in sorted(own):
        if None in own[k]:
            print("blank", k, own[k])
        if k in prior and prior[k] != own[k][:2] and None not in prior[k]:
            print("later page differs", k, own[k][:2], prior[k])
    for fy in tot:
        s = [sum(v[i] or 0 for v in own.values() if v[2] == fy) for i in (0, 1)]
        print(fy, tot[fy], s, "OK" if tuple(s) == tot[fy] else "DIFF", ptot.get(fy))
