"""links.csv: one row per early notice and results release, with the page address and the PDF beside it (dates come from the documents)."""
import csv, glob, html, re
rows = {}
for f in sorted(glob.glob("data/pre/dpm_arch*.html") + glob.glob("data/pre/dpm_news.html") + glob.glob("data/arch/*.html")):
    s = open(f, encoding="utf8", errors="replace").read()
    A = [(m.start(), m.group(1), re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()) for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', s, re.S)]
    for i, (p, u, t) in enumerate(A):
        if len(t) < 25 or not re.search(r"news-releases/.{25,}|files/\d+", u): continue
        pdf = next((x[1] for x in A[i + 1:i + 4] if x[1].endswith(".pdf")), "")
        d = re.findall(r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d+, ?\d{4}", re.sub(r"<[^>]+>", " ", s[max(0, p - 500):p]))
        rows.setdefault(u, (d[-1] if d else "", re.sub(r"(?<!\d)(?!20[12]\d)\d[\d,.]{2,}", "#", t), pdf))
with open("data/links.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow(["date", "title", "page", "pdf"])
    for u, (d, t, p) in rows.items(): w.writerow([d, t, u, p])
K = [(d, t, u, p) for u, (d, t, p) in rows.items() if re.search(r"production|(quarter|annual|financial).*result|outlook|record", t, re.I)]
for d, t, u, p in K: print(d or "-", "|", t[:110], "|", p[-60:])
