"""Korea's cosmetics exports (HS 3304) to Japan and the larger European markets, by month.

Run: .venv/Scripts/python -I studies/f_korea_exporters/get_cosmetics_dest.py
Same keyless source as get_data.py (UN Comtrade public preview, one month per call, one request
stream, 4 seconds between calls). World, China, Hong Kong and the United States are already in
data/comtrade/ (get_data.py); this adds the partners APR's decks name. Files already saved are skipped.
Comtrade has nothing for Korea in 2026 yet, so the destination split stops at December 2025.
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from get_data import get  # noqa: E402

OUT = HERE / "data" / "comtrade_cos"
PARTNERS = "392,826,276,251,528,724,380,616"   # Japan, UK, Germany, France, Netherlands, Spain, Italy, Poland


def main():
    OUT.mkdir(exist_ok=True)
    for y in range(2022, 2027):
        for m in range(1, 13):
            p = f"{y}{m:02d}"
            f = OUT / f"{p}.json"
            if f.exists() or p > "202610":
                continue
            u = ("https://comtradeapi.un.org/public/v1/preview/C/M/HS?reporterCode=410"
                 f"&period={p}&cmdCode=3304&flowCode=X&partnerCode={PARTNERS}")
            txt = get(u)
            j = json.loads(txt)
            if j.get("count", 0) == 0 or "data" not in j:
                print(p, "no rows", txt[:80])
                if p > "202512":
                    return
            else:
                f.write_text(txt, encoding="utf-8")
            time.sleep(4)


if __name__ == "__main__":
    main()
