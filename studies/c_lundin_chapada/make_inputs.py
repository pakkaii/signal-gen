"""Hand-read inputs from the reports (rows printed by peek_tables.py), written to revenue.csv and sold.csv. First-printed values.
Q4 of 2019 to 2022: the report prints only the full year, so Q4 = year - nine months, both first prints."""
import csv
B='https://lundinmining.com/_resources/financials/'
# period: revenue thousand $, release date, file, page, Quartr document, payable copper sold t, payable gold sold oz, copper produced t, guidance low/high in print before the forecast date
D='''2019Q3 114867 2019-10-23 q32019_-interim_fs_-_combined.pdf 9 - 13757 27000 17645 0 0
2019Q4 248011-114867 2020-02-20 lundin_mining_-_2019_ye.pdf 9 4041888 16127 28000 12884 0 0
2020Q1 84121 2020-04-29 lmc-q1-2020_fs-combined-final.pdf 9 4041893 11487 17000 11881 51000 56000
2020Q2 114125 2020-07-29 lmc_-_q2-2020_fs_-combined-_final.pdf 10 4041895 13446 23000 13799 51000 56000
2020Q3 113586 2020-10-28 lmc_-_q3-2020_fs_-_combined_-_final.pdf 10 4041898 11220 18000 12990 51000 56000
2020Q4 445399-311832 2021-02-18 lundin_mining_-_ye_2020_fs_-_combined_-_final.pdf 10 4041899 10966 23000 11368 0 0
2021Q1 86218 2021-04-28 lmc_-_q1-2021_fs_-_combined_-_final.pdf 9 4041901 7379 12000 9841 48000 53000
2021Q2 148137 2021-07-28 210728_-_lundin_mining_-_q221_combined_mda_and_fs_-_fin.pdf 10 4041904 12247 16000 11258 48000 53000
2021Q3 160332 2021-10-27 lun_-_q32021_mda_and_fs_-_final.pdf 9 4041910 13869 22000 16050 48000 50000
2021Q4 567386-394687 2022-02-17 lundin_mining_-_ye_2021_fs_mda.pdf 9 4041912 13628 18000 14870 0 0
2022Q1 159605 2022-04-27 lun_-_q12022_mda_and_fs.pdf 8 4041914 12804 15000 10100 53000 58000
2022Q2 57260 2022-07-27 lun_q2_2022_fs_md_a_-_combined.pdf 9 4041919 7905 10000 10345 53000 58000
2022Q3 118734 2022-10-25 lun_q3_2022_md_a_fs_-_final_-_combined.pdf 8 4041923 12817 23000 13988 45000 50000
2022Q4 477927-335599 2023-02-22 lundin_mining_corporation_-_ye2022_-_combined.pdf 10 4041927 12037 17000 11306 0 0
2023Q1 111118 2023-05-03 lun_-_q12023_mda_and_fs_combined.pdf 8 4041931 9072 11000 9864 43000 48000
2023Q2 94721 2023-08-02 lun_-_q22023_mda_and_fs_combined.pdf 9 4041933 10164 11000 10697 43000 48000
2023Q3 111897 2023-11-01 lmc_q3-2023_fs_and_md_a_combined.pdf 10 4041937 11445 13000 12286 43000 48000
2023Q4 143439 2024-02-21 2023-lmc-annual-mda-and-financial-statements-sedar.pdf 12 4041941 13080 18000 12872 0 0
2024Q1 98435 2024-05-01 2024-q1-mda-fs.pdf 10 4041944 8742 12000 10138 43000 48000
2024Q2 117969 2024-07-30 q2_2024_fs_-_swe.pdf 11 4041946 8293 12000 9106 43000 48000
2024Q3 159966 2024-11-06 q3_2024_fs_combined.pdf 13 4041949 12380 19000 11694 43000 48000
2024Q4 121206 2025-02-19 annual_financial_statements_-_q4_2024_final_-_combined.pdf 14 4041952 10200 15000 12323 0 0
2025Q1 114578 2025-05-07 q1_2025_fs_combined_-_swe_and_print.pdf 13 4041955 8346 10000 8909 40000 45000
2025Q2 150900 2025-08-06 2025-q2-lun-fs.pdf 15 4041958 10284 14402 11274 40000 45000
2025Q3 215300 2025-11-05 2025-q3.pdf 15 4041960 13997 19735 12600 40000 45000
2025Q4 184600 2026-02-19 2025-q4.pdf 16 4041968 9413 12403 11191 0 0
2026Q1 199100 2026-05-06 2026-q1.pdf 19 4041970 10371 12651 10574 45000 50000
2026Q2 218600 2026-08-05 2026-q2.pdf 19 3971134 11083 13737 11985 45000 50000
2026Q3 268200 2026-11-04 2026-q3.pdf 19 3971137 13226 16905 12641 45000 50000'''
a=csv.writer(open('revenue.csv','w',newline='',encoding='utf-8'),lineterminator='\n'); b=csv.writer(open('sold.csv','w',newline='',encoding='utf-8'),lineterminator='\n')
a.writerow(['period','value','unit','release_date','document_link','page','second_link','note']); b.writerow(['period','cu_sold_t','au_sold_oz','cu_produced_t','guide_low','guide_high'])
for l in D.split('\n'):
    p,v,d,f,pg,q,*r=l.split(); x=v.split('-'); n='full year %s minus nine months %s (thousand dollars)'%tuple(x) if len(x)>1 else ''
    a.writerow([p,(int(x[0])-(int(x[1]) if len(x)>1 else 0))*1000,'US dollars',d,B+f,pg,'' if q=='-' else 'https://web.quartr.com/m/documents/'+q,n]); b.writerow([p,*r])
