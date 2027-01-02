"""Text of saved pages with every digit turned into 9 (nothing is read before the rules are fixed). mask.py FILE [max]"""
import re, sys
from text import plain
sys.stdout.reconfigure(encoding="utf8")
t = plain(sys.argv[1]); a = t.find("Udostępnij"); t = t[a if a > 0 else 0:]
print(re.sub(r"\d", "9", t)[:int(sys.argv[2]) if len(sys.argv) > 2 else 4000])
