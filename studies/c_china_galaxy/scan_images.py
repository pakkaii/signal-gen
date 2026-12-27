"""Pulls the scanned pages (CCITT fax images) out of a pdf, for the first half of 2018, whose accounts are scans."""
import io, re, struct, sys
from PIL import Image
b = open(sys.argv[1], "rb").read(); out = sys.argv[2]; n = 0
for m in re.finditer(rb"<</Subtype/Image/Length (\d+)/Filter/CCITTFaxDecode[^\r\n]*?/Width (\d+)[^\r\n]*?/Height (\d+)[^\r\n]*?>>\s*?stream\r?\n", b):
    L, w, h = map(int, m.groups()); d = b[m.end():m.end() + L]
    tags = [(256, 4, 1, w), (257, 4, 1, h), (258, 3, 1, 1), (259, 3, 1, 4), (262, 3, 1, 0), (273, 4, 1, 8 + 2 + 12 * 8 + 4), (278, 4, 1, h), (279, 4, 1, L)]
    t = struct.pack("<2sHLH", b"II", 42, 8, 8) + b"".join(struct.pack("<HHLL", *x) for x in tags) + struct.pack("<L", 0)
    n += 1
    if h < 800: continue
    im = Image.open(io.BytesIO(t + d)); im.load(); im.convert("L").save(f"{out}/{n:03d}.png")
print(n)
