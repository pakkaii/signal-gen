"""PRIO's monthly operating notes and quarterly results releases named in data/catalogue.json. Files go to data/ (local).
One request at a time, 10 s apart over all file hosts; stops for good at the first refusal. Can be started again."""
import re, sys
from net import fetch, DATA
from listing import M
MON = {m: i + 1 for i, m in enumerate("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split())}
notes, rel = {}, {}
for d in M:
    t = (d.get("file_title") or d["file_name_original"] or "").lower()
    m = re.search(r"dados operacionais.*?(" + "|".join(MON) + r")\D*(\d{4}|\d\d)\b", t)
    if m: notes.setdefault("%d-%02d" % (int(m[2]) % 100 + 2000, MON[m[1]]), []).append(d["file_url"])
    if d["category_internal_name"] == "central-release-resultados-trimestrais": rel.setdefault(f"{d['file_year']}Q{d['file_quarter']}", []).append(d["file_url"])
if __name__ == "__main__":
    # the note of each quarter's last month lists every month of the year so far; 2020-10 and 2022-04 stand in for missing ones
    need = lambda k: k <= "2019-12" or (k[-2:] in ("03", "06", "09", "12") and k <= "2026-09") or k in ("2020-10", "2022-04")
    want = [("notes", k, u) for k, us in sorted(notes.items()) for u in us if need(k)]
    want += [("releases", k, u) for k, us in sorted(rel.items()) for u in us if "2016Q1" <= k]
    first = [("notes", k) for k in ("2018-12", "2020-01", "2019-05", "2024-03", "2026-09")] + [("releases", k) for k in ("2017Q4", "2019Q3", "2024Q1", "2026Q3", "2023Q4", "2018Q4")]
    want.sort(key=lambda w: (w[:2] not in first, w[1][:4] in ("2020", "2021"), w[0], w[1]))      # layouts of a few documents first
    print(len(want))
    if "--list" in sys.argv: print([k for _, k, _ in want]); sys.exit()
    seen = {}
    for a, k, u in want:
        n = seen[(a, k)] = seen.get((a, k), 0) + 1
        s, _, b = fetch(u, DATA / a / f"{k}{'' if n == 1 else '_%d' % n}.pdf")
        if s != 200 or b[:4] != b"%PDF": print(k, s, b[:60], flush=True)
        if s in (401, 403, 418, 429) or isinstance(s, str): sys.exit("stopped")
    print("done", flush=True)
