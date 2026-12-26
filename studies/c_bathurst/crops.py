"""crops.py: pictures of the results and guidance tables, to read figures by eye where the text layer is scrambled."""
import pypdfium2 as P, sys, pdfplumber, re, os
from PIL import Image
os.makedirs("data/crop",exist_ok=True)
for d in "2019-01-24 2019-04-17 2019-07-24 2019-10-30 2020-01-30 2022-04-28 2022-07-26 2022-10-31 2025-10-28 2026-01-30 2026-04-30 2026-07-31 2026-11-06".split():
    pdf=P.PdfDocument(f"data/q/{d}.pdf"); k=0
    for i in range(len(pdf)):
        t=pdf[i].get_textpage(); s=t.get_text_range()
        for m in re.finditer(r"Sales \(kt\)|Metric",s):
            r=t.get_charbox(m.start()); H=pdf[i].get_height(); im=pdf[i].render(scale=1.7).to_pil(); y=(H-r[3])*1.7
            im.crop((0,max(0,int(y-70)),im.width,int(y+110))).save(f"data/crop/{d}_{i+1}_{k}.png"); k+=1
    print(d,k)
