import sys,pdfplumber,re
out=sys.argv[1]
for a in sys.argv[2:]:
    f,pn,x0,y0,x1,y1=a.split(","); 
    with pdfplumber.open(f"data/reports/{f}.pdf") as p:
        pg=p.pages[int(pn)-1]
        im=pg.to_image(resolution=110).original
        k=110/72; im.crop([int(float(v)*k) for v in (x0,y0,x1,y1)]).save(f"{out}/{f}_{pn}.png")
