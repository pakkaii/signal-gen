"""get_copy.py DATE URL DEST: one Internet Archive copy of a file"""
import sys, net
d, u, n = sys.argv[1:]; s, h, b = net.fetch(f"https://web.archive.org/web/{d}id_/{u}", net.DATA / n)
print(n, s, len(b), {k: v for k, v in h.items() if k.lower() in ("last-modified", "x-archive-orig-last-modified", "memento-datetime")})
