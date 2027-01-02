"""look.py NAMEPART REGEX [lines after]: prints matching lines of data/texts with every digit hidden (years from 1990 to 2029 stay readable)."""
import pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); H = pathlib.Path(__file__).resolve().parent / "data/texts"; k = int(sys.argv[3]) if len(sys.argv) > 3 else 0
hide = lambda l: "".join(x if re.fullmatch(r"(199|200|201|202)\d", x) else re.sub(r"\d", "#", x) for x in re.split(r"(?<![\d.,])((?:19|20)\d\d)(?![\d.,]*\d)", l))
for f in sorted(H.glob("*.txt")):
    if not re.search(sys.argv[1], f.name): continue
    print("##", f.name); page = 0; L = f.read_text(encoding="utf-8").splitlines(); show = -1
    for i, l in enumerate(L):
        if l.startswith("=== page"): page = l[9:]
        if re.search(sys.argv[2], l, re.I): show = i + k
        if i <= show: print(f"  p{page}", hide(l)[:230])
