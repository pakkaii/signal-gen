"""Reads the yearly list pages: month reported, notice date (printed on the page and in the file name), link. Writes notices.csv. No figures."""
import csv, html, re, pathlib, datetime as dt, sys
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
R = {}
for y in range(2017, 2028):
    t = (H / f"data/list_{y}.html").read_text(encoding="utf-8")
    for m in re.finditer(r'<a[^>]*href="([^"]+\.pdf)"[^>]*>(.*?)</a>', t, re.S):
        x = re.sub(r"<[^>]+>|\s+", "", html.unescape(m[2]))
        before = re.sub(r"<[^>]+>", " ", t[max(0, m.start() - 600):m.start()])
        d = re.findall(r"(20\d\d)[./年-]\s*(\d{1,2})[./月-]\s*(\d{1,2})", before)
        k = re.search(r"(20\d\d)年(\d{1,2})月", x)
        fd = re.search(r"_(20\d{6})_", m[1])
        R.setdefault((f"{k[1]}-{int(k[2]):02d}" if k else "?" + x[:40]), []).append(("-".join(f"{int(v):02d}" for v in d[-1]) if d else "", fd[1] if fd else "", m[1], x))
w = csv.writer(open(H / "notices.csv", "w", newline="", encoding="utf-8")); w.writerow(["month", "notice_date", "date_in_file_name", "link"])
for k in sorted(R):
    for r in R[k]: w.writerow([k, *r[:3]])
    a = R[k][0]; print(k, a[0], a[1], len(R[k]), a[3] if "?" in k or len(R[k]) > 1 or "月次" not in a[3] else "")
