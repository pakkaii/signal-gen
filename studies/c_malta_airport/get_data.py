"""Downloads Malta International Airport's company announcements (MIA<n>.pdf) from the Malta Stock Exchange file server, numbers 2 to
the latest, one request at a time, 7 s apart. Stops after 5 numbers in a row are missing at the top end."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import net
miss = 0
for n in range(2, 600):
    p = net.DATA/'ann'/f'MIA{n:03d}.pdf'; p.parent.mkdir(parents=True, exist_ok=True)
    s, h, b = net.fetch(f'https://cdn.borzamalta.com.mt/download/announcements/MIA{n}.pdf', p)
    print(n, s, len(b), h.get('Last-Modified', ''), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
    miss = miss+1 if s != 200 else 0
    if n > 490 and miss >= 5: break
print('done')
