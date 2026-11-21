"""Shared download helper for the European exporters test: polite, cached, no keys, no browser headers."""
import hashlib
import pathlib
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE / "data"
UA = {"User-Agent": "signal-generator-study/1.0 (python urllib)"}


def get(url, data=None, headers=None, cache=None, timeout=120, tries=3, wait=0.25, refresh=False):
    """Fetch url (bytes). cache: file name under data/ (a subfolder is fine); reused unless refresh."""
    p = DATA / cache if cache else None
    if p is not None and p.exists() and not refresh:
        return p.read_bytes()
    h = dict(UA)
    h.update(headers or {})
    err = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
                b = r.read()
            time.sleep(wait)
            if p is not None:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
            return b
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(2 + 3 * i)
    raise err


def key(url):
    return hashlib.md5(url.encode()).hexdigest()[:12]
