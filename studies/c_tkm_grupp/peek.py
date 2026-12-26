import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8")
x = pd.read_excel(sys.argv[1], sheet_name=None, header=None)
for k, d in x.items():
    print("##", k, d.shape)
    for r in d.head(int(sys.argv[2])).itertuples(index=False): print([str(v)[:22] for v in r if str(v) != "nan"][:14])
