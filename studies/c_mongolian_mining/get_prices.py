"""Downloads the price pages: one address at a time, 10 seconds apart, stops for good at the first refusal; can be re-run."""
import csv, re, sys, net
R = list(csv.DictReader(open(net.HERE / "price_pages.csv", encoding="utf-8")))
have = {(r["month"], r["ten_days"]) for r in R}
want = []
for r in R:
    m, d = r["month"], r["ten_days"]
    if m >= "202201" and d == "2" and (m, "3") in have and (m, "1") in have:
        continue                       # the page for the last ten days also prints the middle price
    want.append(r)
want.sort(key=lambda r: ("2020" <= r["month"][:4] <= "2022", r["month"]))
for r in want:
    dest = net.DATA / "prices" / f"p_{r['month']}_{r['ten_days']}.html"
    if r["kind"].startswith("State"):
        n = re.search(r"/gov/(\d{6})/(\d\d)/(\d+)/", r["address"])
        t = open(net.DATA / "prices" / f"app_{n[1]}{n[2]}_{n[3]}.html", encoding="utf-8", errors="replace").read()
        body = t.split('id="articleins"')[1].split("</article>")[0]
        img = re.findall(r'<img src="([^"]+)"', body)
        if not img:
            print(r["month"], r["ten_days"], "no picture", flush=True)
            continue
        url, dest = img[0], dest.with_suffix(".jpg")
    else:
        url = r["address"]
    s, h, b = net.fetch(url, dest)
    print(r["month"], r["ten_days"], s, len(b), flush=True)
    if s == 404:
        continue
    if s != 200:
        sys.exit("refused or failed: stop")
print("finished")
