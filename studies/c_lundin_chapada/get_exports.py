"""Coverage check only: Brazil's exports of copper ore (2603) and gold (7108) by town and month, public Comex Stat service.
One request every 10 s. Stops at any refusal; one failed connection is not repeated in this run."""
import json,os,time,csv,datetime,urllib.request,urllib.error
D=os.path.dirname(os.path.abspath(__file__)); LOG=os.path.join(D,'requests_log.csv'); U='https://api-comexstat.mdic.gov.br/cities'
def log(st,n,note):
    with open(LOG,'a',encoding='utf-8',newline='') as f: csv.writer(f,lineterminator='\n').writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'api-comexstat.mdic.gov.br','POST',U,st,n,'',note])
for h in('2603',):
    for y in range(2015,2027):
        p=os.path.join(D,'data',f'{h}_{y}.json')
        if os.path.exists(p): continue
        b=json.dumps({"flow":"export","monthDetail":True,"period":{"from":f"{y}-01","to":f"{y}-12"},"filters":[{"filter":"heading","values":[h]}],"details":["city","heading"],"metrics":["metricKG","metricFOB"]}).encode()
        try:
            r=urllib.request.urlopen(urllib.request.Request(U,data=b,headers={"User-Agent":"research-script/1.0","Content-Type":"application/json"}),timeout=90).read(); assert json.loads(r)["success"]
        except urllib.error.HTTPError as e: log(e.code,0,f'{h} {y}'); raise SystemExit(f'refused {e.code} {h} {y}')
        except Exception as e: log('ERR '+type(e).__name__,0,f'{h} {y}'); print('failed',h,y,type(e).__name__,flush=True); time.sleep(10); continue
        open(p,'wb').write(r); log(200,len(r),f'{h} {y}'); print(h,y,len(r),flush=True); time.sleep(10)
