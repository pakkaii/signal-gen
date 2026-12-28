"""First check, before any rule: which hydro codes stand in the meter files, under which owner, and is every hour there?
Prints counts of hours and zero hours only, never an amount of power."""
import calendar, collections, csv, datetime as dt, glob, gzip, re, sys
SEL = {"BIG", "BRA", "BOW1", "OMRH", "CHIN", "ICP1", "RYMD", "TAY1", "DKSN", "BLYR", "STMY", "WTRN"}
def rows(path):
    day = hours = None
    for r in csv.reader(gzip.open(path, "rt", encoding="utf-8")):
        if len(r) == 1:
            try: day = dt.datetime.strptime(r[0].strip().rstrip("."), "%B %d, %Y").date()
            except ValueError: pass
        elif len(r) > 20 and r[2] in SEL: yield day, r[0], r[1], r[2], r[3:]
if __name__ == "__main__":
    own, bad = {}, []
    for f in sorted(glob.glob("data/aeso/vol_*.csv.gz")):
        y, m = int(f[-14:-10]), int(f[-9:-7]); full, zero, seen, dup = collections.Counter(), collections.Counter(), {}, 0
        for day, o, t, c, v in rows(f):
            own.setdefault((c, o, t), []).append(f"{y}-{m:02d}")
            for i, x in enumerate(v):
                if x.strip() in ("", "-"): continue
                if (c, day, i) in seen: dup += 1
                seen[(c, day, i)] = 1; full[c] += 1; zero[c] += float(x) == 0
        need = calendar.monthrange(y, m)[1] * 24 + {3: -1, 11: 1}.get(m, 0)
        w = [f"{c}:{full[c]}/{need}" for c in ("BIG", "BRA", "BOW1") if full[c] != need]
        print(f"{y}-{m:02d}", "hours missing " + " ".join(w) if w else "all hours", "| double", dup, "| zero hours", {c: zero[c] for c in ("BIG", "BRA", "BOW1")}, "| others present", sum(full[c] > 0 for c in SEL) - 3)
    for k, v in sorted(own.items()): print(k, v[0], "to", v[-1], len(set(v)), "months")
