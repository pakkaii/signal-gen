"""Lists dated items (date, link, title) on USS's IR news pages saved in data/."""
import html
import pathlib
import re

D = pathlib.Path(__file__).resolve().parent / "data"


def items(pattern="*news*.html"):
    for f in sorted(D.glob(pattern)):
        t = f.read_text(encoding="utf-8", errors="replace")
        x = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>', r" [\1] ", t)
        x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)))
        parts = re.split(r"(20\d\d[/.]\d\d[/.]\d\d)", x)
        for d, body in zip(parts[1::2], parts[2::2]):
            m = re.search(r"\[([^\]]+)\] ?(.{0,170})", body)
            if m:
                yield f.name, d.replace(".", "/"), m[1], m[2].strip()


if __name__ == "__main__":
    for i in items():
        print(*i, sep=" | ")
