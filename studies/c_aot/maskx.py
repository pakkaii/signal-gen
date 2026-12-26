"""maskx.py FILE [rows] [sheet-substring]: layout of a workbook, all numbers over 60 masked as #."""
import sys, warnings; warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
import pandas as pd
n = int(sys.argv[2]) if len(sys.argv) > 2 else 15
for k, d in pd.read_excel(sys.argv[1], sheet_name=None, header=None).items():
    if len(sys.argv) > 3 and sys.argv[3] not in str(k): continue
    print("==", k, d.shape)
    for i, r in d.head(n).iterrows():
        print(i, [("#" if isinstance(x, (int, float)) and abs(x) > 60 and not 1990 < x < 2100 else str(x)[:28]) for x in r if not pd.isna(x)][:16])
