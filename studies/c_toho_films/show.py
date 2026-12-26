"""show.py YYYYMM [DD]: weekly comments with every digit masked"""
import re, sys, pathlib
from strip import text
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent
for p in sorted((H / "data" / "t8" / sys.argv[1]).glob((sys.argv[2] if len(sys.argv) > 2 else "") + "*.html")):
    s = text(p.read_bytes()).split("月を選択")[0]; s = s[s.find("コメント", 60):]
    print("=====", p.stem[:2]); print(re.sub(r"[\d０-９]", "#", s))
