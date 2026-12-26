"""Reads the saved KOBIS pages: monthly national takings and tickets, and per sampled day CGV's own-site
showings, all CGV showings and all showings. Writes data/month.csv and data/days.csv (kept local) and
signal_sha256.txt (their fingerprints)."""
import csv, hashlib, html, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def cells(t): return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", c))).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", t, re.S)]
n = lambda s: int(s.replace(",", ""))
M = {}
for f in sorted((D / "month").glob("*.html")):
    for r in re.findall(r"<tr.*?</tr>", f.read_text("utf-8"), re.S):
        c = cells(r)
        if c and re.fullmatch(r"20\d\d-\d\d", c[0]): M[c[0]] = (n(c[13]), n(c[14]))     # last two columns: all films, won and tickets
        elif c and "-" in c[0] and len(c) > 10: print("odd row", f.name, len(c), c[0])
rows = []
for f in sorted((D / "chain").glob("*.html")):
    t = f.read_text("utf-8")
    for m in re.finditer(r"<h4>(\d{4})년 (\d\d)월 (\d\d)일", t):
        body = t[m.end():]; e = re.search(r"</table>", body); body = body[:e.start()]
        R = [cells(r) for r in re.findall(r"<tr.*?</tr>", body, re.S)]; i = next((k for k, c in enumerate(R) if "CGV" in c), None)
        if i is None: print("no table", f.name, m.groups()); continue
        own = n(R[i][R[i].index("직영") + 2]); fr = n(R[i + 1][2]); tot = n(R[i + 2][2]); j = next(c for c in R[i:] if c and c[0] == "전체"); al = n(j[2])
        if own + fr != tot: print("sum does not fit", f.name, m.groups(), own, fr, tot)
        rows.append(["-".join(m.groups()), own, tot, al])
rows.sort()
for name, head, data in (("month.csv", ["month", "won", "tickets"], [[k, *v] for k, v in sorted(M.items())]), ("days.csv", ["day", "cgv_own", "cgv_all", "all"], rows)):
    with open(D / name, "w", newline="", encoding="utf-8") as g: w = csv.writer(g); w.writerow(head); w.writerows(data)
(H / "signal_sha256.txt").write_text("".join(f"{x} {hashlib.sha256((D / x).read_bytes()).hexdigest()}\n" for x in ("month.csv", "days.csv")), "utf-8", newline="\n")
print(len(M), "months", min(M), max(M), "|", len(rows), "days", rows[0][0], rows[-1][0])
