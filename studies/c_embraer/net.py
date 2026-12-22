"""Polite fetcher shared by get_data.py. One process per host at a time (lock file), at least
7 seconds between requests to one host (10 for corporate.easyjet.com, whose robots file asks for it),
generic User-Agent, no cookies, no personal details. Every request is logged to requests_log.csv."""
import csv
import datetime as dt
import json
import os
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
LOG = HERE / "requests_log.csv"
LOCKDIR = pathlib.Path(os.environ.get("TEMP", str(DATA))) / "signal_generator_locks"
UA = "research-script/1.0"
GAP = {"ri.embraer.com.br": 10, "embraer.com": 10, "www.embraer.com": 10, "gaming.ny.gov": 10, "www.nj.gov": 10, "nj.gov": 10, "casinocontrol.ohio.gov": 10, "dam.assets.ohio.gov": 10, "ohio.gov": 10, "massgaming.com": 10, "www.flutter.com": 10, "flutter.com": 10, "data.sec.gov": 10, "www.hkex.com.hk": 10, "www.hkexnews.hk": 10, "www1.hkexnews.hk": 10, "api.hkma.gov.hk": 10, "www.hkma.gov.hk": 10, "apidocs.hkma.gov.hk": 10, "corporate.easyjet.com": 11, "www.sec.gov": 7, "data.sec.gov": 7, "dados.ons.org.br": 11, "ons-aws-prod-opendata.s3.amazonaws.com": 11}
DEFAULT_GAP = 7


def fetch(url, dest=None, head=False, refresh=False, post=None):
    """GET (or HEAD) one URL. Returns (status, headers, body). Saves body to dest when status is 200.
    A file already at dest is kept (no request) unless refresh."""
    if dest is not None:
        dest = pathlib.Path(dest)
        if dest.exists() and dest.stat().st_size > 0 and not refresh:
            return 200, {}, dest.read_bytes()
    host = urllib.parse.urlsplit(url).netloc.lower()
    LOCKDIR.mkdir(parents=True, exist_ok=True)
    lock = LOCKDIR / (host.replace(":", "_") + ".lock")
    state = LOCKDIR / (host.replace(":", "_") + ".last")
    for _ in range(600):
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except FileExistsError:
            if time.time() - lock.stat().st_mtime > 900:      # stale lock from a killed run
                os.remove(lock)
            time.sleep(1)
    else:
        raise RuntimeError("lock busy for " + host)
    try:
        gap = GAP.get(host, DEFAULT_GAP)
        last = float(state.read_text()) if state.exists() else 0
        wait = gap - (time.time() - last)
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Content-Type": "application/json"} if post is not None else {})},
                                     data=post, method="HEAD" if head else ("POST" if post is not None else "GET"))
        status, hdr, body = None, {}, b""
        try:
            r = urllib.request.urlopen(req, timeout=120)
            status, hdr = r.status, dict(r.headers)
            if not head:
                body = r.read()
        except urllib.error.HTTPError as e:
            status, hdr = e.code, dict(e.headers)
            try:
                body = e.read()[:3000]
            except Exception:  # noqa: BLE001
                pass
        except Exception as e:  # noqa: BLE001
            status = "ERR " + repr(e)[:150]
        state.write_text(str(time.time()))
        new = not LOG.exists()
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["utc_time", "host", "method", "url", "status", "bytes", "last_modified", "saved_as"])
            lm = next((v for k, v in hdr.items() if k.lower() == "last-modified"), "")
            ok = status == 200 and dest is not None and body
            w.writerow([dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), host,
                        "HEAD" if head else ("POST" if post is not None else "GET"), url, status, len(body), lm,
                        dest.relative_to(HERE).as_posix() if ok else ""])
        if status == 200 and dest is not None and body:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(body)
        return status, hdr, body
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


if __name__ == "__main__":      # exploration:  net.py URL [dest-relative-to-data] [--head]
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    s, h, b = fetch(a[0], DATA / a[1] if len(a) > 1 else None, head="--head" in sys.argv, refresh=True)
    print("STATUS", s, len(b))
    for k, v in h.items():
        if k.lower() in ("last-modified", "content-length", "content-type", "location"):
            print(" ", k, v)
    if len(a) < 2 and b:
        print(b[:int(os.environ.get("SHOW", "1500"))].decode("utf-8", "replace"))
