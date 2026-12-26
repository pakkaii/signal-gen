"""Downloads: Quinenco's releases (addresses from its own open file index), the energy commission's price file, Copec's releases."""
import json, sys
from net import fetch, DATA
B = "https://www.quinenco.cl/wp-content/uploads/"
Q = {"2013Q3": "2017/07/3Q2013_Quinenco_Consolidated.pdf", "2013Q4": "2017/07/4Q2013_Quinenco_Consolidated.pdf",
     **{f"2014Q{i}": f"2017/07/{i}Q2014_Quinenco_Consolidated.pdf" for i in range(1, 5)},
     **{f"2015Q{i}": f"2017/07/{i}Q2015_QUINENCO_CONSOLIDATED.pdf" for i in range(1, 4)},
     "2015Q4": "2017/07/4Q2015-QUINENCO-CONSOLIDATED.pdf", "2016Q1": "2017/07/1Q-2016-QUINENCO-CONSOLIDATED.pdf",
     "2016Q2": "2017/07/2Q-2016-QUINENCO-CONSOLIDATED.pdf", "2016Q3": "2017/07/3Q2016-QUINENCO-CONSOLIDATED.pdf",
     "2016Q4": "2017/07/4Q2016-QUINENCO-CONSOLIDATED.pdf", "2017Q1": "2017/07/1Q2017-QUINENCO-CONSOLIDATED.pdf",
     "2017Q2": "2017/10/2T-2017-Quinenco-consolidado.pdf", "2017Q3": "2017/12/3Q2017-QUINENCO-CONSOLIDATED.pdf",
     "2018Q1": "2018/08/1Q2018-QUINENCO-CONSOLIDATED.pdf", "2018Q2": "2018/09/2Q2018-QUINENCO-CONSOLIDATED.pdf",
     "2018Q3": "2018/12/3Q2018-QUINENCO-CONSOLIDATED.pdf", "2018Q4": "2019/05/4Q2018-QUINENCO-CONSOLIDATED.pdf",
     "2019Q1": "2019/06/1Q2019-QUINENCO-CONSOLIDATED.pdf", "2019Q2": "2019/10/2Q-2019-QUINENCO-CONSOLIDATED.pdf",
     "2019Q3": "2020/01/3Q-2019-QUINENCO-CONSOLIDATED.pdf", "2019Q4": "2020/05/4Q-2019-QUINENCO-CONSOLIDATED.pdf",
     "2023Q1": "2025/07/1Q-2023-QUINENCO-CONSOLIDATED-1.pdf", "2023Q2": "2025/07/2Q-2023-QUINENCO-CONSOLIDATED.pdf",
     "2023Q3": "2025/08/3Q-2023-QUINENCO-CONSOLIDATED.pdf", "2023Q4": "2025/07/4Q-2023-QUINENCO-CONSOLIDATED.pdf",
     **{f"2024Q{i}": f"2025/07/{i}Q-2024-QUINENCO-CONSOLIDATED.pdf" for i in range(1, 5)},
     "2025Q1": "2025/07/1Q-2025-QUINENCO-CONSOLIDATED.pdf", "2025Q2": "2025/09/2Q-2025-QUINENCO-CONSOLIDATED.pdf",
     "2025Q3": "2025/12/3Q-2025-QUINENCO-CONSOLIDATED.pdf", "2025Q4": "2026/05/4Q-2025-QUINENCO-CONSOLIDATED.pdf",
     "2026Q1": "2026/06/1Q-2026-QUINENCO-CONSOLIDATED.pdf", "2026Q2": "2026/09/2Q-2026-QUINENCO-CONSOLIDATED.pdf",
     "2026Q3": "2026/12/3Q-2026-QUINENCO-CONSOLIDATED.pdf"}
PRICE = "https://www.cne.cl/wp-content/uploads/2026/12/precios_margenes_semanales_rm-2026-11-30.xlsx"
if __name__ == "__main__":
    if "quinenco" in sys.argv:
        for q, u in Q.items():
            s, _, b = fetch(B + u, DATA / f"rel/{q}.pdf")
            print(q, s, len(b), flush=True)
            if s != 200:
                if s in (403, 429, 503) or str(s).startswith("ERR"): sys.exit("stop")
    if "price" in sys.argv:
        print(fetch(PRICE, DATA / "cne/margen_rm.xlsx")[0])
    if "copec" in sys.argv:
        CID = "2c7d0209-3b35-4923-b572-0641f3455454"
        for d in json.load(open(DATA / "copec/catalogue.json", encoding="utf-8"))["data"]["document_metas"]:
            q = f"{d['file_year']}Q{d['file_quarter']}"
            if d["category_internal_name"] == "press-release" and (("2014Q1" <= q <= "2019Q4") or q >= "2023Q4"):
                s, _, b = fetch(d["file_url"], DATA / f"copec/{q}.pdf")
                print(q, s, len(b), flush=True)
                if s != 200: sys.exit("stop")
