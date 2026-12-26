"""10 m wind speed, monthly means, from NOAA's CORe reanalysis (public domain; Google Cloud bucket named by NOAA).
Only the bytes around the wind field are asked for: one request of 0.5 MB a month instead of an 11 MB file.
The field is found by its GRIB2 header; if it is not in that window the index file is read. 10 s between requests.
Usage: get_wind.py FIRST LAST (YYYYMM, newest first)."""
import pathlib, re, struct, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
B = 'https://storage.googleapis.com/noaa-nws-ncep-core/grib/month/flx'
OUT = net.DATA / 'wind'
def messages(b):
    """complete GRIB2 messages in b: (category, number, level type, level value, bytes)"""
    p = b.find(b'GRIB')
    while p >= 0 and p + 16 <= len(b):
        n = struct.unpack('>Q', b[p + 8:p + 16])[0]
        if b[p + 7] != 2 or p + n > len(b) or b[p + n - 4:p + n] != b'7777':
            p = b.find(b'GRIB', p + 4); continue
        q = p + 16; m = b[p:p + n]
        while q < p + n - 4:
            L, sec = struct.unpack('>I', b[q:q + 4])[0], b[q + 4]
            if sec == 4:
                s = b[q:q + L]; yield s[9], s[10], s[22], struct.unpack('>I', s[24:28])[0] / 10 ** s[23], m; break
            q += L
        p = b.find(b'GRIB', p + n)
def one(ym):
    f = OUT / f'{ym}.grb'
    if f.exists(): return 'have'
    u = f'{B}/{ym[:4]}/flx.{ym}'
    for how in ('window', 'index'):
        if how == 'window': r = (640000, 1140000)
        else:
            s, h, b = net.fetch(u + '.idx')
            if s != 200: return s
            L = b.decode().splitlines(); i = next(k for k, l in enumerate(L) if ':WIND:10 m above ground:' in l)
            r = (int(L[i].split(':')[1]), int(L[i + 1].split(':')[1]) - 1)
        s, h, b = net.fetch(u + '.grb', rng=r)
        if s != 200: return s
        for c, n, lt, lv, m in messages(b):
            if (c, n, lt, lv) == (2, 1, 103, 10): f.write_bytes(m); return how
    return 'not found'
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); a, z = sys.argv[1:3]; y, m = int(z[:4]), int(z[4:])
    while f'{y}{m:02d}' >= a:
        r = one(f'{y}{m:02d}'); print(f'{y}{m:02d}', r, flush=True)
        if r in (401, 403, 429, 503): sys.exit('refused: stop, not retried')
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
