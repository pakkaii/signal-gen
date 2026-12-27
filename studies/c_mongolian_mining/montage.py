from PIL import Image, ImageDraw
import glob, os
fs = [f for f in sorted(glob.glob('data/prices/p_*.jpg')) if '201603_2' not in f]
W = 620
cells = []
for f in fs:
    im = Image.open(f).convert('RGB'); w, h = im.size
    c = im.crop((0, int(h * .53), w, int(h * .69))); c = c.resize((W, int(c.size[1] * W / w)), Image.LANCZOS)
    b = Image.new('RGB', (W, c.size[1] + 22), 'yellow'); b.paste(c, (0, 22)); ImageDraw.Draw(b).text((5, 4), os.path.basename(f), fill='black'); cells.append(b)
for k in range(0, len(cells), 12):
    g = cells[k:k + 12]; cols = [g[i::3] for i in range(3)]
    H = max(sum(x.size[1] for x in c) for c in cols)
    o = Image.new('RGB', (W * 3, H), 'white')
    for i, c in enumerate(cols):
        y = 0
        for x in c: o.paste(x, (W * i, y)); y += x.size[1]
    o.save(f'data/prices/montage_{k // 12}.png'); print(o.size)
