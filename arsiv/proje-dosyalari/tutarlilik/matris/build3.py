import json,datetime,collections as C,numpy as np
d=json.load(open('/home/user/d/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
NS=[1,3,5,10,20,40,90];ST=['u05','u15','u25','iy05','fts','cs','gol']
L=[C.defaultdict(list) for _ in range(4)]
H2=C.defaultdict(list);LG=C.defaultdict(list)
def f(rec):  # rec=(s,c,hs,hc) takim bakisi
    s,c,hs,hc=rec;return (s+c==0,s+c<=1,s+c<=2,(hs+hc==0) if hs==hs else np.nan,s==0,c==0,s+c)
rows=[];Y=[];D=[]
for m in R:
    Dd,_,div,H,A,hh,ha,fh,fa=m
    row=[]
    for li,key in ((0,H),(1,A),(2,H),(3,A)):
        a=L[li][key]
        for N in NS:
            x=a[-N:]
            if len(x)<N:row+=[np.nan]*7
            else:row+=list(np.nanmean(np.array(x,float),0))
    for N in (1,3,5):
        x=H2[tuple(sorted((H,A)))][-N:];row+=[np.mean([v[0] for v in x]) if len(x)>=N else np.nan,np.mean([v[1] for v in x]) if len(x)>=N else np.nan]
    for N in (50,200,400):
        x=LG[div][-N:];row+=[np.mean([v[0] for v in x]) if len(x)>=N else np.nan,np.mean([v[1] for v in x]) if len(x)>=N else np.nan]
    rows.append(row);Y.append(fh+fa==0);D.append(Dd.toordinal())
    hv=hh is not None;hs,hc=(hh,ha) if hv else (np.nan,np.nan)
    rh=f((fh,fa,hs,hc));ra=f((fa,fh,hc,hs))
    L[0][H].append(rh);L[1][A].append(ra);L[2][H].append(rh);L[3][A].append(ra)
    L[2][A].append(ra);L[3][H].append(rh)
    H2[tuple(sorted((H,A)))].append((fh+fa==0,fh+fa));LG[div].append((fh+fa==0,fh+fa))
names=[f'{l}{N}_{s}' for l in ('evEv','depDep','evTum','depTum') for N in NS for s in ST]+[f'h2h{N}_{s}' for N in (1,3,5) for s in ('00','gol')]+[f'lig{N}_{s}' for N in (50,200,400) for s in ('00','gol')]
np.savez('/home/user/mx/F4.npz',X=np.array(rows,float),y=np.array(Y),D=np.array(D),names=np.array(names));print(len(names))
