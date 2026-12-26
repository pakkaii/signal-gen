"""Reads every saved Alberta drilling list (ST49) into data/notices.csv: one row per notice.
Columns: run (date the list was made), act (date and time of the activity), rig contractor, rig number,
activity type, well, licence. Exact repeats of a notice are dropped, keeping the earliest list."""
import csv
import datetime as dt
import io
import pathlib
import re
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
D = HERE / "data"
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def day(s):
    d, m, y = s.split()
    return dt.date(int(y), MON[m[:3].title()], int(d))


def texts(blob, tag):
    z = zipfile.ZipFile(io.BytesIO(blob))
    for n in sorted(z.namelist()):
        if n.lower().endswith(".zip"):
            yield from texts(z.read(n), tag + "/" + n)
        elif n.lower().endswith(".txt"):
            yield tag + "/" + n, z.read(n).decode("latin1")


rows, bad, files, noact = {}, [], 0, 0
for f in sorted((D / "aer").glob("*.zip")):
    for name, t in texts(f.read_bytes(), f.name):
        files += 1
        m = re.search(r"Run Date:\s*(\d\d \w{3} \d{4})", t)
        if not m:
            bad.append((name, "no run date"))
            continue
        run, cut = day(m.group(1)), None
        for line in t.splitlines():
            if re.match(r"-{10,}\s+-{10,}", line):
                cut = [(x.start(), x.end()) for x in re.finditer(r"-+", line)]
                continue
            if not re.match(r"\w\w/\d\d-\d\d-\d\d\d-\d\d[Ww]\d", line) or not cut:
                if re.search(r"\d\d \w{3} \d{4} \d\d:\d\d:\d\d [AP]M", line):
                    bad.append((name, line[:150]))
                continue
            c = [line[a:b].strip() for a, b in cut]
            m = re.match(r"(\d\d \w{3} \d{4}) (\d\d):(\d\d):\d\d ([AP])M", c[6])
            if not m or len(c) != 12:
                bad.append((name, line[:150]))
                continue
            h = int(m.group(2)) % 12 + (12 if m.group(4) == "P" else 0)
            act = dt.datetime.combine(day(m.group(1)), dt.time(h, int(m.group(3))))
            key = (act.isoformat(timespec="minutes"), c[4], c[5], c[11], c[0], c[2])
            rows[key] = min(rows.get(key, run), run)
with open(D / "notices.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.writer(g)
    w.writerow(["run", "act", "contractor", "rig", "type", "well", "licence"])
    for k, r in sorted(rows.items()):
        w.writerow([r, *k])
print("files", files, "notices", len(rows), "unread", len(bad))
for b in bad[:15]:
    print(b)
