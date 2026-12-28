"""Saves Bonava's own quarterly reports from www.bonava.com: list pages -> report page -> the PDF that page links to.
No address is guessed. Can be stopped and started again. Ends for good at the first refusal or time-out.
Page addresses are logged as [report 2019Q2] because some of them hold a headline."""
import html, json, re, sys
from net import fetch, DATA
B = "https://www.bonava.com"
rows = {}
for p in range(9):
    t = (DATA / f"list_{p}.html").read_text(encoding="utf-8")
    for d, a, title in re.findall(r'<time datetime="([\d-]{10})T[^"]*">.*?<a href="(/en/investors/reports-and-presentations/[^"]+)"><span>(.*?)</span>', t, re.S):
        y, m = int(d[:4]), int(d[5:7])
        low = (title + " " + a).lower()
        if "annual" in low and "year-end" not in low and "year end" not in low:
            continue
        q = {1: 4, 2: 4, 4: 1, 5: 1, 7: 2, 8: 2, 10: 3, 11: 3}.get(m)
        if q is None:
            print("month not understood", d); continue
        per = f"{y - (q == 4)}Q{q}"
        rows.setdefault(per, []).append((d, a))
want = [f"{y}Q{q}" for y in list(range(2016, 2020)) + list(range(2022, 2027)) for q in (1, 2, 3, 4)
        if (y, q) >= (2016, 1) and (y, q) <= (2026, 3) and not (y == 2022 and q < 3)]
idx = {}
for per in want:
    if per not in rows:
        print(per, "NOT LISTED"); continue
    if len(rows[per]) > 1:
        print(per, "more than one:", [r[0] for r in rows[per]])
    d, a = rows[per][-1]
    idx[per] = {"released": d, "n": len(rows[per])}
    if "--list" in sys.argv:
        print(per, d, len(rows[per])); continue
    s, h, b = fetch(B + a, DATA / "pages" / f"{per}.html", log_as=B + f"/en/investors/reports-and-presentations/[report {per}]")
    if s != 200:
        sys.exit(f"STOP {per} page {s}")
    t = b.decode("utf-8", "replace")
    links = [html.unescape(x) for x in re.findall(r'href="([^"]+\.pdf[^"]*)"', t)]
    main = [x for x in dict.fromkeys(links) if "/pr/" in x and "present" not in x.lower()]
    idx[per]["links"] = list(dict.fromkeys(links))
    if not main:
        print(per, "no report link on the page"); continue
    u = main[0] if main[0].startswith("http") else B + main[0]
    if not u.startswith(B + "/"):
        print(per, "report sits on another host, left alone:", u.split("/")[2]); continue
    s, h, b = fetch(u, DATA / "reports" / f"{per}.pdf", log_as=re.sub(r"[?].*", "", u))
    print(per, d, s, len(b), flush=True)
    if s != 200:
        sys.exit(f"STOP {per} pdf {s}")
(DATA / "report_index.json").write_text(json.dumps(idx, indent=1), encoding="utf-8")
