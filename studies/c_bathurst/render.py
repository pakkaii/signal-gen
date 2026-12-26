"""render.py: turns PDFs without a text layer into page pictures (data/png) for ocr.ps1."""
import pypdfium2 as P, glob, os
os.makedirs("data/png",exist_ok=True)
for f in sorted(glob.glob("data/q/*.pdf")+glob.glob("data/p/*.pdf")):
    k=f.replace("\\","/").split("/")[1]; n=k+"_"+os.path.basename(f)[:-4]; d=P.PdfDocument(f)
    if sum(len(d[i].get_textpage().get_text_range()) for i in range(min(4,len(d))))>3000: continue
    for i in range(len(d)):
        o=f"data/png/{n}_p{i+1:02d}.png"
        if not os.path.exists(o): d[i].render(scale=3).to_pil().convert("L").save(o)
    print(n,len(d))
