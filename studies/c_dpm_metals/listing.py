"""Lists dated release links of the saved archive pages; digits of three or more figures in titles masked."""
import glob, html, re, sys
sys.stdout.reconfigure(encoding="utf-8")
seen = {}
for f in sorted(glob.glob("data/pre/dpm_arch*.html") + glob.glob("data/pre/dpm_news.html") + glob.glob("data/arch/*.html")):
    s = open(f, encoding="utf8", errors="replace").read()
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', s, re.S):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        if re.search(r"news-releases/.+|files/\d+", m.group(1)) and len(t) > 15: seen.setdefault(m.group(1), (f[-12:], t, s[max(0, m.start() - 300):m.start()]))
if __name__ == "__main__":
    for u, (f, t, c) in seen.items():
        t2 = re.sub(r"(?<!\d)(?!20[12]\d)\d[\d,.]{2,}", "#", t)
        d = re.findall(r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d+, ?\d{4}", re.sub(r"<[^>]+>", " ", c))
        if re.search(r"quarter|result|guidance|outlook|production", t2, re.I): print(f, d[-1:] , t2[:150], u[-60:])
