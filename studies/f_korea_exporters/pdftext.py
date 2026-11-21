"""Very small PDF text reader (standard library only): inflates the page streams and reads the
text-showing operators, mapping character codes through the fonts' ToUnicode tables when present.
Good enough for the tables in Samsung's earnings slides; not a general PDF library."""
import re
import zlib

BS = b"\x5c"  # a backslash
STR = rb"\((?:[^()" + re.escape(BS) + rb"]|" + re.escape(BS) + rb".)*\)"
TOKEN = re.compile(rb"\[((?:[^\]" + re.escape(BS) + rb"]|" + re.escape(BS) + rb".)*)\]\s*TJ|(" + STR + rb")\s*Tj|<([0-9A-Fa-f]+)>\s*Tj|(T\*|Td|TD|ET|Tm)", re.S)
INNER = re.compile(rb"(" + STR + rb")|<([0-9A-Fa-f]+)>|(-?\d+\.?\d*)", re.S)
ESC = re.compile(re.escape(BS) + rb"([nrtbf()" + re.escape(BS) + rb"])")
OCT = re.compile(re.escape(BS) + rb"([0-7]{1,3})")


def _streams(raw):
    for m in re.finditer(rb"stream\r?\n", raw):
        s = m.end()
        e = raw.find(b"endstream", s)
        if e < 0:
            continue
        blob = raw[s:e]
        try:
            yield zlib.decompress(blob)
        except Exception:
            try:
                yield zlib.decompressobj().decompress(blob)
            except Exception:
                yield blob


def _cmap(txt):
    mp = {}
    for blk in re.findall(rb"beginbfchar(.*?)endbfchar", txt, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            try:
                mp[int(a, 16)] = bytes.fromhex(b.decode()).decode("utf-16-be", "ignore")
            except Exception:
                pass
    for blk in re.findall(rb"beginbfrange(.*?)endbfrange", txt, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            lo, hi, st = int(a, 16), int(b, 16), int(c, 16)
            for i in range(lo, min(hi, lo + 5000) + 1):
                mp[i] = chr(st + i - lo)
    return mp


def _lit(b, mp):
    b = b[1:-1]
    b = ESC.sub(lambda m: {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}.get(m.group(1), m.group(1)), b)
    b = OCT.sub(lambda m: bytes([int(m.group(1), 8) & 255]), b)
    if mp and len(b) >= 2 and len(b) % 2 == 0 and b[0] == 0:
        return "".join(mp.get(int.from_bytes(b[i:i + 2], "big"), "") for i in range(0, len(b), 2))
    return b.decode("latin-1")


def _hex(h, mp):
    h = h.decode()
    if len(h) % 4 == 0 and mp:
        return "".join(mp.get(int(h[i:i + 4], 16), "?") for i in range(0, len(h), 4))
    return bytes.fromhex(h if len(h) % 2 == 0 else h + "0").decode("latin-1")


def extract(path):
    """Returns a list of text chunks in file order (one per content stream, roughly one per page)."""
    raw = open(path, "rb").read()
    streams = list(_streams(raw))
    big = {}
    for s in streams:
        if b"beginbfchar" in s or b"beginbfrange" in s:
            big.update(_cmap(s))          # one merged table: crude, but fine for digits and Latin text
    out = []
    for s in streams:
        if b"BT" not in s or (b"Tj" not in s and b"TJ" not in s):
            continue
        parts = []
        for m in TOKEN.finditer(s):
            if m.group(4):
                parts.append(" | " if m.group(4) == b"ET" else " ")
            elif m.group(1) is not None:
                txt = ""
                for mm in INNER.finditer(m.group(1)):
                    if mm.group(1) is not None:
                        txt += _lit(mm.group(1), big)
                    elif mm.group(2) is not None:
                        txt += _hex(mm.group(2), big)
                    elif mm.group(3) and float(mm.group(3)) < -200:
                        txt += " "
                parts.append(txt)
            elif m.group(2) is not None:
                parts.append(_lit(m.group(2), big))
            elif m.group(3) is not None:
                parts.append(_hex(m.group(3), big))
        out.append("".join(parts))
    return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
    for i, t in enumerate(extract(sys.argv[1])):
        print("-----", i)
        print(t[:n])
