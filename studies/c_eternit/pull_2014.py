"""One extra request (allowed in the brief): exports of code 2524 by town and month for 2014, same form as studies/idea_scout/data/brazil_r6/pull.py. Prints months only."""
import json,os,urllib.request
p="data/2524_2014.json"
if not os.path.exists(p):
    b=json.dumps({"flow":"export","monthDetail":True,"period":{"from":"2014-01","to":"2014-12"},"filters":[{"filter":"heading","values":["2524"]}],"details":["city","heading"],"metrics":["metricKG","metricFOB"]}).encode()
    r=urllib.request.urlopen(urllib.request.Request("https://api-comexstat.mdic.gov.br/cities",data=b,headers={"User-Agent":"research-script/1.0","Content-Type":"application/json"}),timeout=90).read()
    assert json.loads(r)["success"]; open(p,"wb").write(r)
L=json.load(open(p,encoding="utf-8"))["data"]["list"]; print(sorted(x["monthNumber"] for x in L),{x["noMunMinsgUf"] for x in L})
