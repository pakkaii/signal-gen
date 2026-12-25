"""Pictures of the Chow Sang Sang sales-mix pages (the shares are only in charts there), read by eye."""
import glob, pathlib, pdfplumber, logging
logging.disable(logging.WARNING); H = pathlib.Path(__file__).resolve().parent
from PIL import Image
ims = []
for f in sorted(glob.glob(str(H / 'data/results/css_20*.pdf'))):
    if not '20200101' < pathlib.Path(f).stem[4:12]: continue
    with pdfplumber.open(f) as d:
        for i, p in enumerate(d.pages):
            t = p.extract_text() or ''
            if 'Sales Mix' in t and ('Product' in t) and i > 10 and 'Sales Mix 20' not in t:
                b = p.bbox; im = p.to_image(resolution=70).original; im.save(H / f'data/img/{pathlib.Path(f).stem[4:12]}_{i + 1}.png'); print(pathlib.Path(f).stem, i + 1, im.size)
