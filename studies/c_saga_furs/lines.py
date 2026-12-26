"""Prints, for each saved auction notice, the sentences that mention sales value, pelt numbers or turnover."""
import glob, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from text import body
sys.stdout.reconfigure(encoding="utf-8")
a, b = sys.argv[1], sys.argv[2]
for f in sorted(glob.glob("data/cis/signal/*.html")):
    d = pathlib.Path(f).name
    if not a <= d < b: continue
    t = body(f); i = t.find("Report this content"); t = t[i+20:]; t = t[:t.find("©Cision")]
    print("\n##", d, "|", body(f).strip().splitlines()[0][:110])
    for s in re.split(r"(?<=[a-zäö%)])\.\s|\n", t):
        if re.search(r"(?i)myynnin arv|välitysmyyn|kokonaismyyn|liikevaih|miljoon\w* euro|\d[\d. ]*(?:miljoon\w*)?\s*[\w®\- ]{0,40}nahkaa|tarjo|hintataso\w* (?:nous|lask|vahv)", s): print("  -", s.strip()[:420])
