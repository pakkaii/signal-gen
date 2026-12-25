"""CCU press releases and accounts, first quarter 2017 to third quarter 2026, from links on ccuinvestor.com."""
import urllib.parse
import net
B = "https://ccuinvestor.com/wp-content/uploads/"
PR = {"2017Q1": "Press-Release-T117.docx.pdf", "2017Q2": "Press_Release_T217_español_final.pdf", "2017Q3": "Press-Release-T317.pdf",
 "2017Q4": "PR_T417_ESP.pdf", "2018Q1": "Press Release 1T18 ESPAÑOL_final.pdf", "2018Q2": "Press Release 2Q18_final - ESPAÑOL.pdf", "2018Q3": "Press Release 3Q18_final_esp_1.pdf",
 "2018Q4": "Press Release 4Q18_ESP.pdf", "2019Q1": "Press Release 1T19.pdf", "2019Q2": "Press_Release2T19.pdf", "2019Q3": "Press_Release_3T19_ESP.pdf",
 "2019Q4": "Press_Release_4T19_web.pdf", "2020Q1": "Press_Release_1Q20_05.06.pdf", "2020Q2": "Press Release 2Q20 V13.pdf",
 "2020Q3": "2021/10/Press-Release-3Q20-VF.pdf", "2020Q4": "Press Release 4Q20.pdf", "2021Q1": "2021/05/Press-Release-1Q21-VF.pdf",
 "2021Q2": "2021/08/Press-Release-2Q21-VF-ENG.pdf", "2021Q3": "2021/11/Press-Release-3Q21_vf.pdf", "2021Q4": "2022/02/Press-Release-4Q21_vf.pdf",
 "2022Q1": "2022/05/Press-Release-1Q22-VF.pdf", "2022Q2": "2022/08/Press-Release-2Q22-VF.pdf", "2022Q3": "2022/11/Press-Release-3Q22-vf.pdf",
 "2022Q4": "2023/02/Press_Release-4T22-v3_VF.pdf", "2023Q1": "2023/05/Press-Release-1Q23.pdf", "2023Q2": "2023/08/Press-Release-2Q23.pdf",
 "2023Q3": "2023/11/Press-Release-3Q23.pdf", "2023Q4": "2024/02/Press-Release-4Q23.pdf", "2024Q1": "2024/05/Press-Release-1Q24.pdf",
 "2024Q2": "2024/08/Press-Release-2Q24_vf.pdf", "2024Q3": "2024/11/Press-Release-3Q24.pdf", "2024Q4": "2025/02/Press-Release-4Q24-vf-1.pdf",
 "2025Q1": "2025/05/Press-Release-1Q25-VF_2.pdf", "2025Q2": "2025/08/Press-Release-2Q25-vf.pdf", "2025Q3": "2025/11/Press-Release-3Q25.pdf",
 "2025Q4": "2026/02/Press-Release-4Q25-VF_2.pdf", "2026Q1": "2026/07/Press-Release-1Q26-vf.pdf", "2026Q2": "2026/08/Press-Release-2Q26_vf.pdf",
 "2026Q3": "2026/11/Press-Release-3Q26_vf.pdf"}
FS = {"2017Q1": "Estados_financieros_PDF90413000_201703.pdf", "2017Q2": "Estados_financieros_(PDF)90413000_201706.pdf",
 "2017Q3": "Estados_financieros_CCU_Sep_2017.pdf", "2017Q4": "Estados_financieros_31.12.2017.pdf", "2018Q1": "2018-1QCCU-Fecu.pdf",
 "2018Q2": "CCU Estados_financieros_Junio_2018.pdf", "2018Q3": "CCU_EEFF_Septiembre_2018.pdf", "2018Q4": "CCU_EEFF_201812.pdf",
 "2019Q1": "EEFF CCU 1Q19.pdf", "2019Q2": "EEFF CCU 2Q19.pdf", "2019Q3": "EEFF CCU 3Q19.pdf", "2019Q4": "2020/06/EEFF_CCU_201912.pdf",
 "2020Q1": "Estados_financieros_CCU_03.20.pdf", "2020Q2": "Estados_financieros_(pdf)90413000_202006 CCU.pdf",
 "2020Q3": "CCU estados_financieros_(pdf)90413000_202009.pdf", "2020Q4": "2021/11/Informe-Ingles_Dic_2020.pdf",
 "2021Q1": "2021/05/Estados_financieros_PDF90413000_202103.pdf", "2021Q2": "2021/08/Estados_financieros_PDF90413000_202106.pdf",
 "2021Q3": "2021/11/Estados_financieros_PDF90413000_202109.pdf", "2021Q4": "2022/04/EEFF_CCU_31.12.21_english.pdf",
 "2022Q4": "2023/06/C-EEFF-Inf_Ing_CCU-122022.pdf", "2023Q1": "2023/06/InformeCCU_032023_ING_1005.pdf", "2023Q2": "2023/08/InformeCCU_062023_ING_08082023.pdf",
 "2023Q3": "2023/11/02.-InformeCCUIngles_092023_VF.pdf", "2023Q4": "2024/03/Full-InformeCCU_Ingles_122023_Con-dictamen.pdf",
 "2024Q1": "2024/06/InformeCCU_ING_032024.pdf", "2024Q2": "2024/08/02.Informe_ING_CCU_062024_0808.pdf", "2024Q3": "2024/11/Estados_financieros_PDF90413000_202409.pdf",
 "2024Q4": "2025/03/02.-Informe-CCU-12-2024_2502-Ingles-firmado.pdf", "2025Q1": "2025/05/Estados_financieros_PDF90413000_202503.pdf",
 "2025Q2": "2025/08/02.-Informe-CCU-06-2025_0608-.pdf", "2025Q3": "2025/11/02.-Informe-CCU-09-2025_eng.pdf",
 "2025Q4": "2026/03/Compania-Cervecerias-Unidas-SA-eeff-6K.pdf", "2026Q1": "2026/07/Informe-Ingles_CCU-03-2026.pdf",
 "2026Q2": "2026/08/02.-Informe-ING-CCU-062026_Definitivo.pdf", "2026Q3": "2026/11/Informe-ING-CCU-092026.pdf"}


def url(name):
    return B + urllib.parse.quote(name, safe="/()")


if __name__ == "__main__":
    for kind, d in (("pr", PR), ("fs", FS)):
        for q, n in d.items():
            s, _, b = net.fetch(url(n), net.DATA / "ccu" / f"{kind}_{q}.pdf")
            print(kind, q, s, len(b), b[:4], flush=True)
            if s in (401, 403, 429):
                raise SystemExit("refused; stopping")
