"""The remaining early notices ('Pre-Announces Items'), found through the saved news index."""
import net,re,html,sys
t=open('data/news_index.html',encoding='utf-8',errors='replace').read()
for h,x in re.findall(r'(?s)<a[^>]*href="([a-z0-9-]*pre-announces[a-z0-9-]*)"[^>]*>(.*?)</a>',t):
    s,_,b=net.fetch('https://lundinmining.com/news/'+h,net.DATA/'news'/(h[:110]+'.html')); print(s,len(b),h,flush=True)
    if s in(401,403,429): sys.exit('refused')
