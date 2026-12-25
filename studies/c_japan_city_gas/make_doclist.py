"""Lists Osaka Gas's results slides ('slides') and figure tables ('detail') per release from its own archive pages."""
import csv, glob, re, unicodedata
rows = []
for f in sorted(glob.glob("data/og_idx_*.html")) + ["data/og_earn.html"]:
    t = re.sub(r"(?s)<(script|style).*?</\1>", "", open(f, encoding="utf-8").read())
    for h, x in re.findall(r'(?s)<a[^>]*href="([^"]+\.pdf)"[^>]*>(.*?)</a>', t):
        if "/ir/library/earnings/" not in h: continue
        x = unicodedata.normalize("NFKC", re.sub(r"\s+", "", re.sub("<.*?>", "", x)))
        m = re.search(r"afieldfile/(\d{4}/\d\d/\d\d)/([^/]+)$", h)
        name = m[2]
        d = re.search(r"(20\d{6}|\d{6})", name)
        d = d[1] if d else {"0131_2_1.pdf": "20180131", "0131_4_1.pdf": "20180131", "0131_1_1.pdf": "20180131", "0131_3_2.pdf": "20180131"}.get(name, "")
        if len(d) == 6: d = "20" + d
        if name.startswith("1204"): d = "20120426"
        if name in ("supple_1.pdf", "12102Qnotes_1.pdf"): d = "20121029"
        if name == "20251031_5.pdf": d = "20241031"
        if name == "170201_3_3.pdf": d = "20170131"
        kind = "tanshin" if "決算短信" in x else "detail" if "数値詳細" in x else "notes" if ("解説" in x or "スクリプト" in x) else "qa" if "Q&A" in x else "slides" if "プレゼン" in x else "other"
        rows.append([d, kind, m[1].replace("/", "-"), x, "https://www.daigasgroup.com" + h, f"og/{d}_{kind}.pdf"])
rows.sort()
csv.writer(open("doclist.csv", "w", newline="", encoding="utf-8")).writerows([["release", "kind", "file_dated", "label", "url", "saved"]] + rows)
print(len(rows), len({r[0] for r in rows}))
from collections import Counter
c = Counter((r[0], r[1]) for r in rows); print([k for k, v in c.items() if v > 1])
for d in sorted({r[0] for r in rows}): print(d, sorted(r[1] for r in rows if r[0] == d), end="; ")
