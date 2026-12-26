"""Lists Kid's report files with their titles, from the saved reports page -> kid_links.json"""
import html, json, re
t = open("data/kid/reports.html", encoding="utf-8").read()
out = {}
for m in re.finditer(r'href="(/files/[0-9a-f]+\.pdf)"', t):
    a = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", "<" + t[m.end():m.end() + 600]))).strip()
    out[m.group(1)] = a.split("( PDF")[0].strip(" ,")
Q = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}
rep = {}
for u, a in out.items():
    k = re.match(r"(Report|Presentation) , (\w+) quarter (\d{4})", a)
    key = f"{k[1].lower()}_{k[3]}Q{Q[k[2]]}" if k else a
    rep[key] = "https://investor.kid.no" + u
json.dump(rep, open("kid_links.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(len(rep), [k for k in rep if not k.startswith(("report_", "pres"))])
