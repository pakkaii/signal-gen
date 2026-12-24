"""Fetches chosen files of data/index.json ahead of the queue: get_one.py results/2019-03.pdf ..."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
I = {i['file']: i['link'] for i in json.load(open(net.DATA / 'index.json', encoding='utf-8'))}
for f in sys.argv[1:]:
    s, h, b = net.fetch(I[f], net.DATA / f); print(f, s)
    if s in (401, 403, 429): sys.exit('refused: stop')
