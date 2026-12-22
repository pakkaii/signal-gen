"""Download Atlas Honda's own reports (list saved by the scout). Run from the project root.
Copies the five already on disk; asks the site only for the rest. Stops at the first refusal."""
import pathlib
import re
import shutil
import sys
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import net  # noqa: E402

SCOUT = HERE.parent / "idea_scout" / "data" / "scoutE"
SKIP = re.compile(r"sustainability|BCR", re.I)


def main():
    text = "".join((SCOUT / n).read_text(encoding="utf-8", errors="replace") for n in ("ah_pages.xml", "ah_fin.html"))
    urls = sorted(set(re.findall(r'https?://www\.atlashonda\.com\.pk/[^"<> ]*\.pdf', text)))
    urls = [u for u in urls if not SKIP.search(u)]
    print(len(urls), "reports wanted", flush=True)
    for u in urls:
        ym = "_".join(u.split("/uploads/")[1].split("/")[:2])
        name = re.sub(r"[^A-Za-z0-9._-]+", "-", u.rsplit("/", 1)[1])
        dest = net.DATA / f"{ym}_{name}"
        have = SCOUT / ("ah_" + u.rsplit("/", 1)[1])
        if have.exists() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(have, dest)
            print("copied", dest.name, flush=True)
            continue
        p = urllib.parse.urlsplit(u)
        s, h, b = net.fetch(urllib.parse.urlunsplit(p._replace(path=urllib.parse.quote(p.path))), dest)
        print(s, len(b), dest.name, flush=True)
        if s in (401, 403, 429) or (s == 200 and not b.startswith(b"%PDF")):
            print("STOP: refused or not a PDF", flush=True)
            if s == 200:
                dest.unlink()
            return


main()
