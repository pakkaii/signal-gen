import csv,sys,pathlib
H=pathlib.Path(__file__).resolve().parent; r=list(csv.DictReader(open(H/(sys.argv[1] if len(sys.argv)>1 else 'tonnes_auto.csv'))))
ms=["copper","zinc","lead","gold","silver","molybdenum"]
ks=sorted({(x['mine'],x['report'],x['half']) for x in r}); d={(x['mine'],x['report'],x['half'],x['metal']):x for x in r}
for k in ks:
    print(f"{k[0]:13s}{k[1]} {k[2]} |"+" ".join(f"{float(d[k+(m,)]['sold']) if k+(m,) in d else 0:10.0f}" for m in ms)+" | made "+" ".join(f"{float(d[k+(m,)]['produced']) if k+(m,) in d else 0:8.0f}" for m in ms[:2]))
