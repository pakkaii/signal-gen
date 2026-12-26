"""draw.py QUARTER:PAGE[:scale] ... : draws release pages to data/png (local)."""
import sys,pathlib,pypdfium2 as p
D=pathlib.Path("data/png"); D.mkdir(exist_ok=True)
for a in sys.argv[1:]:
    q,n,*s=a.split(":"); im=p.PdfDocument(f"data/rel/{q}.pdf")[int(n)-1].render(scale=float(s[0]) if s else 1).to_pil(); im.save(D/f"{q}_{n}.png"); print(q,n,im.size)
