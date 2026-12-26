"""Shared by sk_hynix.py and airlines.py: wins, misses, grades and the leave-one-out check. The bar is the one in RULES.md."""
import numpy as np, pandas as pd

def grade(em, er):
    """em, er = absolute misses of the main formula and of a rival, in time order"""
    n=len(em); w=int((em<er).sum()); l8=int((em[-8:]<er[-8:]).sum()); a,b=em.mean(),er.mean()
    if n<12: return 'too few'
    if w/n>=.7 and l8>=5 and a<b: return 'WORTH BUILDING'
    if a<=.9*b and w/n>=.5: return 'caution'
    return 'skip'

def hardest(E, names): return min(names, key=lambda k: E[k].mean())

def table(E, main, names, title, extra=None, unit='', dec=2):
    """E = data frame of absolute misses, one row per counted period; sorted from hardest to easiest"""
    names=[k for k in names if E[k].notna().all()]; m=E[main].values
    print(f"\n{title} (main formula's miss {m.mean():.{dec}f}{unit}, {len(E)} periods)")
    print(f"  {'':62s} {'miss':>8s} {'main won':>9s} {'last 8':>7s} {'last 12':>8s}  grade of the main formula against it")
    for k in sorted(names, key=lambda k:E[k].mean()):
        r=E[k].values; x=f"  {extra[k]}" if extra is not None and k in extra else ''
        print(f"  {k:62s} {r.mean():8.{dec}f} {int((m<r).sum()):5d}/{len(r)} {int((m[-8:]<r[-8:]).sum()):5d}/8 {int((m[-12:]<r[-12:]).sum()):5d}/12  {grade(m,r)}{x}")
    h=hardest(E,names); print(f"  -> hardest: {h}: {grade(m,E[h].values)}")
    worst=[k for k in names if grade(m,E[k].values)!='WORTH BUILDING']; print('  -> below the bar against:', '; '.join(worst) or 'none')
    return h

def views(E, main, pairs, windows, dec=2):
    """pairs = {label: (ours, names of rivals)}; the hardest rival is picked again inside each window"""
    for wn,mask in windows.items():
        x=E[mask]; print(f"  {wn} ({len(x)} periods)")
        for lab,(ours,names) in pairs.items():
            names=[k for k in names if x[k].notna().all() and k!=ours]; h=hardest(x,names); a,b=x[ours].values,x[h].values
            print(f"    {lab:44s} {ours}: {a.mean():.{dec}f} v {b.mean():.{dec}f}, won {(a<b).sum()}/{len(x)} | rival: {h}")

def leave_one_out(E, ours, names, label):
    names=[k for k in names if E[k].notna().all() and k!=ours]; out={}
    for t in E.index:
        x=E.drop(t); h=hardest(x,names); out[t]=(grade(x[ours].values,x[h].values),h,int((x[ours]<x[h]).sum()),len(x),int((x[ours][-8:]<x[h][-8:]).sum()))
    g=pd.Series({t:v[0] for t,v in out.items()}); print(f"  {label}: grades when one period is left out: {g.value_counts().to_dict()}; hardest rivals met: {pd.Series({t:v[1] for t,v in out.items()}).value_counts().to_dict()}")
    print(f"     fewest wins {min((v[2]/v[3],f'{v[2]}/{v[3]} without {t}') for t,v in out.items())[1]}; fewest of the last 8: {min(v[4] for v in out.values())}")
    base=grade(E[ours].values,E[hardest(E,names)].values); ch=[f"{t}: {v[0]}" for t,v in out.items() if v[0]!=base]; print('     periods that change it:', ', '.join(ch) or 'none')

def resample(E, a, b, n=5000, seed=1):
    """share of redrawn histories in which a has the smaller average miss than b"""
    r=np.random.default_rng(seed); d=(E[a]-E[b]).values; i=r.integers(0,len(d),(n,len(d))); return float((d[i].mean(1)<0).mean())
