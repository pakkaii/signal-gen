"""World Bank monthly copper and gold prices (dollars a tonne, dollars an ounce) from the Pink Sheet file saved by the China Coal study."""
import openpyxl,csv
R=list(openpyxl.load_workbook('../c_china_coal/data/CMO-Historical-Data-Monthly.xlsx',read_only=True)['Monthly Prices'].iter_rows(values_only=True))
print(R[3][0],R[4][64],R[5][64],R[4][69],R[5][69])
with open('prices.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(['year','month','copper','gold'])
    for r in R[6:]:
        if r[0] and str(r[0])>='2015': w.writerow([r[0][:4],int(r[0][5:]),r[64],r[69]])
