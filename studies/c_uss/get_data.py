"""Downloads USS's own pages and files into data/ (skips what is there).
Usage: .venv/Scripts/python -I -X utf8 studies/c_uss/get_data.py index | files LISTFILE | url URL NAME"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from net import fetch, DATA  # noqa: E402

B = "https://www.ussnet.co.jp"


def get(path, name=None):
    url = path if path.startswith("http") else B + path
    name = name or re.sub(r"[^A-Za-z0-9._-]+", "_", url.split("ussnet.co.jp/", 1)[1])
    s, h, b = fetch(url, DATA / name)
    lm = next((v for k, v in h.items() if k.lower() == "last-modified"), "")
    print(s, len(b), name, lm, flush=True)
    if s in (401, 403, 429):
        raise SystemExit("refused; stopping")
    return s, b


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "index":
        get("/en/ir/library/fr/index.html")
        for y in range(2013, 2027):
            get(f"/en/ir/library/monthly/{y}/index.html")
        for y in (2026, 2025, 2024, 2023, 2022):
            get(f"/en/ir/news/{y}/index.html")
        get("/en/ir/news/archive/2021/index.html")
    elif cmd == "files":
        for line in open(sys.argv[2], encoding="utf-8"):
            if line.strip():
                get(*line.split())
    elif cmd == "url":
        get(*sys.argv[2:])
