import sys,pdfplumber
from PIL import Image
f,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
ims=[]
with pdfplumber.open(f) as p:
    for pg in p.pages:
        im=pg.to_image(resolution=72*w/float(pg.width)).original.convert("RGB"); ims.append(im)
h=max(i.height for i in ims); rows=(len(ims)+cols-1)//cols
S=Image.new("RGB",(cols*w,rows*h),"white")
for i,im in enumerate(ims): S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(out); print(len(ims),S.size)
