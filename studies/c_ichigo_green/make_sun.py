"""Reads the 12 saved station pages into data/sun.csv (station, month, hours, mark) and lists the office's own red break lines since 2005."""
import csv, pathlib, re, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
ST = {47435: "Monbetsu", 47420: "Nemuro", 47417: "Obihiro", 47424: "Tomakomai", 47423: "Muroran", 47624: "Maebashi", 47940: "Nago",
      47891: "Takamatsu", 47887: "Matsuyama", 47829: "Miyakonojo", 47653: "Irago", 47784: "Yamaguchi"}
w = csv.writer(open(H / "data/sun.csv", "w", newline="", encoding="utf-8")); w.writerow(["station", "name", "month", "hours", "mark"])
for b, n in ST.items():
    t = (H / f"data/sun_{b}.html").read_text(encoding="utf-8")
    assert "日照時間" in t
    cls = collections.defaultdict(set); marks = []; last = None; c = 0
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        y = re.search(r">\s*(\d{4})\s*<", tr)
        td = re.findall(r'<td class="(data[^"]*)"[^>]*>(.*?)</td>', tr, re.S)
        if not y or len(td) < 12: continue
        for i, (k, v) in enumerate(td[:12], 1):
            v = re.sub(r"<[^>]+>|&nbsp;", "", v).strip()
            if int(y[1]) >= 2005:
                if not k.endswith("0_0_0_0"): cls[k].add(f"{y[1]}-{i:02d}")
                m = re.match(r"([\d.]+)\s*(.*)", v)
                if m:
                    w.writerow([b, n, f"{y[1]}-{i:02d}", m[1], m[2]]); c += 1; last = f"{y[1]}-{i:02d}"
                    if m[2]: marks.append(f"{y[1]}-{i:02d}{m[2]}")
                elif v: marks.append(f"{y[1]}-{i:02d}={v}")
    print(b, n, c, "last", last, "| marks", marks, "| lines", {k: sorted(v)[:14] for k, v in cls.items()})
