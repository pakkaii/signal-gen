"""Samyang Foods investor-relations slide decks (PDF) from the company's own notice board
(robots.txt allows all). Saves data/samyang/<seq>_<n>.pdf and data/samyang_posts.json.
Run: .venv/Scripts/python -I studies/f_korea_exporters/get_samyang.py"""
import html
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
D = HERE / "data" / "samyang"
D.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}
BASE = "https://www.samyangfoods.com"


def get(u, binary=False):
    raw = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
    return raw if binary else raw.decode("utf-8", "ignore")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    posts = []
    for p in (1, 2, 3):
        s = get(f"{BASE}/kor/ir/list.do?pageIndex={p}&pageUnit=30")
        for seq, title, date in re.findall(r"fnView\('./view.do', (\d+)\)[^>]*>([^<]*)</a>\s*</td>\s*<td>([\d.]+)", s):
            title = html.unescape(title)
            if "IR" in title and "자료" in title:
                posts.append({"seq": seq, "title": title, "date": date.replace(".", "-")})
        time.sleep(1)
    for post in posts:
        v = get(f"{BASE}/kor/ir/view.do?seq={post['seq']}")
        files = re.findall(r"downloadFile\('([^']+)', '([^']+)'\)", v)
        post["files"] = []
        for i, (path, name) in enumerate(files):
            f = D / f"{post['seq']}_{i}.pdf"
            post["files"].append({"url": BASE + path, "name": name, "local": f.name})
            if not f.exists() and path.lower().endswith(".pdf"):
                f.write_bytes(get(BASE + urllib.parse.quote(path), binary=True))
                time.sleep(1)
        print(post["date"], post["title"], [x["name"] for x in post["files"]])
        time.sleep(1)
    (HERE / "data" / "samyang_posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
